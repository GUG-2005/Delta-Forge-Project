import streamlit as st
import os
from dotenv import load_dotenv
from google import genai
from PyPDF2 import PdfReader


load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("GOOGLE_API_KEY not found. Please set it in your .env file.")
    st.stop()

# 2. Create Gemini Client (NEW API)

client = genai.Client(api_key=GOOGLE_API_KEY)

# 3. Gemini response function
def get_gemini_output(pdf_text, prompt):
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=[pdf_text, prompt]
    )
    return response.text

# 4. Read PDF
def read_pdf(uploaded_file):
    if uploaded_file is None:
        raise FileNotFoundError("No file uploaded")

    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text

# 5. Streamlit UI setup
st.set_page_config(page_title="ResumeATS Pro", layout="wide")

# Apple-style UI
st.markdown("""
<style>
.main {
    background-color: #f5f5f7;
    color: #1d1d1f;
}
.stButton>button {
    background-color: #0071e3;
    color: white;
    border-radius: 20px;
    padding: 8px 20px;
}
.stTextInput>div>div>input,
.stTextArea textarea {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("ResumeATS Pro")
st.subheader("Optimize Your Resume for ATS and Land Your Dream Job")

# 6. Inputs
uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
job_description = st.text_area("Enter the job description (optional)")

analysis_option = st.radio(
    "Choose analysis type:",
    ["Quick Scan", "Detailed Analysis", "ATS Optimization"]
)

# 7. Main Action
if st.button("Analyze Resume"):
    if uploaded_file is None:
        st.error("Please upload a resume.")
        st.stop()

    pdf_text = read_pdf(uploaded_file)

    if analysis_option == "Quick Scan":
        prompt = f"""
You are an expert resume reviewer.

Tasks:
1. Identify the most suitable profession.
2. List 3 strengths.
3. Suggest 2 improvements.
4. Give an ATS score out of 100.

Resume:
{pdf_text}

Job Description:
{job_description}
"""

    elif analysis_option == "Detailed Analysis":
        prompt = f"""
You are an expert resume reviewer.

Tasks:
1. Identify best-fit profession.
2. List 5 strengths.
3. Suggest 3–5 improvements.
4. Rate Impact, Brevity, Style, Structure, Skills (out of 10).
5. Review major sections.
6. Give ATS score out of 100 with breakdown.

Resume:
{pdf_text}

Job Description:
{job_description}
"""

    else:  # ATS Optimization
        prompt = f"""
You are an ATS optimization expert.

Tasks:
1. Identify missing keywords.
2. Suggest ATS-friendly formatting.
3. Improve keyword density naturally.
4. Give 3–5 tailoring tips.
5. Provide ATS compatibility score out of 100.

Resume:
{pdf_text}

Job Description:
{job_description}
"""

    with st.spinner("Analyzing resume with Gemini AI..."):
        response = get_gemini_output(pdf_text, prompt)

    st.subheader("Analysis Results")
    st.write(response)

    # 8. Follow-up Chat

    st.subheader("Ask Questions About Your Resume")
    user_question = st.text_input("Ask anything about your resume:")

    if user_question:
        chat_prompt = f"""
Based on the resume and previous analysis, answer this question clearly:

Question:
{user_question}

Resume:
{pdf_text}

Previous Analysis:
{response}
"""
        chat_response = get_gemini_output(pdf_text, chat_prompt)
        st.write(chat_response)

# 9. Sidebar Resources
st.sidebar.title("Resources")
st.sidebar.markdown("""
- [Resume Writing Tips](https://cdn-careerservices.fas.harvard.edu/wp-content/uploads/sites/161/2023/08/College-resume-and-cover-letter-4.pdf)
- [ATS Optimization Guide](https://career.io/career-advice/create-an-optimized-ats-resume)
- [Interview Preparation](https://hbr.org/2021/11/10-common-job-interview-questions-and-how-to-answer-them)
""")

# 10. Feedback
st.sidebar.title("Feedback")
st.sidebar.text_area("Help us improve!")
st.sidebar.button("Submit Feedback")
