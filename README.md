# Campus Desk: on-device question answering

Answers questions about NMAM Institute of Technology's B.Tech AI & Data Science
"Regulations and Curriculum" (public PDF, over 40 pages) and shows the page and passage used.
The model runs locally. No API key, no cloud model.

## Run it (under 10 minutes on a normal broadband connection)

Needs Python 3.10+, 8 GB RAM, about 3 GB free disk, and [Ollama](https://ollama.com/download).

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python download.py                 # fetches the PDF once
streamlit run app.py
```

## Measure

```bash
python evaluate.py bm25            # before
python evaluate.py hybrid          # after (one change: retrieval method)
python report.py                   # writes results/evaluation.xlsx and RESULTS.md
```

Check every verdict in the sheet by hand, correct column H or I, save, then run
`python report.py --keep-verdicts`.

## How it works

1. `pdfplumber` extracts text page by page; each page is cut into 180-word chunks with 40 words of overlap.
2. BM25 ranks chunks by keywords. Hybrid also ranks them by embedding similarity and merges the two lists with reciprocal rank fusion.
3. The top 4 chunks go to Qwen2.5 3B at temperature 0, with an instruction to reply `NOT_FOUND` if the answer is absent.

## How it is scored

* Answerable question: correct only if the reply contains the expected facts.
* Unanswerable question: correct only if it replies `NOT_FOUND`.
* Made up: it answered an unanswerable question, or gave a wrong answer instead of refusing (flagged for manual review).
* Response time excludes the first model load. RAM is the sampled peak of Ollama plus the script.

## Known limits

Tables lose their layout in text extraction. Scanned PDFs are not supported. One document at a time.
