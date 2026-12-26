import csv
import json
import os

import networkx as nx

from llm import chat


def load_triples(path="triples.csv"):
    with open(path, encoding="utf-8") as f:
        return [(r["subject"], r["relation"], r["object"]) for r in csv.DictReader(f)]


def extract_triples(text):
    """Build triples from free text. Requires a configured LLM."""
    reply = chat('Extract facts as a JSON list of ["subject","RELATION","object"]. '
                 f"Return only JSON.\n\n{text}")
    if reply is None:
        raise RuntimeError("Set LLM_MODEL to extract triples from text")
    reply = reply[reply.find("["): reply.rfind("]") + 1]
    return [tuple(t) for t in json.loads(reply) if len(t) == 3]


class MemoryGraph:
    def __init__(self, triples):
        self.g = nx.MultiDiGraph()
        for s, r, o in triples:
            self.g.add_edge(s, o, relation=r)

    def entities(self):
        return list(self.g.nodes)

    def neighbourhood(self, start, hops):
        near = nx.single_source_shortest_path_length(
            self.g.to_undirected(as_view=True), start, cutoff=hops - 1)
        return {(s, d["relation"], o) for s, o, d in self.g.edges(data=True)
                if s in near or o in near}


class Neo4jGraph:
    def __init__(self, triples):
        from neo4j import GraphDatabase
        self.driver = GraphDatabase.driver(
            os.environ["NEO4J_URI"],
            auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]))
        for s, r, o in triples:  # relation type stored as a property: safe from injection
            self.driver.execute_query(
                "MERGE (a:Entity {name:$s}) MERGE (b:Entity {name:$o}) "
                "MERGE (a)-[:REL {type:$r}]->(b)", s=s, r=r, o=o)

    def entities(self):
        records, _, _ = self.driver.execute_query("MATCH (n:Entity) RETURN n.name AS name")
        return [r["name"] for r in records]

    def neighbourhood(self, start, hops):
        records, _, _ = self.driver.execute_query(
            f"MATCH p=(:Entity {{name:$n}})-[:REL*1..{int(hops)}]-() "
            "UNWIND relationships(p) AS e "
            "RETURN DISTINCT startNode(e).name AS s, e.type AS r, endNode(e).name AS o", n=start)
        return {(r["s"], r["r"], r["o"]) for r in records}


def answer(graph, question, hops=2):
    found = [e for e in graph.entities() if e.lower() in question.lower()]
    facts = sorted(set().union(*(graph.neighbourhood(e, hops) for e in found))) if found else []
    if not facts:
        return {"answer": "No matching entity found in the graph.", "facts": []}
    context = "\n".join(f"{s} -{r}-> {o}" for s, r, o in facts)
    reply = chat(f"Answer using only these graph facts:\n{context}\n\nQuestion: {question}")
    return {"answer": reply or "Related facts:\n" + context, "facts": facts}
