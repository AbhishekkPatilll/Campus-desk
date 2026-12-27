# Prepare for the live call (do not submit)

* **Why Qwen2.5 3B?** Under the 4B limit, runs on a laptop, follows instructions. Be ready to say you did not benchmark other models unless you do.
* **What is BM25?** Keyword ranking: rare words count more, long chunks are normalised.
* **What are embeddings?** Text turned into numbers so similar meanings sit close together.
* **What is reciprocal rank fusion?** Each list gives a chunk 1/(60+rank); the sums are sorted.
* **Why temperature 0?** Repeatable answers for a fair test.
* **Why chunks with overlap?** So a rule split across a boundary still appears whole.
* **Can it still hallucinate?** Yes. The prompt reduces it; it does not guarantee it.
* **Weakness of your test?** 25 questions is small, and the regex grading needs human review.
* **Why this document and not the AICTE one?** It is a public university document, which the brief allows.
