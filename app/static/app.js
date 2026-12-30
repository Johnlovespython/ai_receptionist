import { Microphone, Player } from "/static/audio.js";
import { translations } from "/static/i18n.js";

const $ = (selector) => document.querySelector(selector);
const messages = $("#messages");
const input = $("#input");
const microphoneButton = $("#microphone");

const state = {
  language: translations[localStorage.getItem("language")] ? localStorage.getItem("language") : "ka",
  mode: "text",
  threadId: crypto.randomUUID(),
  request: null,
  call: null,
  voiceState: "idle",
};

const t = (key) => translations[state.language][key];

function renderSuggestions() {
  const untouched = !messages.querySelector(".message.user");
  $("#suggestions").hidden = state.mode !== "text" || !untouched;
  $("#suggestions").replaceChildren(...t("suggestions").map((text) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    button.addEventListener("click", () => {
      if (!state.request) sendText(text);
    });
    return button;
  }));
}

const seconds = (ms) => `${(ms / 1000).toFixed(1)} s`;

function item(tag, className, text) {
  const element = document.createElement(tag);
  element.className = className;
  element.textContent = text;
  return element;
}

function stepLabel(step) {
  if (step.name === "tool") return t("tools")[step.tool] ?? step.tool;
  return t("steps")[step.name] ?? step.name;
}

function addTrace(message, trace) {
  const details = document.createElement("details");
  details.className = "trace";
  const tokens = trace.tokens.input + trace.tokens.output;
  const summary = [t("traceTitle"), seconds(trace.timings.total)];
  if (tokens) summary.push(`${tokens.toLocaleString("en")} ${t("tokens")}`);
  details.append(item("summary", "", summary.join(" · ")));

  const steps = document.createElement("ol");
  const longest = Math.max(1, ...trace.steps.map((step) => step.ms));
  for (const step of trace.steps) {
    const row = document.createElement("li");
    if (step.ok === false) row.className = "rejected";
    row.style.setProperty("--share", step.ms / longest);
    row.append(item("span", "step", stepLabel(step)), item("span", "time", seconds(step.ms)));
    steps.append(row);
  }
  details.append(steps);

  if (trace.sources.length) {
    details.append(item("p", "sources-title", t("sources")));
    const sources = document.createElement("ul");
    for (const source of trace.sources) {
      const row = document.createElement("li");
      const title = item("span", "step", source.title);
      title.lang = "ka";
      row.append(title, item("span", "time", source.similarity.toFixed(2)));
      sources.append(row);
    }
    details.append(sources);
  }
  message.element.append(details);
  scrollDown();
}

function setVoiceState(name, statusKey = name) {
  state.voiceState = name;
  microphoneButton.dataset.state = name;
  microphoneButton.style.setProperty("--level", 0);
  $("#voice-status").textContent = t(statusKey);
  microphoneButton.setAttribute("aria-label", t(statusKey));
  microphoneButton.disabled = name === "connecting";
  $("#end-call").hidden = name === "idle";
}

function render() {
  document.documentElement.lang = state.language;
  document.title = t("title");
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = t(element.dataset.i18n);
  });
  document.querySelectorAll("[data-language]").forEach((button) => {
    button.setAttribute("aria-pressed", button.dataset.language === state.language);
  });
  document.querySelectorAll("[data-mode]").forEach((button) => {
    button.setAttribute("aria-pressed", button.dataset.mode === state.mode);
  });
  input.placeholder = t("placeholder");
  input.setAttribute("aria-label", t("placeholder"));
  $("#composer").hidden = state.mode !== "text";
  $("#voice-panel").hidden = state.mode !== "voice";
  const greeting = $("#greeting .reply");
  if (greeting) greeting.textContent = t("greeting");
  renderSuggestions();
}

function scrollDown() {
  messages.scrollTop = messages.scrollHeight;
}

function addMessage(role, text = "") {
  const element = document.createElement("article");
  element.className = `message ${role}`;
  const reply = document.createElement("p");
  reply.className = "reply";
  reply.textContent = text;
  const english = document.createElement("p");
  english.className = "english";
  english.lang = "en";
  element.append(reply, english);
  messages.append(element);
  scrollDown();
  return { element, reply, english };
}

function addPending() {
  const message = addMessage("assistant");
  message.element.classList.add("pending");
  return message;
}

function finish(message, failed = false, reason = "failed") {
  if (!message) return;
  message.element.classList.remove("pending");
  if (failed) {
    message.element.classList.add("failed");
    message.reply.textContent = `${message.reply.textContent}\n${t(reason)}`.trim();
  } else if (!message.reply.textContent.trim()) {
    message.element.remove();
  }
}

function resetConversation() {
  state.request?.abort();
  endCall();
  state.threadId = crypto.randomUUID();
  messages.replaceChildren();
  addMessage("assistant", t("greeting")).element.id = "greeting";
  renderSuggestions();
}

async function sendText(text) {
  const request = new AbortController();
  state.request = request;
  $("#send").disabled = true;
  addMessage("user", text);
  renderSuggestions();
  const message = addPending();
  let completed = false;
  let reason = "failed";
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, thread_id: state.threadId, language: state.language }),
      signal: request.signal,
    });
    if (response.status === 429) reason = "rateLimited";
    if (!response.ok) throw new Error(response.statusText);
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value;
      const events = buffer.split("\n\n");
      buffer = events.pop();
      for (const line of events) {
        const event = JSON.parse(line.slice(6));
        if (event.type === "token") message.reply.append(event.text);
        if (event.type === "trace") addTrace(message, event);
        if (event.type === "done") completed = true;
      }
      scrollDown();
    }
    finish(message, !completed);
  } catch {
    finish(message, !request.signal.aborted, reason);
  } finally {
    if (state.request === request) {
      state.request = null;
      $("#send").disabled = false;
      if (state.mode === "text") input.focus();
    }
  }
}

