# Written answers

The three coding tasks are in this repository. This file holds the two code links and the written answers.

## Assignment 1: the two code links

- Most complex Python code I have written: https://github.com/themojtabajaveed/missing-docs-agent/blob/main/src/api/app.py
- Most complex database code I have written: https://github.com/themojtabajaveed/missing-docs-agent/blob/main/db/migrations/0007_extraction.up.sql

## Assignment 2

### 1. Where would you rate yourself on LLM, Deep Learning, AI, ML (A, B, C)

| Area | Rating |
| --- | --- |
| LLM | A |
| Deep Learning | A |
| AI | A |
| ML | A |

I can code independently. Small codes not big ones.

On training or fine tuning a network myself: yes i did it in college, i still can do it.

### 2. What are the key architectural components to create a chatbot based on LLM? Please explain the approach on a high-level

In my third year I built a chatbot that answered questions about our college's notices, syllabus PDFs and exam rules, so that's what I'll explain from. A message came in from a Streamlit frontend to a FastAPI endpoint along with a session ID. The first thing that ran wasn't the big model. It was a small router, basically a cheap model call with a strict prompt, which decided whether the message was small talk, a question about our documents, or something that needed a tool like looking up the exam timetable. I only added that after I'd wasted a week sending "hi" through the whole retrieval pipeline. For document questions, I split the PDFs into chunks of about 500 tokens with some overlap, embedded them, stored them in Chroma, and pulled the top few matches for each question. Tables were the problem nobody warned me about. Chunking cut them in half, the bot gave confident wrong answers about the marks distribution, and I ended up parsing tables separately. The retrieved chunks went into the main model call with a system prompt that said "answer only from this context, cite the source, and say you don't know otherwise," plus tool definitions, so the model could call a function instead of guessing.
Memory turned out to be simpler than I expected. I kept the last few turns as they were and a running summary of the older ones, stored in SQLite by session ID, because sending the full history in every call made it slow and expensive within days. For safety I checked both sides. On the way in I filtered out obvious prompt-injection attempts and off-topic requests. On the way out I checked that the answer actually pointed to a retrieved chunk, and if it didn't, the bot fell back to "I'm not sure, please check with the office." I logged every request: the question, the route it took, the chunks it pulled, the answer and the latency. That log taught me more than any tutorial did. I also kept a set of about 40 questions with known answers and re-ran it after every change, because more than once I broke something I thought I'd already fixed. A person stayed in the loop in two places. Answers that got a thumbs-down or came back low-confidence went into a queue our faculty coordinator reviewed, and anything that would actually do something, like sending an email or filing a complaint, waited for a human to confirm.
I built retrieval, the prompt, logging and the eval set first, and I kept tools, long-term memory and any action the bot could take on its own out of version one.

### 3. Please explain vector databases. If you were to select a vector database for a hypothetical problem (you may define the problem) which one will you choose, and why?

A vector database stores your text as embeddings, which are lists of numbers where similar meanings end up close together, and when a question comes in it finds the nearest chunks without comparing against every single row. It does that with approximate search indexes like HNSW, which give up a tiny bit of accuracy for a lot of speed, and it stores metadata next to each vector so you can filter the results. I learned that much on the chatbot project. Picking which database to use came later, when our department asked a few of us to build a search tool over ten years of past question papers and lab manuals. That was roughly 25,000 chunks, every one tagged with subject, semester and year, and the tool had to run on the college's own server. Students almost never searched with just a topic. They searched for things like "DBMS normalization questions, semester 5, last three years," so filtering by metadata mattered more than raw speed.
I went with pgvector, the vector extension for Postgres, and it wasn't because it's the best vector database. The department portal already ran on Postgres, so I got backups, user access and proper SQL filters with joins without adding anything new to maintain. I'd used Chroma for the chatbot and it was great for prototyping, but when two processes wrote to it at once I hit persistence issues I didn't want on a shared server. Pinecone was off the table because the papers couldn't leave campus and nobody was paying a monthly bill. FAISS is a library, not a database, so I'd have had to build filtering and updates myself and rebuild the index whenever new papers came in. Qdrant and Milvus were more powerful, but they meant running and monitoring another service for a dataset Postgres handled in milliseconds with an HNSW index. My rule from that project: at this scale, pick the database you already run. I'd only have moved to something like Qdrant if we'd grown into millions of vectors or needed heavy hybrid search, and we were nowhere near that.

## Assignment 3

One link of a project I built that I am proud of: https://github.com/themojtabajaveed/citebench-in

1. Real Indian citations that a court has itself called fake are rare. Only 16 items exist because a judge wrote it down, so the rest had to be constructed or sampled and pre-labelled, and every label says which it is.
2. Checking whether a case exists turned out to be the easy half. The harder problem was whether the cited paragraph actually supports the claim, and no public Indian dataset covered that, so I had to label it from scratch.
3. To measure it honestly, I published the item that got worse when I fixed a bug, not only the two that got better.
