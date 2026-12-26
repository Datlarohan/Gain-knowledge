# GraphRAG Knowledge Assistant

Answers relationship questions by walking a knowledge graph, then passing the facts to an LLM.

## Architecture
`triples -> graph (NetworkX or Neo4j) -> entity match -> multi-hop traversal -> LLM answer`

## Quick start
```bash
pip install -r requirements.txt
pytest -q
```
On Google Colab, upload the zip, then run `!unzip -q ai-projects.zip` and `%cd ai-projects/graphrag-assistant` and put `!` before shell commands.

## Run
```bash
python main.py "What technology is used by projects Ravi works on?"
```

## Using a real model
Without settings the project runs in offline demo mode. To use an OpenAI-compatible API, see `.env.example`.

## Notes
- Edit `triples.csv` to use your own data.
- `graph.extract_triples(text)` builds triples from text with an LLM.
- For Neo4j set `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`.

## Limitations
- The Neo4j backend has not been run against a live server.
- Entity matching is by exact name, so names must appear in the question.
- Offline mode lists the related facts and does not write an answer.
- Uses the Neo4j driver directly, not LangChain.
