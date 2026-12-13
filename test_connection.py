
import streamlit as st
import gspread

# Read credentials from Streamlit secrets
credentials = dict(st.secrets["gcp_service_account"])

# Authenticate with Google
client = gspread.service_account_from_dict(credentials)

# Your Google Spreadsheet ID
SPREADSHEET_ID = "1ydzOuJ_LpoiIB1CZwiqkQHyWQIfL8lJs_IBBJkbnNcA"

# Connect to spreadsheet
spreadsheet = client.open_by_key(SPREADSHEET_ID)

# Access the Students worksheet
sheet = spreadsheet.worksheet("Students")

st.title("Google Sheets Connection Test")

st.success("Successfully connected to Google Sheets!")

st.write("Spreadsheet:", spreadsheet.title)
st.write("Worksheet:", sheet.title)

# Test inserting one record
if st.button("Insert Test Record"):

    test_data = [
        "TEST001",
        "1001",
        "Test Student",
        "CSE",
        "2026",
        3,
        "A",
        "CS101",
        "Python Programming",
        85,
        8.5
    ]

    sheet.append_row(test_data)

    st.success("Test record inserted successfully!")

# Display records
st.subheader("Current Student Records")

st.dataframe(sheet.get_all_records())
