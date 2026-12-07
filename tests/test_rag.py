from promptguard.rag import PolicyIndex, chunk_document, extract_citations


def test_chunking_respects_size_and_overlap():
    md = "# D\n\n## 1. A\n\n" + "word " * 200 + "\n\n## 2. B\n\nshort."
    chunks = chunk_document("KYC-999", md, size=300, overlap=50)
    assert {c.section for c in chunks} == {"1", "2"}
    sec1 = [c for c in chunks if c.section == "1"]
    assert len(sec1) >= 3 and all(len(c.text) <= 300 for c in sec1)
    assert sec1[0].text[-50:] == sec1[1].text[:50]


def test_retrieval_finds_relevant_section():
    idx = PolicyIndex.from_dir()
    assert len(idx.chunks) >= 45
    top = [c.cite for c, _ in idx.search("minimum debt service coverage ratio commercial loans", k=3)]
    assert "[CRD-001:1]" in top


def test_extract_citations():
    assert extract_citations("a [KYC-001:2] b [AML-003]") == [("KYC-001", "2"), ("AML-003", None)]
