# LCA 5: Planning a Campus Assistant (Memory, RAG, Persona, Deployment)

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)
BDA403-6N Agentic AI, 6BDA, CHRIST (Deemed to be University), Delhi NCR Campus

## Step 1: Assistant

I chose **B. Placement Prep Bot**, which I call **PlacePrep**. It helps students prepare for internships and placements: rules, eligibility, what to study for a role, and mock interviews. It continues the placement theme of my Lab 6 crew and uses the kind of documents I indexed in Lab 9 (UGC and AICTE internship guidelines).

## Step 2: Agent profile and persona

| Field | PlacePrep |
|---|---|
| Name | PlacePrep |
| Role | Placement preparation assistant of the campus placement cell |
| Users | Pre-final and final-year students, and the placement cell staff who update its documents |
| Tone of voice | Friendly and direct, plain English, short answers, encouraging but honest about gaps |
| 3 things it MUST do | 1. Answer rules and policy questions only from the placement cell's documents, with the source. 2. Remember each student's target role and progress, and give one concrete next step. 3. Say "I could not find this in the documents" and point to the placement office when it does not know. |
| 3 things it must NEVER do | 1. Promise a job, a company or a salary. 2. Show or discuss another student's data, scores or offers. 3. Write fake experience or fake projects into a student's resume. |

**Sample greeting:** "Hi, I'm PlacePrep from the placement cell. Tell me the role you're aiming for, and I'll show you what to prepare this week and which placement rules apply to you."

## Step 3: Memory

### a) Memory types

| Memory type | Example in PlacePrep | Where it is stored |
|---|---|---|
| Short-term (current chat) | The student just said "my interview with the analytics company is on Friday", so the next answers focus on that | The list of messages of this chat session, sent with every model call and cleared when the chat ends |
| Long-term semantic (facts) | "An internship of 60 to 120 hours after the 4th semester is mandatory for UG students" (UGC guidelines) | Vector database (Chroma) built from the placement documents |
| Episodic (past events with this user) | "On 3 December Riya did a mock SQL interview, scored 6/10, and struggled with JOINs" | A small per-student table (for example SQLite), keyed by roll number, read at the start of a chat |
| Procedural (how to do a task) | How to run a mock interview: ask 5 questions one at a time, score each out of 2, then give 3 feedback points | A fixed prompt template and the steps written in code (a tool), not learned by the model |

### b) Memory compression (32 words)

> Abel, 6BDA. Agentic AI exam: 12 March, 10 AM, Block C. Basic non-programmable calculator allowed. Missed one lab: late labs lose 1 mark per day; email faculty. Reminder due 11 March: exam.

### c) What I dropped and why

- I dropped the greetings ("Hi", "Hello Abel! How can I help?", "Okay, thanks") and the way the questions were asked. They carry no facts the bot needs later.
- I kept every fact that can matter again: who Abel is, the exam date, time and place, the calculator rule, the late-lab rule with its action, and the reminder still to be sent.
- I wrote "Reminder due 11 March" so the bot knows it is a pending task, not just a fact.

## Step 4: Document chunking

### (i) Fixed size, about 20 words per chunk

| Chunk | Text |
|---|---|
| 1 | Exam Rules. Students must reach the hall 15 minutes early. Mobile phones are not allowed. Basic calculators are permitted. Attendance |
| 2 | Rules. 85% attendance is required to write the exam. Medical leave needs a certificate within 3 days. Lab Rules. Labs |
| 3 | must be submitted on GitHub. Late submissions lose 1 mark per day. |

### (ii) By heading (semantic chunks)

| Chunk | Text |
|---|---|
| Exam Rules | Students must reach the hall 15 minutes early. Mobile phones are not allowed. Basic calculators are permitted. |
| Attendance Rules | 85% attendance is required to write the exam. Medical leave needs a certificate within 3 days. |
| Lab Rules | Labs must be submitted on GitHub. Late submissions lose 1 mark per day. |

**Which is better:** the heading-based split. Each chunk is one complete topic with its heading, so the retriever returns exactly the rule asked about. The fixed split cuts in the middle of ideas: "Attendance" and "Rules." end up in different chunks, and chunk 3 says "must be submitted on GitHub" without saying what must be submitted. A question about late lab submissions would get a chunk that never mentions labs.

## Step 5: Semantic search and embeddings

Query: **"Can I take my phone into the exam?"**

Ranking of the heading chunks, most to least relevant. To check my ranking, I computed the cosine similarity with the same free embedding model I used in Lab 9 (`all-MiniLM-L6-v2`):

