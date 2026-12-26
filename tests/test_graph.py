from graph import MemoryGraph, answer, load_triples


def test_multi_hop():
    graph = MemoryGraph(load_triples())
    facts = answer(graph, "What do Ravi's projects use?", hops=2)["facts"]
    assert ("Project Atlas", "USES", "Neo4j") in facts
    assert ("Project Atlas", "USES", "Neo4j") not in answer(graph, "Ravi", hops=1)["facts"]


def test_unknown_entity():
    assert answer(MemoryGraph(load_triples()), "Who is Zed?")["facts"] == []
