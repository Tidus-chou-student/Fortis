from enhancements.threat_intel.ioc_extractor import extract_iocs


SAMPLE = """
Attacker 203.0.113.45 contacted evil.example.com and https://malware.test/payload.bin.
Hash: d41d8cd98f00b204e9800998ecf8427e
SHA256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
CVE-2024-12345 was exploited. Contact admin@evil.example.com.
"""


def test_extract_common_iocs():
    iocs = extract_iocs(SAMPLE)
    assert "203.0.113.45" in iocs["ipv4"]
    assert "evil.example.com" in iocs["domains"]
    assert any("malware.test" in u for u in iocs["urls"])
    assert "d41d8cd98f00b204e9800998ecf8427e" in iocs["md5"]
    assert "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" in iocs["sha256"]
    assert "CVE-2024-12345" in iocs["cve"]
    assert "admin@evil.example.com" in iocs["emails"]


def test_dedupe_case_insensitive():
    text = "Example.COM and example.com and EXAMPLE.com"
    iocs = extract_iocs(text)
    assert len(iocs["domains"]) == 1