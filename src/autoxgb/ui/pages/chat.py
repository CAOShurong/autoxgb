"""Chat interface page for AutoXGBoost Studio."""

import streamlit as st
import pandas as pd
from pathlib import Path

from autoxgb.ui.conversational import ConversationalAssistant, Intent


def render_chat_page():
    """Render the conversational AI chat page."""
    st.title("💬 Chat with AutoXGBoost")
    st.markdown("**Stage 6: Human-in-the-Loop Studio**")
    st.markdown("Ask me anything about training models, generating forecasts, or analyzing data!")

    # Initialize assistant in session state
    if 'assistant' not in st.session_state:
        st.session_state.assistant = ConversationalAssistant(llm_provider="local")

    if 'messages' not in st.session_state:
        st.session_state.messages = []
        # Add welcome message
        st.session_state.messages.append({
            'role': 'assistant',
            'content': """👋 Hi! I'm your AutoXGBoost assistant.

I can help you with:
- Training classification and regression models
- Building time-series forecasters
- Analyzing your data
- Generating forecasts with confidence intervals
- Explaining model predictions

What would you like to do today?""",
            'actions': []
        })

    # Sidebar: Dataset upload
    with st.sidebar:
        st.header("📁 Dataset")

        uploaded_file = st.file_uploader("Upload CSV", type=['csv'])

        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.session_state.assistant.load_dataset(df, uploaded_file.name)
                st.success(f"Loaded {len(df)} rows, {len(df.columns)} columns")

                # Show preview
                with st.expander("Preview"):
                    st.dataframe(df.head())

                # Column selection
                st.subheader("Columns")
                target = st.selectbox("Target", options=[None] + list(df.columns))
                if target:
                    st.session_state.assistant.set_target(target)

                timestamp = st.selectbox("Timestamp (optional)", options=[None] + list(df.columns))
                if timestamp:
                    st.session_state.assistant.set_timestamp(timestamp)

            except Exception as e:
                st.error(f"Error loading file: {e}")

        # Show context
        context = st.session_state.assistant.get_context()
        if context.dataset is not None:
            st.info(f"**Loaded:** {context.dataset_name}")
            if context.target_column:
                st.info(f"**Target:** {context.target_column}")
            if context.timestamp_column:
                st.info(f"**Timestamp:** {context.timestamp_column}")

        # Quick actions
        st.subheader("⚡ Quick Actions")
        if st.button("📊 Analyze Data"):
            user_input = "Analyze my dataset"
            st.session_state.pending_message = user_input
            st.rerun()

        if st.button("🎯 Train Model"):
            user_input = "Train a model on my data"
            st.session_state.pending_message = user_input
            st.rerun()

        if st.button("📈 Generate Forecast"):
            user_input = "Generate a 30-day forecast"
            st.session_state.pending_message = user_input
            st.rerun()

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

            # Show action buttons
            if message.get('actions'):
                cols = st.columns(len(message['actions']))
                for i, action in enumerate(message['actions']):
                    with cols[i]:
                        if st.button(action['label'], key=f"action_{len(st.session_state.messages)}_{i}"):
                            # Handle action click
                            st.session_state.pending_action = action
                            st.rerun()

            # Show data if present
            if message.get('data') is not None:
                st.dataframe(message['data'])

    # Handle pending message from quick actions
    if hasattr(st.session_state, 'pending_message'):
        user_input = st.session_state.pending_message
        del st.session_state.pending_message

        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': user_input
        })

        # Get assistant response
        with st.spinner("Thinking..."):
            response = st.session_state.assistant.chat(user_input)

        # Add assistant response
        st.session_state.messages.append({
            'role': 'assistant',
            'content': response['message'],
            'actions': response.get('actions', []),
            'data': response.get('data')
        })

        st.rerun()

    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': prompt
        })

        # Display user message immediately
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.assistant.chat(prompt)

            st.markdown(response['message'])

            # Show action buttons
            if response.get('actions'):
                cols = st.columns(len(response['actions']))
                for i, action in enumerate(response['actions']):
                    with cols[i]:
                        if st.button(action['label'], key=f"new_action_{i}"):
                            st.session_state.pending_action = action
                            st.rerun()

            # Show data if present
            if response.get('data') is not None:
                st.dataframe(response['data'])

        # Add assistant response to history
        st.session_state.messages.append({
            'role': 'assistant',
            'content': response['message'],
            'actions': response.get('actions', []),
            'data': response.get('data')
        })

    # Handle pending actions
    if hasattr(st.session_state, 'pending_action'):
        action = st.session_state.pending_action
        del st.session_state.pending_action

        # Execute action based on type
        if action['type'] == 'train':
            st.info("Training model with default settings...")
            # TODO: Implement training
        elif action['type'] == 'generate_forecast':
            st.info(f"Generating forecast...")
            # TODO: Implement forecasting
        elif action['type'] == 'show_stats':
            if st.session_state.assistant.context.dataset is not None:
                st.dataframe(st.session_state.assistant.context.dataset.describe())

    # Footer with tips
    with st.expander("💡 Tips"):
        st.markdown("""
        **Try asking:**
        - "Train a classifier to predict customer churn"
        - "Generate a 30-day sales forecast"
        - "Explain why this prediction was made"
        - "What are the most important features?"
        - "Analyze my dataset and find issues"
        - "Optimize the model's hyperparameters"

        **Quick commands:**
        - Use the sidebar to upload data
        - Click Quick Actions for common tasks
        - Buttons appear in responses for 1-click actions
        """)


if __name__ == "__main__":
    st.set_page_config(
        page_title="AutoXGB Chat",
        page_icon="💬",
        layout="wide"
    )
    render_chat_page()
