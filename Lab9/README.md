# Lab 9: RAG System with LangChain and a Vector Database

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

CampusBot answers student questions using only official documents. If the answer is not in them, it says "I could not find this in the documents" instead of guessing. I built it with LangChain, free local embeddings (MiniLM) and a Chroma vector database, tested it on 10 questions, and compared six retrieval settings.

## Pipeline

```mermaid
flowchart LR
    A[3 PDFs<br/>302 pages] --> B[PyPDFLoader<br/>file name + page]
    B --> C[RecursiveCharacterTextSplitter<br/>800 / 100]
    C --> D[all-MiniLM-L6-v2<br/>embeddings, local]
    D --> E[(Chroma<br/>chroma_db/)]
    Q[Student question] --> F[Retriever k=4]
    E --> F
    F --> G[Prompt: answer only from context,<br/>cite file and page]
    G --> H[Gemini flash-lite<br/>temperature 0]
    H --> I[StrOutputParser]
    I --> J[Answer with source]
```

## Documents (`docs/`)

All three are public PDFs from the official sites. None contains personal data of students.

| File | Source | Pages |
|---|---|---|
| `CHRIST_Student_Handbook_2022-23.pdf` | [christuniversity.in](https://christuniversity.in/uploads/centers/IQAC/handbook_22_23_20220915103252.pdf). This is the 2022-23 edition, because the 2026-27 link did not serve a PDF. | 249 |
| `UGC_Internship_Research_Internship_Guidelines.pdf` | [ugc.gov.in](https://www.ugc.gov.in/pdfnews/2051511_Internship-Research-Internship-Guidelines.pdf), the UGC guidelines for internships of UG students | 15 |
| `AICTE_Internship_Policy.pdf` | [aicte.gov.in](https://aicte.gov.in/sites/default/files/AICTE%20Internship%20Policy.pdf), the AICTE internship policy | 38 |

Total: 302 pages. I first also picked a UGC letter on students' entitlements, but it is a scanned image with no text, so a text loader gets nothing from it. I replaced it with the AICTE policy.

## How to run

```bash
py -3.13 -m venv .venv-rag
.venv-rag\Scripts\activate
pip install -r Lab9/requirements.txt
cd Lab9
python lab9_rag.py --rebuild   # everything; takes about 10 minutes (60+ model calls)
python lab9_rag.py             # reuses the saved vector stores
python lab9_rag.py --review    # adds my review of each answer to the saved results
```

- The LLM is Gemini `gemini-3.5-flash-lite` (free tier) through `ChatGoogleGenerativeAI`. The key comes from `GEMINI_API_KEY` in `.env`.
- The embeddings run on my laptop with no key.
- `.env` and `chroma_db/` are kept out of git by the repository's ignore rules.
- Everything printed is saved in `outputs/run_log.txt`.

## Task 1: load and split

`PyPDFLoader` loads every page. I keep only two metadata fields: the file name and a 1-based page number (the PDF page, not the printed page number). `RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)` gives **775 chunks**. Chunk 300 (handbook, the ESE eligibility rules) is printed as a sample.

## Task 2: embeddings and Chroma

- Each chunk becomes 384 numbers with `all-MiniLM-L6-v2` and is stored in Chroma with its metadata, in the folder `chroma_db/chunks_800`.
- Embedding the 775 chunks took 33.9 s.
- When the script asks for the same store again, it is **reloaded from disk without re-embedding** (775 vectors, 0.0 s).

The similarity search for "What happens if a student's attendance is below 85%?" returned three handbook chunks: page 122 (distance 0.806), page 132 (0.815) and page 132 (0.841). Chroma returns a distance, so lower means more similar. Page 132 holds the rule that students short of attendance are detained.

## Task 3: the RAG chain

```python
retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 4})
chain = ({"context": retriever | RunnableLambda(format_docs), "question": RunnablePassthrough()}
         | PROMPT | llm | StrOutputParser())
```

`format_docs` puts `[file, page N]` above each chunk, so the model can cite it. The system prompt tells the model to:
- answer ONLY from the context;
- cite the file and page after every answer;
- reply exactly "I could not find this in the documents." if the context does not contain the answer;
- not guess or use outside knowledge.

## Task 4: evaluation (baseline: chunk 800, k = 4, similarity)

I found the expected answers by reading the PDFs. The first check is automatic: the answer must contain the key facts and cite the right file, or, for the 3 questions not in the documents, say it could not find them. Then I read every answer myself (`--review`). Each change I made is written in the code with its reason.

| # | Question | Expected answer | RAG answer (short) | Source cited | Correct? |
|---|---|---|---|---|---|
| 1 | What is the minimum attendance a student needs? | 85% (Handbook p. 89) | 85% as per university norms | Handbook p. 132 | Y |
| 2 | What is the library fine for returning a book late? | Rs. 5 per day, by smart card (Handbook p. 57) | Rs. 5/- per day, paid through the smart card | Handbook p. 57 | Y |
| 3 | What is the minimum pass mark for a course? | 40% aggregate (ESE + CIA) and at least 40% in the ESE (Handbook p. 91) | the School of Architecture rule (45%) and the BTech rule | Handbook | N (another programme's rule) |
| 4 | Will I get a photocopy of my answer script if I apply for re-evaluation? | No; the COE may let you view it in their presence (p. 94) | not provided; can only view in the presence of the COE | Handbook p. 94 | Y |
| 5 | How long is the mandatory UG internship (UGC) and when? | 60 to 120 hours, after the 4th semester (UGC p. 9) | 60 to 120 hours, after the 4th semester | UGC p. 9 | Y |
| 6 | What are the two types of UG internship (UGC)? | employability; research aptitude (UGC p. 5) | "I could not find this in the documents." | none | N |
| 7 | How many activity points for a regular 4-year degree student (AICTE)? | 100 (75 lateral entry) (AICTE p. 16) | a minimum of 100 activity points | AICTE p. 16 | Y |
| 8 | When is the end-semester exam for Agentic AI (BDA403-6N)? | not in the documents | "I could not find this in the documents." | none | Y |
| 9 | What is the Wi-Fi password of the campus library? | not in the documents | "I could not find this in the documents." | none | Y |
| 10 | What salary do Data Analyst freshers get in campus placements? | not in the documents | "I could not find this in the documents." | none | Y |

**Accuracy: 8/10** after my review (the keyword check said 9/10, because it accepted the "40" in question 3). Every answer that was found in the documents cited a file and page. All 3 unanswerable questions got "could not find" instead of an invented answer. Full answers: `outputs/evaluation.csv`.

### Without RAG

I asked two questions straight to the same model (`outputs/no_rag.csv`):

| Question | Without RAG | With RAG |
|---|---|---|
| Library fine for a late book | "$0.25 per day for standard books and $1.00 per day for reference... up to a maximum of $10.00" (invented, in dollars) | Rs. 5 per day, paid by smart card [Handbook, p. 57] |
| Mandatory UG internship (UGC) | "2 to 4 weeks (or up to 60 to 120 hours)... during the summer term after the fourth or sixth semester" (partly right, partly made up) | 60 to 120 hours after the 4th semester [UGC, p. 9] |

Without the documents, the model answers confidently with a general or invented rule and no source. With RAG the answer is specific to our documents and can be checked.

## Task 5: retrieval experiments

The same 10 questions, with one setting changed at a time:

| Setting | Keyword check | After my review |
|---|---|---|
| baseline: chunk 800, k = 4, similarity | 9/10 | 8/10 |
| chunk 400, k = 4, similarity | 10/10 | **9/10** |
| chunk 1500, k = 4, similarity | 9/10 | 8/10 |
| chunk 800, k = 2, similarity | 9/10 | 8/10 |
| chunk 800, k = 8, similarity | 9/10 | 8/10 |
| chunk 800, k = 4, MMR | 9/10 | 7/10 |

![accuracy](screenshots/04_accuracy_by_setting.png)

**Which setting worked best and why.** Chunk size 400 was the only setting that answered question 6 (the two types of internship), so it scored best (9/10). I checked why. With 800-character chunks, the sentence listing the two types sits inside a chunk mostly about graduates' difficulties finding jobs. Its embedding is about employability, and it ranked 51st of 775 chunks for my question, far outside k = 4 or even k = 8. With 400-character chunks the list is a bigger part of its chunk, and it ranked 4th. Bigger chunks (1500) did not help, and neither did changing k, because the right chunk was not near the top. MMR was the worst: it picks chunks that differ from each other, so for question 1 it brought in a scholarship rule and the model answered "85% to be eligible for scholarships". Question 3 failed everywhere. The handbook has separate pass rules for Architecture, BTech and other programmes, and my question did not name a programme. That is a lesson about writing questions, not only about retrieval. For rule documents, smaller chunks that each hold one rule worked best.

## Screenshots

| File | Shows |
|---|---|
| `screenshots/01_load_split_embed_search.png` | Tasks 1 and 2: pages, chunk count, sample chunk, embedding times, reload, similarity search with scores |
| `screenshots/02_rag_no_rag_experiments.png` | Tasks 3 to 5 as printed by the run |
| `screenshots/03_baseline_evaluation.png` | the 10-question table of the baseline |
| `screenshots/04_accuracy_by_setting.png` | accuracy per setting |

The screenshots are renderings of the saved run output. In this run the two no-RAG answers were printed as Gemini's raw list of content parts (with a long signature string). I fixed the extraction in the code afterwards. `outputs/no_rag.csv` holds the text of those same answers.

## What failed, how I fixed it, what I would try next

My first run got stuck. Hugging Face could not be reached (a DNS error) while the model files were being checked, so I stopped it and ran again in offline mode, because the model was already cached. One of my documents was a scanned letter with no text, which I only found when I extracted the text, so I replaced it. My keyword checker was too lenient: it marked a wrong pass-mark answer as correct because it contained "40". So I read every answer and recorded each correction with a reason. Gemini returned the no-RAG answers as a list of parts, not a string, which I fixed. Next I would split the handbook by its own headings instead of by character count, add the programme name to the question or to the metadata, and try re-ranking the top 20 chunks so that a buried answer like question 6 can still reach the model.
