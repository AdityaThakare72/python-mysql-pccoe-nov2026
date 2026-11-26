"""A5-III: Log file analyzer."""
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

SAMPLE = Path(__file__).parent.parent / "data" / "sample_app.log"


def parse_errors(lines):
    """Return a list of (time, category, message) for every ERROR line."""
    errors = []
    for line in lines:
        parts = line.strip().split(" ", 3)          # date, time, level, rest
        if len(parts) < 4 or parts[2] != "ERROR" or "]" not in parts[3]:
            continue                                # skip lines in another format
        rest = parts[3]                             # "[Database] Connection timeout"
        category = rest[1:rest.index("]")]
        message = rest[rest.index("]") + 2:]
        errors.append((f"{parts[0]} {parts[1]}", category, message))
    return errors


st.title("Log Analyzer")
st.write("Upload a log file, or use the sample. Lines look like: `2026-11-20 09:05:42 ERROR [Database] Connection timeout`")

uploaded = st.file_uploader("Log file", type=["log", "txt"])

if uploaded:
    lines = uploaded.getvalue().decode("utf-8", errors="replace").splitlines()
else:
    with open(SAMPLE, encoding="utf-8") as f:
        lines = f.readlines()

errors = parse_errors(lines)
if not errors:
    st.warning("No ERROR lines found in this file.")
    st.stop()

by_category = Counter(cat for _, cat, _ in errors)
by_message = Counter(msg for _, _, msg in errors)

c1, c2, c3 = st.columns(3)
c1.metric("Lines read", len(lines))
c2.metric("Errors", len(errors))
c3.metric("Most common category", by_category.most_common(1)[0][0])

left, right = st.columns(2)
with left:
    st.subheader("Errors by category")
    st.bar_chart(pd.Series(dict(by_category.most_common()), name="errors"))
with right:
    top_n = st.slider("Most frequent errors to show", 1, 10, 5)
    st.subheader(f"Top {top_n} errors")
    st.dataframe(
        pd.DataFrame(by_message.most_common(top_n), columns=["message", "count"]),
        hide_index=True,
    )

st.subheader("Error lines")
category = st.selectbox("Category", ["All"] + sorted(by_category))
table = pd.DataFrame(errors, columns=["time", "category", "message"])
if category != "All":
    table = table[table["category"] == category]
st.dataframe(table, hide_index=True)

report = "ERRORS BY CATEGORY\n" + "".join(f"{c}: {n}\n" for c, n in by_category.most_common())
st.download_button("Download summary", report, file_name="error_summary.txt")
