import json
from pathlib import Path

import streamlit as st

from groundcheck import check_groundedness

st.set_page_config(page_title="GroundCheck", page_icon="🔎")
st.title("GroundCheck")
st.write("Check each claim in an AI answer against a reference document.")
cases = json.loads((Path(__file__).parent / "examples/cases.json").read_text(encoding="utf-8"))
options = {"Custom text": {"reference": "", "answer": ""}}
options.update({case["name"]: case for case in cases})
choice = st.selectbox("Try an example", list(options))
case = options[choice]

left, right = st.columns(2)
reference = left.text_area("Reference document", case["reference"], height=180, key="ref" + choice)
answer = right.text_area("AI-generated answer", case["answer"], height=180, key="ans" + choice)
if st.button("Check answer", type="primary"):
    try:
        report = check_groundedness(reference, answer)
    except ValueError as error:
        st.warning(str(error))
        st.stop()

    st.divider()
    score = report["groundedness_score"]
    colors = {"supported": "green", "unsupported": "orange", "contradicted": "red"}
    metrics = st.columns(4)
    metrics[0].metric("Groundedness", f"{score:g}%")
    for column, verdict in zip(metrics[1:], colors):
        column.metric(verdict.title(), report[verdict])
    st.progress(score / 100)
    st.caption("Percentage of claims with a full normalized match. Paraphrases may be missed.")
    st.subheader("Missing Required Facts")
    missing = report["missing_required_facts"]
    if missing:
        st.warning(f"Potentially missing required facts: {len(missing)}")
        for fact in missing:
            st.text(fact)
    else:
        st.write("No potentially missing requirements detected.")
    st.caption("Omissions do not reduce groundedness. Check for paraphrases before treating a requirement as missing.")
    st.subheader("Claim review")
    for index, item in enumerate(report["claims"], 1):
        with st.container(border=True):
            verdict = item["verdict"]
            st.markdown(f"**{index} · :{colors[verdict]}[{verdict.title()}]**")
            st.text(item["claim"])
            st.caption("Closest passage" if verdict == "unsupported" else "Reference evidence")
            st.text(item["evidence"] or "No relevant passage found.")
            st.text(item["explanation"])
