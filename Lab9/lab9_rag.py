"""Lab 9: CampusBot document assistant, a RAG system with LangChain, MiniLM embeddings and Chroma.

Run (from the Lab9 folder):
    python lab9_rag.py            # all tasks: load, split, embed, search, RAG chain, evaluation, experiments
    python lab9_rag.py --rebuild  # delete the vector stores first and embed again
    python lab9_rag.py --review   # add my manual review of every answer to the saved results

Everything printed is also saved in outputs/.
"""
import csv
import datetime
import getpass
import os
import shutil
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

HERE = Path(__file__).resolve().parent
DOCS = HERE / "docs"
DB_ROOT = HERE / "chroma_db"           # not committed (ignored by git)
OUT = HERE / "outputs"
MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
NOT_FOUND = "I could not find this in the documents"

load_dotenv(HERE.parent / ".env")
if not os.getenv("GEMINI_API_KEY"):
    raise SystemExit("GEMINI_API_KEY not found. Put GEMINI_API_KEY=your_key in a .env file.")
llm = ChatGoogleGenerativeAI(model=MODEL, temperature=0, google_api_key=os.getenv("GEMINI_API_KEY"))
emb = HuggingFaceEmbeddings(model_name=EMBED_MODEL)     # runs locally, no key

LOG = []


def out(text=""):
    print(text)
    LOG.append(str(text))


# ------------------------------------------------------------------ Task 1: load and split
def load_documents():
    pages = []
    for pdf in sorted(DOCS.glob("*.pdf")):
        for page in PyPDFLoader(str(pdf)).load():
            # keep only the file name and a 1-based page number as metadata
            page.metadata = {"source": pdf.name, "page": page.metadata["page"] + 1}
            pages.append(page)
        out(f"  loaded {pdf.name}: {sum(p.metadata['source'] == pdf.name for p in pages)} pages")
    return pages


def split(pages, chunk_size, chunk_overlap):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_documents(pages)


# ------------------------------------------------------------------ Task 2: embed and store
def vector_store(chunks, name):
    """Embed the chunks into a persistent Chroma folder, or reload it if it already exists."""
    folder = DB_ROOT / name
    if folder.exists():
        start = time.time()
        db = Chroma(persist_directory=str(folder), embedding_function=emb, collection_name=name)
        out(f"  reloaded chroma_db/{name} without re-embedding: {db._collection.count()} vectors "
            f"in {time.time() - start:.1f} s")
        return db
    start = time.time()
    db = Chroma.from_documents(chunks, emb, persist_directory=str(folder), collection_name=name)
    out(f"  embedded {len(chunks)} chunks into chroma_db/{name} in {time.time() - start:.1f} s")
    return db


# ------------------------------------------------------------------ Task 3: the RAG chain
PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are CampusBot, a document assistant for students. Answer ONLY from the context below, which comes "
     "from official documents. After every answer, cite the source file and page like [file name, page N]. "
     f"If the context does not contain the answer, reply exactly: \"{NOT_FOUND}.\" Do not guess and do not use "
     "outside knowledge. Keep answers to 2 or 3 sentences.\n\nContext:\n{context}"),
    ("human", "{question}"),
])


def format_docs(docs):
    return "\n\n".join(f"[{d.metadata['source']}, page {d.metadata['page']}]\n{d.page_content}" for d in docs)


def make_chain(db, k, search_type="similarity"):
    """retriever -> prompt -> LLM -> output parser. Also returns the retriever to record the sources used."""
    kwargs = {"k": k} if search_type == "similarity" else {"k": k, "fetch_k": 20}
    retriever = db.as_retriever(search_type=search_type, search_kwargs=kwargs)
    chain = ({"context": retriever | RunnableLambda(format_docs), "question": RunnablePassthrough()}
             | PROMPT | llm | StrOutputParser())
    return chain, retriever


def ask(chain, question, retries=4):
    """Call the chain, waiting and retrying if the free tier says 429 or the server is busy."""
    for attempt in range(1, retries + 1):
        try:
            return chain.invoke(question).strip()
        except Exception as e:                      # the Gemini client raises different classes per error
            if attempt == retries or not any(c in str(e) for c in ("429", "503", "500", "RESOURCE_EXHAUSTED")):
                return f"(error: {type(e).__name__}: {str(e)[:120]})"
            out(f"    [retry] {type(e).__name__}, waiting {20 * attempt} s")
            time.sleep(20 * attempt)


