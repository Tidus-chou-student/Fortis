from eval.metrics import (
    citation_present,
    looks_like_hallucination,
    point_coverage,
    summarize,
)


def test_point_coverage_basic():
    answer = "OWASP A01 Broken Access Control and A03 Injection are key."
    points = ["Broken Access Control", "Injection", "Cryptographic Failures"]
    score = point_coverage(answer, points)
    assert 0.6 <= score <= 0.7


def test_citation_present_general():
    assert citation_present("According to the NIST CSF document, ...")

def test_citation_present_gl20():
    assert citation_present("Under GL20 , the insurer must report within 72 hours.")

def test_citation_absent_for_plain_text():
    assert not citation_present("hello world")

def test_hallucination_marker():
    assert looks_like_hallucination("Using built-in stub responses (no model loaded)")
    assert not looks_like_hallucination("Broken Access Control is A01.")

def test_summarize_empty():
    s = summarize([])
    assert s["count"] == 0
    assert s["mean_coverage"] == 0.0