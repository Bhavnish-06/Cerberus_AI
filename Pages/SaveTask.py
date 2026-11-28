
import streamlit as st
import time
from AIAgent import agentic_save
from UI import hero


def page_tasks():

    hero(
        "Task Assistant",
        "Tell Cerberus what you want to delegate. "
        "Your AI assistant will organize and save it."
    )

    # Horizontal feature cards
    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("### 💬 Natural Language")
            st.caption("Describe your task in simple language.")

    with col2:
        with st.container(border=True):
            st.markdown("### ⚡ Smart Task Management")
            st.caption("Create, update, delete and list tasks.")

    st.divider()

    st.markdown("### Chat with Cerberus")
    st.caption("Example: Call Avneet and ask about his work progress.")

    if 'messages' not in st.session_state:
        st.session_state.messages = []

    # Previous messages
    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    user_input = st.chat_input("Type your task here...")

    if user_input:

        message = {
            'role': 'user',
            'content': user_input
        }

        st.session_state.messages.append(message)

        with st.chat_message('user'):
            st.markdown(user_input)

        input_list = [
            {"role": "user", "content": user_input}
        ]

        with st.chat_message('assistant'):

            with st.spinner("Cerberus is thinking..."):
                result = agentic_save(input_list=input_list)

            message = {
                'role': 'assistant',
                'content': result
            }

            st.session_state.messages.append(message)

            typing_placeholder = st.empty()
            typing_text = ''

            for character in message['content']:
                typing_text += character
                typing_placeholder.markdown(typing_text)
                time.sleep(0.01)

    if st.session_state.messages:

        st.divider()

        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()
