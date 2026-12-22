import json
from pathlib import Path
import subprocess
import sys

import pytest

from groundcheck import check_groundedness

CASES = json.loads((Path(__file__).parents[1] / "examples/cases.json").read_text(encoding="utf-8"))


def test_delivery_rupee_symbol():
    case = CASES[0]
    assert "₹999" in case["reference"] and "₹999" in case["answer"]
    report = check_groundedness(case["reference"], case["answer"])
    assert report["claims"][0]["evidence"] == "Delivery is free for orders above ₹999."


def test_missing_requirements_do_not_reduce_groundedness():
    case = CASES[3]
    report = check_groundedness(case["reference"], case["answer"])
    assert report["groundedness_score"] == 100
    assert report["supported"] == report["total_claims"] == 1
    assert report["missing_required_facts"] == [
        "Customers must provide photographs of the damaged product.",
        "The original invoice is required."
    ]


def test_optional_repeated_and_covered_requirements():
    reference = ("ID is required. Parking is not mandatory. You must not smoke. "
                 "You must not smoke. Is payment required?")
    assert check_groundedness(reference, "ID is required.")["missing_required_facts"] == [
        "You must not smoke."
    ]


@pytest.mark.parametrize("reference,answer,expected", [
    ("The shop sells coffee.", "The shop sells coffee only.", "unsupported"),
    ("The shop sells coffee.", "The shop sells coffee in Paris.", "unsupported"),
    ("Returns require receipts.", "Returns require receipts on weekends.", "unsupported"),
    ("Ada hired Bob.", "Bob hired Ada.", "unsupported"),
    ("Shipping costs $4.", "Shipping costs $9.", "contradicted"),
    ("The rate is 2.5%.", "The rate is 3%.", "contradicted"),
    ("Alder opened in 2015.", "Alder opened in 2018.", "contradicted"),
    ("The shop accepts returns.", "The shop does not accept returns.", "contradicted"),
    ("Shipping isn't free.", "Shipping is free.", "contradicted"),
    ("Shipping is not free.", "Shipping isn't free.", "supported"),
    ("Alder has 5 stores.", "Birch has 7 stores.", "unsupported"),
    ("Alder has 5 stores.", "Alder has 7 employees.", "unsupported"),
    ("Range is 5 km.", "Range is 7 miles.", "unsupported"),
    ("Capacity is 5 MB.", "Capacity is 5 Mb.", "unsupported"),
    ("Room 5 is open.", "Room 7 is open.", "unsupported"),
    ("Range is up to 5 km.", "Range is up to 3 km.", "unsupported"),
    ("Alder has 5 stores.", "Whales swim.", "unsupported"),
    ("The fee is $4. The fee is $5.", "The fee is $4.", "unsupported"),
])
def test_verdict(reference, answer, expected):
    item = check_groundedness(reference, answer)["claims"][0]
    assert item["verdict"] == expected
    assert item["explanation"]
    if answer == "Whales swim.":
        assert item["evidence"] is None


@pytest.mark.parametrize("reference,answer", [("", "Hello"), ("Hi", "  "), ("...", "")])
def test_empty(reference, answer):
    with pytest.raises(ValueError):
        check_groundedness(reference, answer)


@pytest.mark.parametrize("index,expected,score", [
    (0, ["supported"] * 3, 100),
    (1, ["unsupported"] * 3, 0),
    (2, ["supported", "unsupported", "contradicted"], 33.33),
])
def test_examples(index, expected, score):
    case = CASES[index]
    report = check_groundedness(case["reference"], case["answer"])
    assert [item["verdict"] for item in report["claims"]] == expected
    assert report["groundedness_score"] == score
    assert report["missing_required_facts"] == []
    for verdict in ("supported", "unsupported", "contradicted"):
        assert report[verdict] == expected.count(verdict)


def test_cli():
    result = subprocess.run(
        [sys.executable, "-m", "groundcheck", "--reference", "Tea costs $3. Coffee costs $5.",
         "--answer", "Coffee costs $4."], check=True, capture_output=True, text=True
    )
    report = json.loads(result.stdout)
    assert report["contradicted"] == 1
    assert report["claims"][0]["evidence"] == "Coffee costs $5."
