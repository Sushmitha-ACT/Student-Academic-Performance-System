import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Student Academic Performance System",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------------------------
# 2. Dashboard title
# --------------------------------------------------
st.title("🎓 Student Academic Performance System")
st.write("Analyze student marks, grades, and academic performance.")

# --------------------------------------------------
# 3. Subject list
# --------------------------------------------------
subjects = [
    "Python",
    "Java",
    "DBMS",
    "Mathematics",
    "Computer Networks"
]

# --------------------------------------------------
# 4. Student data storage
# --------------------------------------------------
# Records remain available during the current Streamlit session.
if "students" not in st.session_state:
    st.session_state.students = []


# --------------------------------------------------
# 5. Calculation functions
# --------------------------------------------------
def calculate_total(marks):
    """Return the total of all subject marks."""
    return sum(marks.values())


def calculate_average(marks):
    """Return the average mark across the subjects."""
    if not marks:
        return 0
    return calculate_total(marks) / len(marks)


def calculate_grade(average):
    """Assign a grade based on the student's average."""
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    elif average >= 35:
        return "E"
    else:
        return "F"


def calculate_result(marks):
    """A student passes only if every subject mark is at least 35."""
    if all(mark >= 35 for mark in marks.values()):
        return "Pass"
    return "Fail"


def prepare_student_data(student):
    """Create calculated details for one student."""
    marks = student["Marks"]
    total = calculate_total(marks)
    average = calculate_average(marks)

    return {
        "Name": student["Name"],
        "Register Number": student["Register Number"],
        "Department": student["Department"],
        "Total Marks": total,
        "Average": round(average, 2),
        "Grade": calculate_grade(average),
        "Result": calculate_result(marks)
    }


# --------------------------------------------------
# 6. Student details input form
# --------------------------------------------------
st.header("📝 Student Details Input Form")

with st.form("student_details_form", clear_on_submit=True):
    name = st.text_input("Student Name")
    register_no = st.text_input("Register Number")

    department = st.selectbox(
        "Department",
        ["CSE", "IT", "ECE", "EEE", "Mechanical", "Civil", "Other"]
    )

    st.subheader("Enter Subject Marks")

    marks = {}
    columns = st.columns(2)

    for index, subject in enumerate(subjects):
        with columns[index % 2]:
            marks[subject] = st.number_input(
                f"{subject} (0–100)",
                min_value=0.0,
                max_value=100.0,
                value=0.0,
                step=1.0,
                key=f"mark_{subject}"
            )

    submitted = st.form_submit_button("Add Student")

    if submitted:
        if not name.strip() or not register_no.strip():
            st.error("Please enter the student name and register number.")
        elif any(
            student["Register Number"].strip().lower()
            == register_no.strip().lower()
            for student in st.session_state.students
        ):
            st.error("This register number already exists.")
        else:
            student = {
                "Name": name.strip(),
                "Register Number": register_no.strip(),
                "Department": department,
                "Marks": marks.copy()
            }
            st.session_state.students.append(student)
            st.success(f"Student {name.strip()} added successfully!")


# --------------------------------------------------
# 7. Student records table
# --------------------------------------------------
st.header("📋 Student Records")

if st.session_state.students:
    record_rows = []

    for student in st.session_state.students:
        row = {
            "Name": student["Name"],
            "Register Number": student["Register Number"],
            "Department": student["Department"]
        }
        row.update(student["Marks"])
        record_rows.append(row)

    records_df = pd.DataFrame(record_rows)
    st.dataframe(records_df, use_container_width=True)
else:
    st.info("No student records added yet. Use the form above to add a student.")


# --------------------------------------------------
# 8. Student performance summary
# --------------------------------------------------
st.header("📊 Student Performance Summary")

if st.session_state.students:
    summary_rows = [
        prepare_student_data(student)
        for student in st.session_state.students
    ]
    summary_df = pd.DataFrame(summary_rows)

    # Overall class metrics
    total_students = len(summary_df)
    class_average = summary_df["Average"].mean()
    passed_students = int((summary_df["Result"] == "Pass").sum())
    failed_students = int((summary_df["Result"] == "Fail").sum())

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("Total Students", total_students)
    metric2.metric("Class Average", f"{class_average:.2f}%")
    metric3.metric("Passed Students", passed_students)
    metric4.metric("Failed Students", failed_students)

    st.subheader("Individual Academic Reports")
    st.dataframe(summary_df, use_container_width=True)

    # Select a student to view their detailed report
    student_options = {
        f'{student["Name"]} ({student["Register Number"]})': index
        for index, student in enumerate(st.session_state.students)
    }

    selected_label = st.selectbox(
        "Select a student to view the detailed report",
        list(student_options.keys())
    )

    selected_student = st.session_state.students[
        student_options[selected_label]
    ]
    selected_marks = selected_student["Marks"]
    selected_total = calculate_total(selected_marks)
    selected_average = calculate_average(selected_marks)
    selected_grade = calculate_grade(selected_average)
    selected_result = calculate_result(selected_marks)

    st.subheader(f'Academic Report: {selected_student["Name"]}')

    report1, report2, report3, report4 = st.columns(4)
    report1.metric("Total Marks", f"{selected_total:.0f} / 500")
    report2.metric("Average", f"{selected_average:.2f}%")
    report3.metric("Grade", selected_grade)
    report4.metric("Result", selected_result)

    # Subject-wise marks chart for the selected student
    marks_df = pd.DataFrame({
        "Subject": list(selected_marks.keys()),
        "Marks": list(selected_marks.values())
    })

    st.subheader("Subject-wise Marks")
    marks_chart = px.bar(
        marks_df,
        x="Subject",
        y="Marks",
        text="Marks",
        title=f'Subject-wise Marks for {selected_student["Name"]}',
        range_y=[0, 100]
    )
    marks_chart.update_traces(textposition="outside")
    st.plotly_chart(marks_chart, use_container_width=True)

else:
    st.info("Add student records to view the performance summary and academic reports.")
