"""Student Performance Analyzer as a web app.

Run with:  streamlit run student_analyzer_app.py
"""
import csv
from pathlib import Path

import streamlit as st

# the CSV sits next to this file, wherever the app is run from
MARKS_FILE = Path(__file__).parent / "sample_marks.csv"
SUBJECTS = ["maths", "physics", "chemistry", "english", "python"]


# ---------- same functions as the notebook ----------

def load_students(path):
    students = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            marks = [int(row[s]) for s in SUBJECTS]
            students.append({"name": row["name"], "marks": marks})
    return students


def get_grade(avg):
    if avg >= 75:
        return "A"
    if avg >= 60:
        return "B"
    if avg >= 40:
        return "C"
    return "F"


def analyze(students):
    for s in students:
        s["total"] = sum(s["marks"])
        s["average"] = round(s["total"] / len(s["marks"]), 2)
        s["grade"] = get_grade(s["average"])
    return students


# ---------- calculate ----------

students = analyze(load_students(MARKS_FILE))
class_avg = sum(s["average"] for s in students) / len(students)
topper = max(students, key=lambda s: s["total"])

# ---------- show it on the web page ----------

st.title("Student Performance Analyzer")

col1, col2 = st.columns(2)
col1.metric("Class average", f"{class_avg:.2f}")
col2.metric("Topper", topper["name"], f"{topper['total']} marks")


st.subheader("All students")
st.table([
    {"Name": s["name"], "Total": s["total"], "Average": f"{s['average']:.2f}", "Grade": s["grade"]}
    for s in students
])

st.subheader("Above class average")
for s in students:
    if s["average"] > class_avg:
        st.write(f"- {s['name']} ({s['average']})")

st.subheader("Check one student")
names = [s["name"] for s in students]
chosen = st.selectbox("Choose a student", names)

student = students[names.index(chosen)]
st.table([dict(zip(SUBJECTS, student["marks"]))])
st.write(f"Total **{student['total']}**, average **{student['average']}**, grade **{student['grade']}**")
