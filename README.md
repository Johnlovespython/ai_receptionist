# AI Receptionist

A clinic receptionist that answers questions and books, moves and cancels appointments in **Georgian, English and Russian**, by text or by voice.

The clinic data is fictional.

## Highlights

- **Agent with real actions.** A LangGraph agent calls six tools backed by live Postgres queries. The model never decides whether a slot is free; SQL does.
- **Streaming voice pipeline.** Speech recognition runs locally. Speech synthesis starts on the first few words, while the model is still writing the rest.
- **Cross-lingual retrieval.** Clinic documents are only in Georgian, but questions work in all three languages, and a labelled benchmark measures it.
- **Visible reasoning path.** Every reply shows its steps, timings, token use and retrieved sources. `/api/metrics` aggregates p50 and p95 latency.
- **Fails safely.** Backup voice provider, per-client rate limit, daily usage cap, and traces that exclude message text and tool arguments.

## Project structure

```text
app/
  api/routes/   HTTP and WebSocket endpoints
  graph/        LangGraph agent: state, nodes, routing, tools
  rag/          Document loading, embeddings, vector search
  services/     Booking rules, conversations, voice turns, tracing, limits
  speech/       Speech recognition, synthesis, sentence splitting
  prompts/      System prompts
  static/       Web interface
db/             Schema and fictional clinic data
evals/          Retrieval benchmark
tests/          Agent, booking, API, voice and limit tests
```

## Architecture

```mermaid
flowchart LR
    B[Browser] -- "text, SSE" --> C[Chat API]
    B <-- "audio, WebSocket" --> V[Voice API]
    V --> S[Local speech recognition]
    S --> G
    C --> G
    subgraph G [LangGraph agent]
        R[Retrieve] --> M[Model]
        M -- tool call --> T[Booking tools]
        T --> M
    end
    R --> X[(Chroma + BGE-M3)]
    T --> P[(Postgres)]
    P -- indexing --> X
    M --> O[OpenAI]
    G -- "sentence chunks" --> Y[Edge voice, OpenAI backup]
    Y --> V
```

| Part | Technology |
|---|---|
| Agent | LangGraph, OpenAI chat model |
| Retrieval | BGE-M3 embeddings, Chroma |
| Appointments | Postgres, SQLAlchemy Core |
| Georgian speech recognition | NVIDIA FastConformer (ONNX, CPU) |
| English and Russian speech recognition | NVIDIA Parakeet v3 (ONNX, CPU) |
| Speech synthesis | Microsoft Edge voices, OpenAI as backup |
| Interface | FastAPI, plain JavaScript modules, no build step |

## Design decisions

**Double booking is prevented in the database.** Booking locks the doctor's row, recomputes free times inside the transaction, then inserts. A partial unique index on doctor and start time is a second guard. Two callers asking for the same slot cannot both succeed.

**The model is not trusted with authorization.** Finding, moving or cancelling an appointment requires a matching phone number and last name, checked in SQL rather than in the prompt.

**Voice latency is hidden by overlap.** The reply is split at clause boundaries, up to three chunks are synthesized at once, and they are played in order. If the primary voice is slow for 1.5 seconds, the backup starts and the first to finish wins.

**One process, state in memory.** Conversations and rate limits live in memory, which keeps deployment simple. Running several workers would need a shared LangGraph checkpointer and a shared limiter, such as Postgres and Redis.

## Retrieval benchmark

48 labelled questions, the same 16 in each language, including follow-ups and topic changes. Run it with `python evals/retrieval.py`.

| Question language | Right source first | Right source found | MRR |
|---|---|---|---|
| Georgian | 0.88 | 1.00 | 0.92 |
| English | 0.75 | 0.88 | 0.79 |
| Russian | 0.94 | 1.00 | 0.95 |

Both misses are "How much is a chest x-ray?" in English, against a Georgian record. That question once made the assistant deny that the clinic offers X-rays. Two changes came out of it:

- The latest question is searched alone, then again with the previous one. A single combined search let an unrelated earlier question push out the right record.
- The prompt always includes a short live list of every service, price and doctor from Postgres. Whether a service exists no longer depends on search.

The set is small and was written alongside the demo data, so it catches regressions rather than proving general quality.

## Run locally

Requires Python 3.14 and Postgres.

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env      # then fill in the OpenAI key and DATABASE_URL
```

Create an empty `clinic` database and load the demo clinic into it:

```powershell
psql -d clinic -f db/01_schema.sql -f db/02_demo_data.sql
```

Start the app and open http://127.0.0.1:8000:

```powershell
python -m uvicorn app.main:app
```

The first start downloads about 3.5 GB of models and builds the search index. After changing clinic data, stop the server and run `python scripts/ingest.py`, or call `POST /api/ingest` with the `X-Admin-Token` header.

## Share or deploy

**Free always-on demo: Render and Neon.** Create a free Postgres database at [Neon](https://neon.com), then in [Render](https://render.com) choose New > Blueprint, select this repository, and enter `OPENAI_API_KEY` and the Neon connection string as `DATABASE_URL`. The app creates the demo clinic on first start. A free server sleeps after 15 minutes without visitors, so the first visit after that is slow.

This uses lite mode (`LITE_MODE=true`), which fits in 512 MB of memory:

| | Full | Lite |
|---|---|---|
| Embeddings | BGE-M3 | Multilingual E5-small, 8-bit ONNX |
| Speech recognition | Local NVIDIA models | OpenAI |
| Right source found in the benchmark | 0.96 | 0.90 |

**Free public link from a Windows PC.** Needs a free [ngrok](https://ngrok.com) account. Set it up once with `winget install Ngrok.Ngrok` and `ngrok config add-authtoken <token>`. The link works while the script is running.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\share.ps1
```

**Always-on server with Docker.** Point a domain at the server and open ports 80 and 443. Set `OPENAI_API_KEY`, `POSTGRES_PASSWORD` and `SITE_ADDRESS` in `.env`, then:

```bash
docker compose up -d --build
```

Caddy obtains the HTTPS certificate that browsers require for microphone access. Plan for at least 8 GB of memory.

## Endpoints

| Endpoint | Purpose |
|---|---|
| `GET /` | Web interface |
| `POST /api/chat` | Text reply as server-sent events |
| `WS /api/voice` | Voice conversation |
| `GET /api/metrics` | Latency, tool and token totals for the last 200 turns |
| `GET /api/health` | Server and speech model status |
| `POST /api/ingest` | Rebuild the search index |

## Tests

```powershell
python -m pytest
```

Tests run the real agent graph and booking SQL with a scripted model, so they need Postgres but not OpenAI. Every database change is rolled back.

## Limits

This is a demo, not a medical product. There is no login or phone verification: anyone who knows a patient's phone number and last name can manage that patient's upcoming appointments. Conversations are lost on restart. Messages go to OpenAI, and spoken replies also go to Microsoft.
