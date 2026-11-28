# Application File
import json
# json.dumps() → Python data ➜ JSON string
# json.loads() → JSON string ➜ Python data
import streamlit as st
from UI import load_theme
from Pages.SaveTask import page_tasks
from Pages.ExecuteCalls import page_calls
from Pages.Dashboard import page_dashboard

# Import contact-saving function
from DataBase import save_contacts


# Streamlit Page Configuration
st.set_page_config(
    page_title="Cerberus",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # Save contacts in DB
    load_theme()
    save_contacts()
    pg = st.navigation(
        [
            st.Page(page_tasks, title='Save Tasks'),
            st.Page(page_calls, title='Execute Calls'),
            st.Page(page_dashboard, title='Dashboard')
        ]
    )
    pg.run()

if __name__ == '__main__':
    main()