# ------------------------------------------------------------------ Task 4: test questions
# Expected answers come from my own reading of the documents (PDF page numbers, 1-based).
# 'must' is a list of groups: the answer is correct if it contains one word from every group.
QUESTIONS = [
    {"q": "What is the minimum attendance a student needs?", "expected": "85% (Handbook, p. 89)",
     "file": "Handbook", "must": [["85"]]},
    {"q": "What is the library fine for returning a book late?", "expected": "Rs. 5 per day, paid by smart card (Handbook, p. 57)",
     "file": "Handbook", "must": [["rs.5", "rs. 5", "rs 5", "\u20b95", "\u20b9 5", "5 per day", "5/-"], ["day"]]},
    {"q": "What is the minimum pass mark for a course?",
     "expected": "40% aggregate in ESE + CIA, and at least 40% in the ESE (Handbook, p. 91)",
     "file": "Handbook", "must": [["40"]]},
    {"q": "Will I get a photocopy of my answer script if I apply for re-evaluation?",
     "expected": "No. The COE may allow the student to view it in the COE's presence (Handbook, p. 94)",
     "file": "Handbook", "must": [["not", "no"], ["view", "coe", "controller"]]},
    {"q": "How long is the mandatory internship for UG students under the UGC guidelines, and when is it done?",
     "expected": "60 to 120 hours, after the 4th semester (UGC guidelines, p. 9)",
     "file": "UGC", "must": [["60"], ["120"], ["4th", "fourth"]]},
    {"q": "What are the two types of undergraduate internship in the UGC guidelines?",
     "expected": "for enhancing employability, and for developing research aptitude (UGC guidelines, p. 5)",
     "file": "UGC", "must": [["employab"], ["research"]]},
    {"q": "How many activity points must a regular student of a 4-year degree earn under the AICTE policy?",
     "expected": "100 (75 for lateral entry) (AICTE policy, p. 16)", "file": "AICTE", "must": [["100"]]},
    {"q": "When is the end-semester exam for the Agentic AI course BDA403-6N?", "expected": "not in the documents",
     "file": None, "must": None},
    {"q": "What is the Wi-Fi password of the campus library?", "expected": "not in the documents",
     "file": None, "must": None},
    {"q": "What salary do Data Analyst freshers get in campus placements?", "expected": "not in the documents",
     "file": None, "must": None},
]


def judge(item, answer):
    """Correct if: (in the documents) every required group appears and the right file is cited;
    (not in the documents) the answer says it could not find it."""
    a = answer.lower()
    if item["must"] is None:
        return "could not find" in a, "n/a"
    facts = all(any(w in a for w in group) for group in item["must"])
    cited = item["file"].lower() in a
    return facts and cited, "yes" if cited else "no"


def evaluate(chain, label):
    rows = []
    for i, item in enumerate(QUESTIONS, 1):
        answer = ask(chain, item["q"])
        ok, cited = judge(item, answer)
        rows.append({"setting": label, "n": i, "question": item["q"], "expected": item["expected"],
                     "rag_answer": answer.replace("\n", " "), "cited_right_file": cited, "correct": "Y" if ok else "N"})
        time.sleep(4)                       # free-tier rate limit
    acc = sum(r["correct"] == "Y" for r in rows)
    out(f"  {label}: {acc}/10 correct")
    return rows, acc


# After reading every answer myself, these are the cases where the keyword check was wrong.
# Key: (setting starts with, question number) -> reason. All other answers keep the keyword result.
REVIEW = {
    ("", 3): "the handbook has different pass rules per programme; the answer gave another programme's rule "
             "(Architecture, BTech or a 50% overall rule), not the general one on p. 91",
    ("chunk 800, k=4, MMR", 1): "right number (85%) but tied to scholarship eligibility, not the attendance rule",
}


