import streamlit as st
import google.generativeai as genai
import PyPDF2
from pdf2image import convert_from_bytes
import pytesseract
import tempfile

# --- Streamlit setup ---
st.set_page_config(page_title="🎯 Resume & Portfolio Chatbot", layout="centered")
st.title("🤖 AI Resume & Portfolio Tailor Chatbot")

# --- Gemini API key ---
api_key = st.text_input("🔑 Enter your Gemini API Key:", type="password")
if not api_key:
    st.info("Please enter your Gemini API key to start.")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("models/gemini-2.5-pro")

# --- Session memory ---
if "resume_text" not in st.session_state:
    st.session_state.resume_text = None
if "filename" not in st.session_state:
    st.session_state.filename = None

# --- PDF upload ---
st.subheader("📄 Upload Your Resume or Portfolio")
uploaded_file = st.file_uploader("Upload a PDF file", type=["pdf"])

if uploaded_file:
    try:
        # Try PyPDF2 first
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

        # If PyPDF2 fails to extract text, use OCR
        if not text.strip():
            st.info("⚡ PDF may be scanned. Trying OCR...")
            images = convert_from_bytes(uploaded_file.read())
            ocr_text = ""
            for img in images:
                ocr_text += pytesseract.image_to_string(img) + "\n"
            text = ocr_text

        if not text.strip():
            st.error("⚠️ Could not extract any text from PDF. Please try a text-based PDF.")
        else:
            st.session_state.resume_text = text
            st.session_state.filename = uploaded_file.name
            st.success(f"✅ Resume '{uploaded_file.name}' uploaded and extracted successfully!")
    except Exception as e:
        st.error(f"⚠️ Error reading PDF: {e}")

# --- Question input ---
st.subheader("💬 Ask Career-Specific Questions")
question = st.text_area(
    "Ask about your resume or portfolio — e.g., 'How can I improve my skills section?' or 'Tailor this resume for a data analyst role:'",
    placeholder="Type your question here...",
)

# --- Analyze ---
if st.button("Analyze / Tailor Resume"):
    if not st.session_state.resume_text:
        st.warning("⚠️ Please upload a resume PDF first.")
    elif not question.strip():
        st.warning("⚠️ Please enter a question.")
    else:
        with st.spinner("Analyzing your resume with Gemini... 🤖"):
            try:
                prompt = f"""
You are a professional career assistant and resume coach.

Below is the content of a user's resume/portfolio:

-------------------
{st.session_state.resume_text[:15000]}
-------------------

User's request:
{question}

Your task:
- Give detailed, practical feedback.
- Suggest concrete improvements (skills, phrasing, structure).
- When tailoring for a role, rewrite relevant parts professionally.
- Maintain a supportive, career-coaching tone.
"""
                response = model.generate_content(prompt)
                st.success("✅ Tailored Response:")
                st.write(response.text.strip())
            except Exception as e:
                st.error(f"⚠️ Error during analysis: {e}")

st.caption("💡 Tip: This bot can handle both text-based and scanned PDFs. Use Gemini 2.5 Pro for reasoning-heavy resume feedback.")
