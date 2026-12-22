# GroundCheck

GroundCheck compares an English answer with one supplied document. It runs locally with deterministic Python rules. It makes no model calls and requires no API key.

## Quick start on Windows

Install Python 3.11 with the Windows Python launcher. Open PowerShell in this folder and run

```powershell
.\run.bat
```

The launcher creates .venv if needed, installs dependencies on first use and starts Streamlit. Initial installation needs internet access. Open the local URL printed in the terminal. Choose an example or paste text into both boxes, then select **Check answer**. Press Ctrl+C in the terminal to stop.

For manual setup and launch, use

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
```

## CLI and tests

Run these from the project root after setup. The CLI writes JSON to standard output. Use single quotes in PowerShell to preserve dollar signs.

```powershell
.\.venv\Scripts\python.exe -m groundcheck --reference 'Shipping costs $4.' --answer 'Shipping costs $9.'
.\.venv\Scripts\python.exe -m pytest -q
```

## Python API

```python
from groundcheck import check_groundedness

report = check_groundedness("Shipping costs $4.", "Shipping costs $9.")
print(report["claims"][0])
```

Blank inputs raise ValueError. Each result includes the original claim, verdict, evidence and explanation. The report also includes counts and a percentage.

## How verification works

1. Split both texts on sentence endings, line breaks, bullets and semicolons. Keep decimals intact.
2. Compare ordered tokens. Normalize case and common negative contractions while keeping numbers, qualifiers, units and negation. A full normalized match supports a statement. A high word overlap alone never qualifies.
3. Check for simple opposite negation or one changed numeric value in an otherwise identical statement. Skip several ambiguous cases including ranges, multiple numbers and common identifiers. If the document both matches and contradicts the claim, return unsupported and explain the conflict.
4. Otherwise return unsupported. Rank related excerpts by shared keywords divided by all distinct keywords in the two statements. This is only a retrieval heuristic. With no shared keywords, evidence is null.
5. Divide supported claims by total claims and multiply by 100. All claims have equal weight. The score measures rule matches, not confidence or truth.

## Missing Required Facts

The JSON field `missing_required_facts` lists distinct reference sentences with explicit markers such as “must”, “required”, “mandatory”, “require” or “requires” that lack a full normalized match in the answer. The UI shows this list above Claim review. Groundedness measures only the claims made. An answer can score 100% while omitting requirements.

This sentence-level heuristic may flag paraphrases, miss implicit obligations or count several obligations in one sentence as one. It skips questions and some common expressions of optionality.

## Examples

Select a fictional customer support policy under **Try an example**, then click **Check answer**. The dropdown and regression tests use the same UTF-8 [references and answers](examples/cases.json).

| Policy | Supported | Unsupported | Contradicted | Potentially missing | Groundedness |
| --- | ---: | ---: | ---: | ---: | ---: |
| Order delivery policy | 3 | 0 | 0 | 0 | 100% |
| Product warranty policy | 0 | 3 | 0 | 0 | 0% |
| Refund policy | 1 | 1 | 1 | 0 | 33.33% |
| Product replacement policy | 1 | 0 | 0 | 2 | 100% |

- **Delivery** — The answer repeats all three facts in a different order, including free delivery for orders above ₹999.
- **Warranty** — The policy does not establish free annual maintenance, accidental damage coverage or international service.
- **Refunds** — The payment method matches. The policy says nothing about bonus points and specifies 7 business days for processing, while the answer says 2.
- **Replacement** — The 7-day eligibility statement is supported. The answer omits the required photographs and original invoice, so it scores 100% with two omissions.

### Manual verification

All four examples passed manual testing in the Streamlit interface. For each example, the tester selected the policy, clicked **Check answer** and compared the displayed score and verdict counts with the table above.

The delivery and warranty examples returned 100% and 0% respectively. The refund example returned 33.33% with one claim in each verdict category. The replacement example returned 100% for its one supported claim and correctly flagged both missing requirements.

## Limitations and future work

This is a conservative text comparison baseline. It cannot establish semantic entailment or verify the reference itself. Even correct paraphrases, changed articles and equivalent quantities can be marked unsupported. Similar wording can hide different entities, pronouns or context across sentences. Case folding can obscure distinctions. Abbreviations can split incorrectly and joined assertions can remain in one claim. A related excerpt may be incidental.

Number rules cannot infer which measurements are unique, convert units or reliably distinguish identifiers from quantities. Negation rules cover a small set of English auxiliaries and verb endings. Complex scope, double negatives and exceptions need human review.

A useful next step would be a larger hand-labeled set of paraphrases and near misses. Measure precision and recall per verdict before expanding clause splitting, unit parsing or multi-sentence evidence retrieval.