function connect(call) {
  return new Promise((resolve, reject) => {
    const protocol = location.protocol === "https:" ? "wss" : "ws";
    const socket = new WebSocket(`${protocol}://${location.host}/api/voice`);
    socket.binaryType = "arraybuffer";
    socket.onopen = () => resolve(socket);
    socket.onerror = () => reject(new Error("connection"));
    socket.onclose = () => {
      if (state.call === call && state.voiceState !== "connecting") endCall("connectionError");
    };
    socket.onmessage = ({ data }) => handleVoiceEvent(call, data);
  });
}

async function startCall() {
  const call = { turn: 0, message: null };
  state.call = call;
  setVoiceState("connecting");
  let failure = "microphoneError";
  try {
    call.context = new AudioContext();
    await call.context.resume();
    call.player = new Player(call.context, () => {
      if (state.call === call && state.voiceState === "thinking") setVoiceState("speaking");
    });
    call.microphone = new Microphone(
      call.context,
      (pcm) => sendUtterance(call, pcm),
      (level) => microphoneButton.style.setProperty("--level", level),
    );
    await call.microphone.open();
    if (state.call !== call) return release(call);
    failure = "connectionError";
    call.socket = await connect(call);
    if (state.call !== call) return release(call);
    listen(call);
  } catch {
    release(call);
    if (state.call === call) endCall(failure);
  }
}

function release(call) {
  call.microphone?.close();
  call.player?.reset();
  call.socket?.close();
  if (call.context && call.context.state !== "closed") call.context.close();
}

function endCall(statusKey = "idle") {
  const call = state.call;
  state.call = null;
  if (call) {
    finish(call.message);
    release(call);
  }
  setVoiceState("idle", statusKey);
}

function listen(call, statusKey = "listening") {
  setVoiceState("listening", statusKey);
  call.microphone.listen();
}

async function sendUtterance(call, pcm) {
  call.turn += 1;
  const turn = call.turn;
  setVoiceState("thinking");
  call.socket.send(JSON.stringify({
    type: "utterance",
    turn,
    thread_id: state.threadId,
    language: state.language,
    sample_rate: call.context.sampleRate,
  }));
  call.socket.send(pcm.buffer);
  try {
    const health = await (await fetch("/api/health")).json();
    const waiting = state.call === call && call.turn === turn && state.voiceState === "thinking";
    if (waiting && !call.message && !health.speech_ready.includes(state.language)) {
      setVoiceState("thinking", "loading");
    }
  } catch {
    return;
  }
}

async function handleVoiceEvent(call, data) {
  if (state.call !== call) return;
  if (data instanceof ArrayBuffer) {
    if (new DataView(data).getUint32(0, true) === call.turn) call.player.add(data.slice(4));
    return;
  }
  const event = JSON.parse(data);
  if (event.turn !== call.turn) return;
  if (event.type === "transcript") {
    if (!event.text) return;
    addMessage("user", event.text);
    call.message = addPending();
    setVoiceState("thinking");
  } else if (event.type === "token") {
    call.message.reply.append(event.text);
    scrollDown();
  } else if (event.type === "translation") {
    call.message.english.append(event.text);
    scrollDown();
  } else if (event.type === "trace") {
    addTrace(call.message, event);
  } else if (event.type === "done" || event.type === "error") {
    const heard = Boolean(call.message);
    const turn = call.turn;
    if (event.type === "error") {
      finish(call.message ?? addPending(), true, event.reason === "rate_limited" ? "rateLimited" : "failed");
    } else {
      finish(call.message);
    }
    call.message = null;
    const played = await call.player.finished();
    if (played && state.call === call && call.turn === turn) {
      call.player.reset();
      listen(call, heard || event.type === "error" ? "listening" : "notHeard");
    }
  }
}

function interrupt(call) {
  call.turn += 1;
  call.socket.send("cancel");
  call.player.reset();
  finish(call.message);
  call.message = null;
  listen(call);
}

$("#composer").addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text || state.request) return;
  input.value = "";
  input.style.height = "auto";
  sendText(text);
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $("#composer").requestSubmit();
  }
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = `${input.scrollHeight + 2}px`;
});

microphoneButton.addEventListener("click", () => {
  if (!state.call) startCall();
  else if (["thinking", "speaking"].includes(state.voiceState)) interrupt(state.call);
});

$("#end-call").addEventListener("click", () => endCall());
$("#new-chat").addEventListener("click", resetConversation);

document.querySelectorAll("[data-language]").forEach((button) => {
  button.addEventListener("click", () => {
    state.language = button.dataset.language;
    localStorage.setItem("language", state.language);
    render();
    setVoiceState(state.voiceState);
  });
});

document.querySelectorAll("[data-mode]").forEach((button) => {
  button.addEventListener("click", () => {
    state.mode = button.dataset.mode;
    if (state.mode === "text") endCall();
    render();
    scrollDown();
  });
});

resetConversation();
render();
