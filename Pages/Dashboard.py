
import streamlit as st
from UI import hero


def page_dashboard():

    hero(
        "Dashboard",
        "Monitor your tasks and get an overview of Cerberus."
    )

    try:
        from DataBase import get_tasks

        tasks = get_tasks({}) or []

        # Task statistics
        total = len(tasks)

        pending = sum(
            1 for t in tasks if t.get("status") == "pending"
        )

        calling = sum(
            1 for t in tasks if t.get("status") == "calling"
        )

        completed = sum(
            1 for t in tasks if t.get("status") == "completed"
        )

        failed = sum(
            1 for t in tasks if t.get("status") == "failed"
        )

        st.markdown("### 📊 Task Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tasks", total)
        col2.metric("Pending", pending)
        col3.metric("Completed", completed)

        col4, col5 = st.columns(2)

        col4.metric("Currently Calling", calling)
        col5.metric("Failed", failed)

        st.divider()

        st.markdown("### 📋 Recent Tasks")

        if not tasks:

            st.info(
                "No tasks found. Start by creating a task "
                "on the Save Tasks page."
            )

        else:

            def sort_key(task):
                created = task.get("created_at")
                return created.timestamp() if hasattr(
                    created, "timestamp"
                ) else 0

            recent_tasks = sorted(
                tasks,
                key=sort_key,
                reverse=True
            )[:10]

            for index, task in enumerate(recent_tasks, start=1):

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.markdown(
                            f"**{index}. {task.get('title', 'Untitled')}**"
                        )

                    with col2:
                        st.markdown(
                            f"**{task.get('status', 'unknown').upper()}**"
                        )

                    st.caption(
                        f"Action: {task.get('action', 'Not specified')} "
                        f"| Contact: {task.get('name') or 'Not provided'}"
                    )

        st.divider()

        st.markdown("### 🤖 About Cerberus")

        with st.container(border=True):
            st.write(
                "Cerberus is an AI-powered task delegation assistant. "
                "It uses natural language processing to organize tasks "
                "and an AI voice agent to execute calling tasks."
            )

    except Exception as e:
        st.error(f"Unable to load dashboard: {e}")
