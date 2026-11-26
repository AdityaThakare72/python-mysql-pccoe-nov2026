"""A5-I: Student performance analyzer."""
from pathlib import Path

import pandas as pd
import streamlit as st

SAMPLE = Path(__file__).parent.parent / "data" / "sample_marks.csv"


def get_grade(avg):
    if avg >= 75:
        return "A"
    if avg >= 60:
        return "B"
    if avg >= 40:
        return "C"
    return "F"


def analyze(df, subjects):
    df = df.copy()
    df["total"] = df[subjects].sum(axis=1)
    df["average"] = df[subjects].mean(axis=1).round(2)
    df["grade"] = df["average"].apply(get_grade)
    return df


st.title("Student Performance Analyzer")
st.write("Upload a marks CSV (one row per student, one column per subject), or use the sample file.")

uploaded = st.file_uploader("Marks CSV", type="csv")

try:
    df = pd.read_csv(uploaded if uploaded else SAMPLE)
except Exception as e:
    st.error(f"Could not read the file: {e}")
    st.stop()

# every numeric column except the roll number counts as a subject
subjects = [c for c in df.select_dtypes("number").columns if c != "roll_no"]
if not subjects:
    st.error("No numeric subject columns found in this file.")
    st.stop()

subjects = st.multiselect("Subjects to include", subjects, default=subjects)
if not subjects:
    st.warning("Pick at least one subject.")
    st.stop()

result = analyze(df, subjects)
class_avg = result["average"].mean()
topper = result.loc[result["total"].idxmax()]

c1, c2, c3 = st.columns(3)
c1.metric("Students", len(result))
c2.metric("Class average", f"{class_avg:.2f}")
c3.metric("Topper", topper["name"], f"{topper['total']} marks")

st.subheader("All students")
st.dataframe(result[["name"] + subjects + ["total", "average", "grade"]], hide_index=True)

left, right = st.columns(2)
with left:
    st.subheader("Above class average")
    above = result[result["average"] > class_avg]
    st.dataframe(above[["name", "average", "grade"]], hide_index=True)
with right:
    st.subheader("Average by student")
    st.bar_chart(result.set_index("name")["average"])

st.download_button(
    "Download report CSV",
    result.to_csv(index=False),
    file_name="marks_report.csv",
    mime="text/csv",
)
