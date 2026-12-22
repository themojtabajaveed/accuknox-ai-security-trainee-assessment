# AI Security Engineer Trainee — written answers

Mojtaba Javeed Siddiqui
mojtaba.javeed@gmail.com | +91 96996 51506 | Hyderabad, India

The three Python tasks are in this repository: `books_api.py`, `scores_chart.py` and `csv_to_sqlite.py`, with fixtures, documented assumptions and 11 tests. This document answers the written questions.

---

## Problem statement 2

### 1. Self-rating: LLM, Deep Learning, AI, ML

Scale given: A = can code independently, B = can code under supervision, C = little or no understanding.

| Area | Rating |
| --- | --- |
| LLM | A |
| AI | A |
| Deep Learning | B |
| ML | B |

The two As are where I have shipped: agents, tool use, retrieval, evaluation harnesses and guardrails, in production-shaped systems with test suites behind them. Deep Learning and ML are B. I have done the coursework and I can read a paper and follow an implementation, but I have not trained or fine-tuned a model end to end on my own, and I would rather say so than claim an A I have not earned. Those two As are what I am working towards next.

### 2. Key architectural components of an LLM chatbot

Ten components, in the order a request passes through them.

1. **Channel and interface layer.** Where the conversation arrives: web, WhatsApp, email, voice. Its job is to normalise input into one internal message shape so nothing downstream cares which channel it came from.

2. **Orchestration and agent loop.** The control layer that decides what happens next: answer, call a tool, retrieve, or escalate to a person. It holds the loop with a step limit and a stopping rule, so a confused agent cannot spin forever.

3. **Tool and integration registry.** Every capability the agent may use, declared with a typed schema: what it does, what arguments it takes, what it returns. Tools are the only way the model touches the world, which keeps the blast radius small.

4. **Retrieval and context assembly.** Before the model is called, gather what it needs: documents from a vector store, records from a database, results of earlier tool calls. Chunking, embedding and ranking live here, along with metadata filters so a tenant only ever retrieves its own material.

5. **Prompt and policy layer.** Versioned system prompts and per-task instructions, kept out of application code so they can be reviewed, diffed and rolled back. This is where the model's job is narrowed to reading and reasoning.

6. **Model gateway.** One place that talks to OpenAI, Anthropic, Gemini or a local model. Handles retries, timeouts, cost and latency budgets, and fallback to a second model or a deterministic path when the first fails.

7. **Output validation and guardrails.** The response is parsed against a schema before anything acts on it. Missing or malformed fields fail closed rather than being guessed at. Content checks sit alongside: what the bot may say, what it must never reveal, what it must escalate.

8. **State and memory.** Conversation state, the user's history and any long-lived facts, stored deliberately rather than re-derived every turn. Short-term state for the thread; long-term state in a database with the same tenant isolation as the rest of the system.

9. **Evaluation and telemetry.** A frozen test set that every prompt or model change is measured against, plus traces of real conversations: input, retrieved context, tool calls, output, latency and cost. Without this, every change is a guess.

10. **Human-in-the-loop and escalation.** A defined path for the cases the system must not decide alone, with the evidence attached so the reviewer can act quickly. The bot drafts; a person approves.

The principle running through all of it: rules decide, the model only reads. Versioned checklists and plain Python decide what should happen; the model is used where judgement over language is genuinely needed, and every model output is checked before anything acts on it.

### 3. Vector databases

**What they are.** A vector database stores embeddings — numeric representations of text, images or records, produced by a model — and finds the ones closest to a query embedding, where closeness is a distance measure such as cosine similarity. A specialised database exists rather than a plain table because exact comparison against millions of vectors is too slow per query, so these systems build approximate nearest neighbour indexes (HNSW, IVF) that trade a little recall for a large speed gain. What matters in practice is the index, metadata filtering alongside the similarity search, and the ability to update and delete records without rebuilding.

**Which one I would choose, for a problem I define.** The problem: a document-chasing agent for accountancy practices, where each practice has its own clients, documents and rules, and the agent has to answer "what is this document, and has this client sent it" without ever crossing between tenants.

I would choose **pgvector**, inside the PostgreSQL database the application already runs on.

1. **Tenant isolation stays in one place.** Vectors live in the same tables as the client and document records, so row-level security and the existing tenant filters apply to retrieval exactly as they apply to everything else. A separate vector service is a second place to get access control right and a second place to get it wrong.
2. **One backup, one restore, one transaction.** A document and its embedding are written together or not at all, so the record and its vector cannot drift apart after a failed job.
3. **The filters are the query.** Retrieval here is always "similar to this, but only this tenant, this client, this document type, not already satisfied". That is a SQL `WHERE` clause next to a distance operator, which is what pgvector is built for.
4. **The scale fits.** Hundreds of thousands of chunks per practice, not billions. HNSW in pgvector handles that comfortably, and it can be tuned or moved later if it stops fitting.

Where I would not choose it: a corpus in the hundreds of millions of chunks, heavy write volume, and hybrid keyword-plus-vector ranking at very low latency. There a managed service such as Pinecone, or a dedicated engine such as Weaviate, earns its cost. Choosing pgvector is a bet that operational simplicity is worth more than the last increment of retrieval speed, and for a system whose real risk is leaking one client's document into another client's answer, that is the right bet.

---

## Problem statement 3

**Project:** DocsDue — https://github.com/themojtabajaveed/missing-docs-agent, live at docsdue.uk

An agent for UK accountancy practices that finds which documents a client has not sent, shows the evidence, and drafts a chase a person must approve.

1. It has to decide what a document is before it can decide whether it is missing, and getting that wrong is invisible: an invoice filed as a chase item looks like a working system until a client is asked for something they already sent.
2. The model cannot be allowed to decide anything that matters, so the checklists that define what a client owes run as versioned plain Python and the model is confined to reading the document, with every model-backed path gated behind an evaluation that must pass before it goes live.
3. It handles other people's financial documents, so intake is the hard part: quarantine, malware scanning and sandboxed parsing before anything is read, tenant isolation and an audit log behind it, and 1,622 tests passing in a fresh clone, because a silent failure here is a data breach rather than a bug.