| Rank | Chunk | Cosine similarity | Words shared with the query |
|---|---|---|---|
| 1 | Exam Rules | 0.533 | exam, the |
| 2 | Attendance Rules | 0.382 | exam, the |
| 3 | Lab Rules | 0.153 | none |

**Why semantic search finds the right chunk:**
- An embedding model turns a sentence into a list of numbers (384 for MiniLM) that represents its meaning.
- It learned from a huge amount of text that "phone" and "mobile phones" appear in the same kinds of sentences. In the same way, "take into the exam" is close to rules about what is "allowed" or "permitted" in the exam hall.
- So the query and the Exam Rules chunk end up close together even though "take into" never appears and the words differ.
- A keyword search could not separate the first two chunks. Exam Rules and Attendance Rules share exactly the same words with the query ("exam", "the"). The embeddings still rank Exam Rules clearly first (0.533 against 0.382).

<!-- pagebreak -->

## Step 6: RAG pipeline with LangChain and a vector database

![RAG pipeline](rag_pipeline.png)

| Box | Tool |
|---|---|
| Documents | placement policy, UGC and AICTE internship guidelines, company job posts (PDF) |
| Loader | `PyPDFLoader` (keeps file name and page number) |
| Text Splitter | `RecursiveCharacterTextSplitter` (800 characters, 100 overlap) |
| Embedding model | `all-MiniLM-L6-v2` (runs locally, free) |
| Vector DB | Chroma (saved on disk) |
| Retriever | similarity search, k = 4 |
| Prompt + LLM | grounded prompt (Step 7, v2) with Gemini flash-lite (free tier) |
| Answer | the answer with [file, page] for every claim |

**RAG pattern: Conversational RAG (uses chat memory).** Placement questions come as a conversation. A student asks "What is the internship rule?" and then "Does that count for my 3-year degree?" The second question only makes sense with the first. Conversational RAG first rewrites the follow-up into a complete question using the chat memory ("Does the UGC internship rule apply to a 3-year UG degree?"), then searches the vector database with it. Basic RAG would search for "Does that count..." and find nothing useful. Re-ranking and agentic RAG are not needed yet for a few small policy documents.

## Step 7: Systematic prompt engineering

**v1 (one plain line):**

```text
Answer the student's question using this context: {context} Question: {question}
```

**v2 (improved):**

```text
You are PlacePrep, the placement cell's assistant for students.
Answer ONLY from the context below, which comes from official placement documents.
After every answer, cite the source as [file name, page N].
If the context does not contain the answer, reply exactly: "I could not find this in the
documents. Please ask the placement office." Do not guess or use outside knowledge.
Keep the answer to 2 or 3 sentences.

Context: {context}
Question: {question}
```

| Criterion | v1 | v2 |
|---|---|---|
| Grounded (1) | 0. It says to use the context but does not stop the model from adding outside knowledge. | 1. "Answer ONLY from the context", "Do not guess." |
| Cites source (1) | 0. Nothing asks for a source. | 1. [file name, page N] after every answer. |
| Handles unknown questions (1) | 0. Nothing says what to do when the context has no answer, so the model may invent one. | 1. A fixed "I could not find this" reply. |
| **Total** | **0 / 3** | **3 / 3** |

I used a prompt like v2 in Lab 9. There the model answered the three questions whose answers are not in the documents with "I could not find this in the documents".

## Step 8: Production deployment plan

- **Where it will run:** a Streamlit app on Hugging Face Spaces (free CPU) for the pilot, then on the college server once the placement cell uses it.
- **Keeping it free or low-cost:** the free Gemini flash-lite tier for answers, embeddings computed locally with MiniLM, Chroma stored on disk, and repeated common questions answered from a cache.
- **Updating documents:** the placement cell drops new PDFs into one folder. A script re-embeds only new or changed files (checked by file hash) every night, and deletes the old chunks of a replaced file.
- **What I will monitor:**
  - the share of "I could not find this" answers;
  - thumbs-down feedback;
  - answers without a citation;
  - response time;
  - a weekly manual check of 20 random answers against the documents.
- **Protecting student privacy:**
  - no student names, marks or offers go into the vector database;
  - episodic memory sits in a separate table keyed by roll number, behind college login, and is deleted at the end of the year;
  - only the minimum needed is sent to the LLM.

## Step 9: Peer feedback

A photo of the Step 6 pipeline goes in the Classroom stream, with replies to two classmates (one strength and one suggestion each).
