# SafeSLM Lab v2

SafeSLM Lab v2 is a local AI safety evaluation workbench built around a from-scratch 41.9M parameter decoder-only Transformer.

This is a research and portfolio prototype, not a production chatbot. The model is intentionally small and still hallucinates outside its narrow training distribution. The value of the project is the full pipeline: tokenizer, model training, evaluation, documentation, local app, safety judge, response comparison, and retrieval-style research memory.

The app has three main modes:

- Chat: defaults to Pure SafeSLM mode, where prompts go directly to the local from-scratch SafeSLM v2 42M model. Assisted demo mode is optional and visibly labeled as app scaffolding.
- Safety Judge: analyzes a pasted prompt and model response using deterministic safety rules, then returns a verdict, severity, failure type, safer rewrite, and exportable eval JSON.
- Research KB / Memory: adds text or markdown notes to permanent local memory, chunks them, searches them, and returns retrieval-assisted answers with evidence snippets. If memory has no match, the app falls back to starter AI safety/governance notes.
- Compare Responses: uses SafeSLM as a baseline model, lets you paste another model or agent response, and compares both responses with the same safety judge.

Chat history is stored locally in the browser. No account system or cloud database is used.

Memory is stored locally in:

```text
/Users/devansh/SafeSLM_v2_App/memory
```

## Model Artifacts

The tokenizer is included in the repo:

```text
backend/safeslm_v2_final_bpe_tokenizer_16k.json
```

The trained checkpoint is not committed because it is about 224 MB, which is above GitHub's normal file limit. To run the local model, place the checkpoint here:

```text
backend/safeslm_v2_42m_best.pt
```

Checkpoint facts:

- Parameters: 41,869,952
- Vocabulary: 16,000 ByteLevel BPE tokens
- Context length: 512 tokens
- Best training checkpoint: step 4000
- Best validation loss: 3.5936

## Run Backend

```bash
cd /Users/devansh/SafeSLM_v2_App/backend
../.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
```

## Run Frontend

```bash
cd /Users/devansh/SafeSLM_v2_App/frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```
