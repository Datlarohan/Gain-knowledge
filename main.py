import os
import sys

from graph import MemoryGraph, Neo4jGraph, answer, load_triples

backend = Neo4jGraph if os.getenv("NEO4J_URI") else MemoryGraph
question = " ".join(sys.argv[1:]) or "What technology is used by projects Ravi works on?"
print(answer(backend(load_triples()), question)["answer"])
