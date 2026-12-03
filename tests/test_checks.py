from pathlib import Path

import pytest

from energies_review_mcp import checks
from energies_review_mcp.extract import load

SAMPLE = Path(__file__).parent / "fixtures" / "sample_manuscript.md"


def by_id(res, id_):
    return [f for f in res["findings"] if f["id"] == id_][0]


@pytest.fixture(scope="module")
def result():
    return checks.run_all(load(str(SAMPLE)))


def test_sections_detected():
    ms = load(str(SAMPLE))
    keys = {s.key for s in ms.sections}
    assert {"abstract", "keywords", "introduction", "methods", "results", "discussion", "conclusions",
            "author_contributions", "funding", "data_availability", "acknowledgments", "conflicts",
            "references"} <= keys


def test_reference_order_and_unused(result):
    assert by_id(result, "CL-G1")["status"] == "FAIL"
    g5 = by_id(result, "CL-G5")
    assert g5["status"] == "FAIL" and "[4]" in g5["note"]


def test_abstract_headings_flagged(result):
    assert by_id(result, "CL-C6")["status"] == "PARTIAL"


def test_statements(result):
    assert by_id(result, "ED-A5")["status"] == "FAIL"          # "data not shown"
    assert by_id(result, "ED-A2")["status"] == "PARTIAL"       # on request, no reason
    assert by_id(result, "ED-D2")["status"] == "PARTIAL"       # GenAI without version/responsibility
    assert by_id(result, "CL-F6/ED-F2")["status"] == "PASS"


def test_units_numbers_acronyms(result):
    assert "ft" in by_id(result, "CL-D5")["note"]
    assert "2,5" in by_id(result, "CL-E4")["note"]
    assert "120000" in by_id(result, "CL-E6")["note"]
    note = by_id(result, "CL-D4")["note"]
    assert "PMU" in note and "DG" not in note.split("never defined")[-1].split(";")[0].split(", ")


def test_figure_order(result):
    assert "[2, 1]" in by_id(result, "CL-E3")["note"]


def test_docx_roundtrip(tmp_path):
    docx = pytest.importorskip("docx")
    d = docx.Document()
    for line in SAMPLE.read_text(encoding="utf-8").splitlines():
        d.add_paragraph(line)
    p = tmp_path / "m.docx"
    d.save(p)
    res = checks.run_all(load(str(p)))
    assert by_id(res, "CL-G1")["status"] == "FAIL"
    assert any(f["id"] == "CL-D6" for f in res["findings"])


def test_pasted_text():
    res = checks.run_all(load(text="Abstract: short.\n\nKeywords: a; b; c\n"))
    assert by_id(res, "CL-C8")["status"] == "PASS"
    assert by_id(res, "CL-F4/ED-A1")["status"] == "FAIL"
