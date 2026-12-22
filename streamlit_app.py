
import os

import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv


# Load API settings from the project's .env file.
load_dotenv()

API_URL = os.getenv(
    "AGROLENS_API_URL",
    "http://127.0.0.1:8000/query"
)

API_KEY = os.getenv("AGROLENS_API_KEY")


# Configure the application.
st.set_page_config(
    page_title="AgroLens | Market Intelligence",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Store the most recent successful result across reruns.
if "result" not in st.session_state:
    st.session_state.result = None

if "last_question" not in st.session_state:
    st.session_state.last_question = ""


# Apply a minimalist visual theme.
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background-color: #F8F9F5;
        color: #24352C;
        font-family: 'DM Sans', sans-serif;
    }

    .block-container {
        max-width: 1050px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        color: #183D2B !important;
        font-family: 'DM Sans', sans-serif !important;
    }

    .brand {
        font-family: 'Playfair Display', serif;
        font-size: 2.4rem;
        font-weight: 700;
        color: #183D2B;
        letter-spacing: -1px;
    }

    .tagline {
        color: #718077;
        font-size: 0.95rem;
        margin-top: -8px;
    }

    .section-label {
        color: #66806E;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    .stTextArea textarea {
        background-color: #FFFFFF;
        border: 1px solid #DDE5DC;
        border-radius: 12px;
        color: #24352C;
        font-size: 1rem;
        padding: 16px;
    }

    .stTextArea textarea:focus {
        border-color: #315F43;
        box-shadow: 0 0 0 1px #315F43;
    }

    .stButton button,
    .stFormSubmitButton button {
        background-color: #24543A;
        color: white;
        border: none;
        border-radius: 9px;
        padding: 0.55rem 1.5rem;
        font-weight: 600;
        transition: background-color 0.2s ease;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        background-color: #183D2B;
        color: white;
        border: none;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E5EAE3;
        border-radius: 12px;
        padding: 18px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #E5EAE3;
        border-radius: 10px;
        overflow: hidden;
    }

    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E5EAE3;
        border-radius: 10px;
    }

    .footer {
        color: #87948A;
        font-size: 0.8rem;
        text-align: center;
        padding-top: 3rem;
    }

    #MainMenu, footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# Header and branding.
st.markdown(
    '<div class="brand">AgroLens<span style="color:#B18B45">.</span></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="tagline">Agricultural intelligence for Ghana.</div>',
    unsafe_allow_html=True
)

st.write("")
st.divider()

# Main introduction.
st.markdown(
    '<div class="section-label">AI MARKET INTELLIGENCE</div>',
    unsafe_allow_html=True
)

st.markdown("## Ask better questions about agriculture.")

st.markdown(
    "Explore agricultural prices, production trends and weather "
    "patterns using natural language."
)

st.write("")


# Example questions users can explore.
st.markdown("**Need inspiration? Try asking:**")

examples = [
    "Which regions recorded the highest rainfall in 2024?",
    "Show the average maize price by market.",
    "Compare maize production across years."
]

for example in examples:
    if st.button(example, key=example, use_container_width=True):
        st.session_state.selected_question = example


# Read the selected example, if one was clicked.
selected_question = st.session_state.get("selected_question", "")

st.write("")


# Question input and submission.
with st.form("agrolens_question_form"):
    question = st.text_area(
        "YOUR QUESTION",
        value=selected_question,
        placeholder="Ask AgroLens anything about Ghana's agricultural data...",
        height=110,
        label_visibility="collapsed"
    )

    submitted = st.form_submit_button(
        "Ask AgroLens  →",
        use_container_width=True
    )


# Submit the question to FastAPI.
if submitted:
    if not question.strip():
        st.warning("Please enter a question.")

    elif not API_KEY:
        st.error("API authentication is not configured.")

    else:
        headers = {
            "X-API-Key": API_KEY
        }

        payload = {
            "question": question.strip()
        }

        try:
            with st.spinner("AgroLens is analysing your question..."):
                response = requests.post(
                    API_URL,
                    json=payload,
                    headers=headers,
                    timeout=90
                )

            if not response.ok:
                try:
                    detail = response.json().get(
                        "detail",
                        "The request could not be completed."
                    )
                except ValueError:
                    detail = "The request could not be completed."

                st.error(f"Request failed: {detail}")

            else:
                # Save the successful result for display.
                st.session_state.result = response.json()
                st.session_state.last_question = question.strip()

                # Clear the selected example after submission.
                st.session_state.selected_question = ""

        except requests.Timeout:
            st.error("The request timed out. Please try again.")

        except requests.RequestException:
            st.error(
                "Unable to connect to AgroLens. "
                "Check that the API server is running."
            )


# Display the latest successful result.
if st.session_state.result is not None:
    result = st.session_state.result

    st.write("")
    st.divider()

    st.markdown(
        '<div class="section-label">YOUR ANALYSIS</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"### {st.session_state.last_question}")

    # Display the result summary.
    metric_col, status_col = st.columns([1, 2])

    with metric_col:
        st.metric(
            "Rows returned",
            result["row_count"]
        )

    with status_col:
        st.markdown("")
        st.success("Query completed successfully")

    # Display the query results.
    st.markdown("#### Results")

    dataframe = pd.DataFrame(
        result["rows"],
        columns=result["columns"]
    )

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True
    )

    # Allow users to inspect the SQL generated by DeepSeek.
    with st.expander("View generated SQL"):
        st.code(
            result["sql"],
            language="sql"
        )

    # Allow users to download the results.
    csv_data = dataframe.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download results as CSV",
        data=csv_data,
        file_name="agrolens_results.csv",
        mime="text/csv"
    )


# Footer.
st.markdown("""
<div class="footer">
    AGROLENS · GHANA AGRICULTURAL MARKET INTELLIGENCE
</div>
""", unsafe_allow_html=True)
