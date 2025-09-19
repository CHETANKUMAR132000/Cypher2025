import os
import streamlit as st
import requests

from dotenv import load_dotenv
load_dotenv()
# Load API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("❌ Please set your GROQ_API_KEY environment variable.")
    st.stop()

# Groq API endpoint
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "openai/gpt-oss-120b"  # You can use other Groq models

def analyze_code(code: str):
    """Send code to Groq API for debugging & explanation."""
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a Python code debugger and explainer."},
            {"role": "user", "content": f"Analyze the following Python code:\n\n{code}\n\nProvide:\n1. Explanation\n2. Bugs/Issues\n3. Fixed code"}
        ],
        "temperature": 0.3,
    }

    response = requests.post(API_URL, headers=headers, json=payload)

    if response.status_code != 200:
        return f"Error: {response.text}"

    return response.json()["choices"][0]["message"]["content"]

# Streamlit UI
st.set_page_config(page_title="🛠️ Code Debugger & Explainer", layout="wide")

st.title("🛠️ Real-time Code Debugger & Explainer")
st.write("Paste your Python code below and get explanations, issues, and fixes instantly using **Groq API**.")

code_input = st.text_area("Paste Python Code Here:", height=300)

if st.button("🔍 Analyze Code"):
    if code_input.strip():
        with st.spinner("Analyzing code with Groq..."):
            result = analyze_code(code_input)

        # Split result into sections
        parts = result.split("\n")
        explanation, bugs, fixed_code = [], [], []
        section = None

        for line in parts:
            if "Explanation" in line:
                section = "exp"
            elif "Bugs" in line or "Issues" in line:
                section = "bugs"
            elif "Fixed code" in line:
                section = "fix"
            else:
                if section == "exp":
                    explanation.append(line)
                elif section == "bugs":
                    bugs.append(line)
                elif section == "fix":
                    fixed_code.append(line)

        tab1, tab2, tab3 = st.tabs(["📖 Explanation", "🐞 Bugs/Issues", "✅ Fixed Code"])
        with tab1:
            st.markdown("\n".join(explanation) if explanation else "No explanation found.")
        with tab2:
            st.markdown("\n".join(bugs) if bugs else "No issues found.")
        with tab3:
            st.code("\n".join(fixed_code), language="python" if fixed_code else "text")

    else:
        st.warning("⚠️ Please paste some code first.")
