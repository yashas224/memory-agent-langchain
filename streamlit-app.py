import streamlit as st
import requests

# Streamlit page configuration
st.set_page_config(
    page_title="Memory based LLM",
    page_icon="🧠",
    layout="centered"
)

# Application title
st.title("Memory based LLM")

# Sidebar configuration
st.sidebar.header("Configuration")

session_id = st.sidebar.text_input(
    "session_id",
    value="test",
    key="session_id"
)

endpoint_url = "http://localhost:8000/chat/invoke"

# User query input
user_input = st.text_area(
    "Enter your question:",
    value="what are my previous interactions ?",
    height=100
)

# Invoke API
if st.button("Invoke LLM"):

    payload = {
        "input": {
            "input": user_input
        },
        "config": {
            "configurable": {
                "session_id": session_id
            }
        },
        "kwargs": {
            "additionalProp1": {}
        }
    }

    try:
        response = requests.post(
            endpoint_url,
            json=payload,
            headers={
                "Content-Type": "application/json"
            },
            timeout=60
        )

        if response.status_code == 200:

            result = response.json()

            # Extract output.content
            output_content = (
                result
                .get("output", {})
                .get("content", "")
            )

            st.subheader("LLM Response")

            if output_content:
                st.write(output_content)
            else:
                st.warning("No content returned from LLM")

        else:
            st.error(
                f"API Error: {response.status_code}"
            )
            st.write(response.text)

    except requests.exceptions.Timeout:
        st.error("Request timed out")

    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to LLM")

    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")