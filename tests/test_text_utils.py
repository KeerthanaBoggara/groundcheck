from groundcheck.text_utils import split_claims, tokens


def test_split():
    assert split_claims("1. Cost is $2.50. Open daily;\n- No pets.") == [
        "Cost is $2.50.", "Open daily", "No pets."
    ]


def test_normalization():
    assert tokens("Only 5.5 kg isn't enough.") == [
        "only", "5.5", "kg", "is", "not", "enough"
    ]