def review():
    """Add 'correct_after_review' to evaluation.csv and both accuracies to summary.csv."""
    path = OUT / "evaluation.csv"
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        reason = next((why for (start, n), why in REVIEW.items()
                       if r["setting"].startswith(start) and int(r["n"]) == n), "")
        r["correct_after_review"] = "N" if reason else r["correct"]
        r["review_note"] = reason
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    settings = list(dict.fromkeys(r["setting"] for r in rows))
    summary = [("setting", "keyword_check_out_of_10", "after_my_review_out_of_10")]
    for st in settings:
        sr = [r for r in rows if r["setting"] == st]
        summary.append((st, sum(r["correct"] == "Y" for r in sr), sum(r["correct_after_review"] == "Y" for r in sr)))
        print(f"  {summary[-1][1]}/10 keyword, {summary[-1][2]}/10 after review  {st}")
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(summary)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--review" in sys.argv:
        return review()
    OUT.mkdir(exist_ok=True)
    if "--rebuild" in sys.argv and DB_ROOT.exists():
        shutil.rmtree(DB_ROOT)
    out(f"Lab 9 RAG run by {getpass.getuser()} on {datetime.datetime.now():%Y-%m-%d %H:%M:%S}, LLM {MODEL}")

    out("\nTask 1: load and split")
    pages = load_documents()
    out(f"  total pages: {len(pages)}")
    chunks = {size: split(pages, size, overlap) for size, overlap in ((800, 100), (400, 50), (1500, 150))}
    out(f"  chunk_size=800, overlap=100 -> {len(chunks[800])} chunks")
    sample = chunks[800][300]
    out(f"  sample chunk 300 ({sample.metadata}):\n  ---\n{sample.page_content}\n  ---")

    out("\nTask 2: embed, store, reload, search")
    stores = {size: vector_store(chunks[size], f"chunks_{size}") for size in chunks}
    stores[800] = vector_store(chunks[800], "chunks_800")       # second call shows the reload from disk
    query = "What happens if a student's attendance is below 85%?"
    out(f"  similarity search: '{query}' (Chroma returns a distance: lower = more similar)")
    for doc, score in stores[800].similarity_search_with_score(query, k=3):
        out(f"  score {score:.3f} | {doc.metadata['source']} p.{doc.metadata['page']} | "
            f"{doc.page_content[:160].replace(chr(10), ' ')}...")

    out("\nTask 3 and 4: RAG chain (chunk 800, k=4, similarity) on 10 questions")
    chain, retriever = make_chain(stores[800], k=4)
    base_rows, base_acc = evaluate(chain, "baseline: chunk 800, k=4, similarity")

    out("\n  Two questions to the LLM WITHOUT RAG:")
    no_rag = []
    for item in QUESTIONS[1], QUESTIONS[4]:
        answer = llm.invoke(item["q"] + " Answer in 2 sentences.").content
        if isinstance(answer, list):        # Gemini can return a list of content parts; keep the text parts
            answer = " ".join(p["text"] for p in answer if isinstance(p, dict) and p.get("type") == "text")
        no_rag.append({"question": item["q"], "expected": item["expected"], "no_rag_answer": answer.replace("\n", " ")})
        out(f"  Q: {item['q']}\n  A (no RAG): {answer}")
        time.sleep(4)

    out("\nTask 5: experiments")
    settings = [
        ("chunk 400, k=4, similarity", stores[400], 4, "similarity"),
        ("chunk 1500, k=4, similarity", stores[1500], 4, "similarity"),
        ("chunk 800, k=2, similarity", stores[800], 2, "similarity"),
        ("chunk 800, k=8, similarity", stores[800], 8, "similarity"),
        ("chunk 800, k=4, MMR", stores[800], 4, "mmr"),
    ]
    all_rows, summary = list(base_rows), [("baseline: chunk 800, k=4, similarity", base_acc)]
    for label, db, k, search_type in settings:
        rows, acc = evaluate(make_chain(db, k, search_type)[0], label)
        all_rows += rows
        summary.append((label, acc))

    with (OUT / "evaluation.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        w.writeheader()
        w.writerows(all_rows)
    with (OUT / "no_rag.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(no_rag[0]))
        w.writeheader()
        w.writerows(no_rag)
    with (OUT / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("setting", "correct_out_of_10")] + summary)
    out("\nSummary:")
    for label, acc in summary:
        out(f"  {acc}/10  {label}")
    (OUT / "run_log.txt").write_text("\n".join(LOG), encoding="utf-8")


if __name__ == "__main__":
    main()
