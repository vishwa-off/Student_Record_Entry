
import streamlit as st
import pandas as pd
import gspread
import uuid

# ----------------------------------
# APPLICATION CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Student Registration",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Registration Portal")
st.write("Register your academic details using the form below.")

FILE_COLUMNS = [
    "Student_ID",
    "Roll_No",
    "Name",
    "Department",
    "Batch",
    "Semester",
    "Section",
    "Course_Code",
    "Course_Name",
    "Assignment_Marks",
    "CGPA"
]


# ----------------------------------
# GOOGLE SHEETS CONNECTION
# ----------------------------------

@st.cache_resource
def connect_google_sheets():

    credentials = dict(st.secrets["gcp_service_account"])

    client = gspread.service_account_from_dict(credentials)

    spreadsheet = client.open_by_key(
        st.secrets["spreadsheet_id"]
    )

    sheet = spreadsheet.worksheet("Students")

    return sheet


try:
    sheet = connect_google_sheets()

except Exception:
    st.error(
        "Unable to connect to Google Sheets. "
        "Please check your application configuration."
    )
    st.stop()


# ----------------------------------
# STUDENT REGISTRATION FORM
# ----------------------------------

st.subheader("Student Information")

with st.form("student_registration", clear_on_submit=True):

    col1, col2 = st.columns(2)

    with col1:

        roll_no = st.text_input("Roll Number")

        name = st.text_input("Student Name")

        department = st.selectbox(
            "Department",
            ["CSE", "IT", "ECE", "EEE", "MECH", "CIVIL", "OTHER"]
        )

        batch = st.text_input(
            "Batch",
            placeholder="Example: 2023-2027"
        )

        semester = st.number_input(
            "Semester",
            min_value=1,
            max_value=8,
            step=1
        )

    with col2:

        section = st.selectbox(
            "Section",
            ["A", "B", "C", "D", "OTHER"]
        )

        course_code = st.text_input("Course Code")

        course_name = st.text_input("Course Name")

        assignment_marks = st.number_input(
            "Assignment Marks",
            min_value=0,
            max_value=100,
            step=1
        )

        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            step=0.1,
            format="%.2f"
        )

    submitted = st.form_submit_button(
        "Submit Student Details",
        use_container_width=True
    )


# ----------------------------------
# VALIDATION AND DATA INSERTION
# ----------------------------------

if submitted:

    if not all([
        roll_no.strip(),
        name.strip(),
        batch.strip(),
        course_code.strip(),
        course_name.strip()
    ]):

        st.error("Please fill in all mandatory fields.")

    else:

        try:

            # Retrieve existing student records
            existing_records = sheet.get_all_records()

            # Check duplicate Roll Number
            existing_roll_numbers = [
                str(record.get("Roll_No", "")).strip().casefold()
                for record in existing_records
            ]

            if roll_no.strip().casefold() in existing_roll_numbers:

                st.error("This Roll Number is already registered.")

            else:

                # Generate unique Student ID
                student_id = str(uuid.uuid4())

                # Prepare student record
                new_record = [
                    student_id,
                    roll_no.strip(),
                    name.strip(),
                    department,
                    batch.strip(),
                    int(semester),
                    section,
                    course_code.strip(),
                    course_name.strip(),
                    int(assignment_marks),
                    float(cgpa)
                ]

                # Append new record to Google Sheets
                sheet.append_row(
                    new_record,
                    value_input_option="RAW"
                )

                st.success(
                    "Student details submitted successfully!"
                )

                st.write("Student ID:", student_id)

        except Exception:
            st.error(
                "Unable to save the record. "
                "Please try again or contact the administrator."
            )


# ----------------------------------
# ADMIN SECTION
# ----------------------------------

st.divider()

st.subheader("Administrator Dashboard")

admin_password = st.text_input(
    "Enter administrator password",
    type="password"
)

if st.button("View Student Records"):

    if admin_password != st.secrets["admin_password"]:

        st.error("Invalid administrator password.")

    else:

        try:

            records = sheet.get_all_records()

            data = pd.DataFrame(
                records,
                columns=FILE_COLUMNS
            )

            st.success(
                f"Total registered records: {len(data)}"
            )

            st.dataframe(
                data,
                use_container_width=True
            )

            # Convert records into CSV
            csv_data = data.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Student Records as CSV",
                data=csv_data,
                file_name="student_records.csv",
                mime="text/csv"
            )

        except Exception:
            st.error("Unable to retrieve student records.")
