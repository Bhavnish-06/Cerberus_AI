# Application File
import json
# json.dumps() → Python data ➜ JSON string
# json.loads() → JSON string ➜ Python data
import streamlit as st
from Pages.SaveTask import page_tasks
from Pages.ExecuteCalls import page_calls
from Pages.Dashboard import page_dashboard


def main():
    # Save contacts in DB
    pg = st.navigation(
        [
            st.Page(page_tasks, title ='Save Tasks'),
            st.Page(page_calls, title ='Execute Calls'),
            st.Page(page_dashboard, title ='Dashboard')
        ]
    )
    pg.run()

if __name__ == '__main__':
    main()