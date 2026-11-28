
import streamlit as st
from UI import hero


def page_calls():

    hero(
        "Execute Calls",
        "Initiate AI-powered calls and monitor your calling tasks."
    )

    st.markdown("### Call Management")

    col1, col2 = st.columns(2)

    with col1:
        execute_clicked = st.button(
            "📞 Execute Pending Calls",
            type="primary",
            use_container_width=True
        )

    with col2:
        refresh_clicked = st.button(
            "🔄 Refresh Call Status",
            use_container_width=True
        )

    if execute_clicked:

        try:
            from CallerAgent import execute_pending_calls

            with st.spinner("Cerberus is initiating calls..."):
                messages = execute_pending_calls()

            for message in messages:
                st.success(message)

        except Exception as e:
            st.error(f"Unable to execute calls: {e}")

    if refresh_clicked:

        try:
            from CallerAgent import fetch_conversation_status

            with st.spinner("Checking call status..."):
                messages = fetch_conversation_status()

            for message in messages:
                st.info(message)

        except Exception as e:
            st.error(f"Unable to refresh call status: {e}")

    st.divider()

    st.markdown("### 📋 Your Call Tasks")

    try:
        from DataBase import get_tasks

        tasks = get_tasks({"action": "call"})

        if not tasks:
            st.info(
                "No call tasks found. Create a call task "
                "from the Save Tasks page."
            )
            return

        st.caption(f"Total call tasks: {len(tasks)}")

        for index, task in enumerate(tasks, start=1):

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"**{index}. {task.get('title', 'Untitled Task')}**"
                    )

                with col2:
                    st.markdown(
                        f"**{task.get('status', 'unknown').upper()}**"
                    )

                st.write(
                    f"**Contact:** {task.get('name') or 'Not provided'}"
                )

                st.write(
                    f"**Description:** "
                    f"{task.get('description', 'No description')}"
                )

                if task.get("phone_called"):
                    st.write(
                        f"**Phone Called:** {task['phone_called']}"
                    )

                if task.get("error"):
                    st.error(task["error"])

    except Exception as e:
        st.error(f"Unable to load call tasks: {e}")
