const SILENCE_MS = 1000;
const MAX_UTTERANCE_MS = 58000;
const PRE_ROLL_FRAMES = 20;
const MIN_LEVEL = 0.012;
const SILENT_SAMPLE = 0.004;

export class Microphone {
  constructor(context, onUtterance, onLevel) {
    this.context = context;
    this.onUtterance = onUtterance;
    this.onLevel = onLevel;
    this.active = false;
    this.noise = 0.004;
    this.reset();
  }

  async open() {
    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });
    await this.context.audioWorklet.addModule("/static/recorder-worklet.js");
    this.source = this.context.createMediaStreamSource(this.stream);
    this.node = new AudioWorkletNode(this.context, "recorder", { numberOfOutputs: 0 });
    this.node.port.onmessage = ({ data }) => this.handle(data);
    this.source.connect(this.node);
  }

  reset() {
    this.frames = [];
    this.speaking = false;
    this.loudFrames = 0;
    this.silentMs = 0;
  }

  listen() {
    this.reset();
    this.active = true;
  }

  pause() {
    this.active = false;
    this.reset();
  }

  handle(frame) {
    if (!this.active) return;
    const level = Math.sqrt(frame.reduce((sum, value) => sum + value * value, 0) / frame.length);
    const frameMs = (frame.length / this.context.sampleRate) * 1000;
    const loud = level > Math.max(MIN_LEVEL, this.noise * 3);
    this.onLevel(Math.min(level * 8, 1));
    this.frames.push(frame);

    if (!this.speaking) {
      if (!loud) this.noise = Math.min(this.noise * 0.95 + level * 0.05, 0.02);
      this.loudFrames = loud ? this.loudFrames + 1 : 0;
      if (this.loudFrames >= 4) this.speaking = true;
      else if (this.frames.length > PRE_ROLL_FRAMES) this.frames.shift();
      return;
    }

    this.silentMs = loud ? 0 : this.silentMs + frameMs;
    if (this.silentMs >= SILENCE_MS || this.frames.length * frameMs >= MAX_UTTERANCE_MS) {
      const pcm = this.toPcm();
      this.pause();
      this.onUtterance(pcm);
    }
  }

  toPcm() {
    const size = this.frames[0].length;
    const pcm = new Int16Array(this.frames.length * size);
    this.frames.forEach((frame, index) => {
      frame.forEach((value, offset) => {
        pcm[index * size + offset] = Math.max(-1, Math.min(1, value)) * 32767;
      });
    });
    return pcm;
  }

  close() {
    this.pause();
    if (this.node) this.node.port.onmessage = null;
    this.source?.disconnect();
    this.stream?.getTracks().forEach((track) => track.stop());
  }
}

export class Player {
  constructor(context, onStart) {
    this.context = context;
    this.onStart = onStart;
    this.reset();
  }

  reset() {
    this.sources?.forEach((source) => source.stop());
    this.sources = new Set();
    this.nextStart = 0;
    this.queue = Promise.resolve();
    this.generation = Symbol();
  }

  add(data) {
    const generation = this.generation;
    this.queue = this.queue.then(async () => {
      const buffer = await this.context.decodeAudioData(data).catch(() => null);
      if (buffer && generation === this.generation) this.schedule(buffer);
    });
  }

  schedule(buffer) {
    const samples = buffer.getChannelData(0);
    let first = samples.findIndex((value) => Math.abs(value) > SILENT_SAMPLE);
    let last = samples.findLastIndex((value) => Math.abs(value) > SILENT_SAMPLE);
    if (first < 0) return;
    first = Math.max(0, first / buffer.sampleRate - 0.03);
    last = Math.min(buffer.duration, last / buffer.sampleRate + 0.09);
    const source = this.context.createBufferSource();
    source.buffer = buffer;
    source.connect(this.context.destination);
    const start = Math.max(this.nextStart, this.context.currentTime + 0.02);
    source.start(start, first, last - first);
    this.nextStart = start + last - first;
    this.sources.add(source);
    source.onended = () => this.sources.delete(source);
    this.onStart();
  }

  async finished() {
    const generation = this.generation;
    await this.queue;
    while (generation === this.generation && this.context.currentTime < this.nextStart) {
      await new Promise((resolve) => setTimeout(resolve, 60));
    }
    return generation === this.generation;
  }
}
