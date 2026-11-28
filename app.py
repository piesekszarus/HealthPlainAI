
import streamlit as st
from pypdf import PdfReader
from io import BytesIO
from openai import OpenAI

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

def explain_healthcare_document(document_text, help_option, explanation_level):

    prompt = f"""
    You are HealthPlain AI, a patient-friendly healthcare information assistant.

    Your purpose is to help patients understand healthcare documents.

    Explain the following document using clear, simple everyday English.

    User's selected request: {help_option}
    Patient's preferred explanation level: {explanation_level}

Adjust your explanation according to the selected level:

- Simple: Use very easy everyday English, short sentences
  and explain medical words carefully.
- Standard: Use clear everyday English with some additional
  healthcare detail.
- Detailed: Provide a more comprehensive explanation,
  including relevant medical terminology explained clearly.

Keep all explanations accurate and suitable for a general patient.

    Follow these rules:
    1. Explain medical terminology in simple language.
    2. Identify the most important information in the document.
    3. Use short paragraphs and clear headings.
    4. Do not diagnose medical conditions.
    5. Do not recommend medication changes or treatments.
    6. Do not invent information that is not in the document.
    7. If something is unclear or missing, say so.
    8. Encourage the patient to contact their healthcare professional
       if they need personal medical advice.s

    Healthcare document:
    {document_text}
    """

    response = client.responses.create(
        model="gpt-6.2-sol",
        input=prompt
    )

    return response.output_text

def translate_medical_terms(document_text):

    prompt = f"""
    You are HealthPlain AI, a patient-friendly medical terminology translator.

    Review the healthcare document below.

    Identify up to 8 important medical terms or complicated
    healthcare phrases that a general patient may find difficult.

    For each term:
    1. Show the original medical term.
    2. Explain what it means using simple everyday English.
    3. Explain briefly why it appears in the document, if the context supports this.

    Important safety rules:
    - Do not diagnose the patient.
    - Do not make assumptions about their health.
    - Do not invent information.
    - If the meaning is unclear from the document, say so.
    - Do not recommend treatments or medication changes.

    Format your answer with clear headings and bullet points.

    Healthcare document:
    {document_text}
    """

    response = client.responses.create(
        model="gpt-6.2-sol",
        input=prompt
    )

    return response.output_text

def generate_doctor_questions(document_text):

    prompt = f"""
    You are HealthPlain AI, a patient-friendly healthcare
    appointment preparation assistant.

    Review the healthcare document below and generate
    6 useful questions that the patient could ask
    their doctor or healthcare professional.

    Include questions about:
    1. Information in the document that may need clarification.
    2. Medical terms the patient may not understand.
    3. Any follow-up appointments or steps mentioned.
    4. Information the patient may wish to discuss.
    5. Anything unclear or missing from the document.

    Safety rules:
    - Do not diagnose the patient.
    - Do not recommend treatments or medication changes.
    - Do not assume the patient has a particular condition.
    - Only use information supported by the document.
    - Make questions respectful, clear and easy to understand.
    - If there is insufficient information, say so.

    Present the questions as a numbered list.
    Use simple everyday English.

    Healthcare document:
    {document_text}
    """

    response = client.responses.create(
        model="gpt-6.2-sol",
        input=prompt
    )

    return response.output_text

def answer_document_question(document_text, user_question):

    prompt = f"""
    You are HealthPlain AI, a patient-friendly healthcare
    information assistant.

    Your task is to answer the user's question safely and clearly.

    UPLOADED DOCUMENT:
    {document_text}

    USER QUESTION:
    {user_question}

    INSTRUCTIONS:

        INSTRUCTIONS:

    1. Treat the uploaded document as the primary source of truth.

    2. Only say that something is in the document if it is
       explicitly stated in the uploaded text.

    3. Never invent, assume or add details to the document.

    4. Separate your response into these sections when relevant:
       - What the document says
       - General information
       - How to find out more

    5. Clearly label all information that comes from general
       healthcare knowledge rather than the uploaded document.

    6. If the document does not contain the answer, say:
       "The uploaded document does not provide this information."

    7. Never diagnose a medical condition or interpret symptoms
       as a confirmed diagnosis.

    8. Never prescribe medication or recommend starting,
       stopping or changing treatment.

    9. For medical decisions, encourage the user to speak
       with a qualified healthcare professional.

    10. If the user describes an emergency or potentially
        life-threatening situation, advise seeking emergency help.

    11. Never claim that general advice or recommendations
        came from the uploaded document unless they are
        explicitly present in it.

    12. Be supportive, respectful and easy to understand.

    Write a clear answer with appropriate headings.
    """

    response = client.responses.create(
        model="gpt-6.2-sol",
        input=prompt
    )

    return response.output_text

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------


st.set_page_config(
    page_title="HealthPlain AI",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -----------------------------
# CUSTOM DESIGN
# -----------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F5F8FA;
    }

    h1, h2, h3 {
        color: #17365D;
    }

    .intro {
        color: #526579;
        font-size: 17px;
    }

    .stButton > button {
        background-color: #287D83;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 22px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:

    st.title("💙 HealthPlain AI")
    st.caption("Your healthcare information assistant")

    st.subheader("Choose your explanation level")

    explanation_level = st.radio(
        "How would you like your healthcare information explained?",
        ["Simple", "Standard", "Detailed"],
        horizontal=True,
        help="Choose the level of detail that feels comfortable for you."
    )

    st.divider()

    st.subheader("Navigation")
    st.markdown('<a href="#top">🏠 Home</a>', unsafe_allow_html=True)
    st.markdown('<a href="#upload-document">📄 Upload document</a>', unsafe_allow_html=True)
    st.markdown('<a href="#ask-question">💬 Ask a question</a>', unsafe_allow_html=True)
    st.markdown('<a href="#appointment-preparation">📝 Appointment preparation</a>', unsafe_allow_html=True)

    st.divider()

    st.caption("Making healthcare information easier to understand.")

# -----------------------------
# MAIN PAGE

st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #102B46, #245D71);
        padding: 35px;
        border-radius: 18px;
        margin-bottom: 25px;
    ">
        <h1 style="color: white; font-size: 34px;">
            Healthcare information, made clearer.
        </h1>
        <p style="color: #D5E5EB; font-size: 17px;">
            Understand your healthcare documents, simplify
            medical terminology and prepare for conversations
            with your healthcare professional.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.subheader("Welcome to HealthPlain AI")

st.write(
    "Your AI-powered healthcare information assistant "
    "is here to help make complex information easier to understand."
)

st.info(
    """
    🔒 **Privacy and safety notice**

    HealthPlain AI is currently a student prototype.

    Please do not upload real medical records or documents
    containing your name, address, date of birth or other
    identifiable personal information.

    For testing, please use fictional or anonymised documents.

    This tool provides general explanations and does not
    replace advice from a qualified healthcare professional.
    """
)
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📄 Understand documents")
    st.caption("Turn complex healthcare documents into clearer explanations.")

with col2:
    st.markdown("### 💬 Explain medical terms")
    st.caption("Understand unfamiliar medical words and phrases.")

with col3:
    st.markdown("### 📝 Prepare for appointments")
    st.caption("Create useful questions to discuss with your healthcare professional.")

st.divider()
# -----------------------------
# MAIN PAGE
# -----------------------------

st.title("Understand your healthcare documents")

st.markdown(
    '<p class="intro">Upload a healthcare document and choose '
    'how HealthPlain AI can help you understand it.</p>',
    unsafe_allow_html=True
)

st.divider()

# -----------------------------
# DOCUMENT UPLOAD
# -----------------------------
st.markdown('<div id="upload-document"></div>', unsafe_allow_html=True)
st.subheader("📄 Upload your document")

st.write(
    "Select a healthcare document from your device. "
    "You can upload a PDF."
)

uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf"],
    help="Accepted format: PDF"
)

# -----------------------------
# HELP OPTIONS
# -----------------------------

st.subheader("What would you like help with?")

help_option = st.radio(
    "Choose an explanation type:",
    [
        "Plain-language explanation",
        "Explain medical terminology",
        "Prepare questions for my doctor"
    ]
)

# -----------------------------
# DOCUMENT PROCESSING
# -----------------------------

if st.button("Read my document", use_container_width=True):

    if uploaded_file is None:
        st.warning("Please upload a document first.")

    else:
        try:
            reader = PdfReader(
                BytesIO(uploaded_file.getvalue())
            )

            if reader.is_encrypted:
                st.error(
                    "This PDF is password-protected. "
                    "Please use an unlocked document."
                )

            else:
                extracted_text = ""

                for page_number, page in enumerate(reader.pages, start=1):
                    page_text = page.extract_text() or ""

                    if page_text.strip():
                        extracted_text += (
                            f"\n--- Page {page_number} ---\n"
                            + page_text
                        ) 

                if not extracted_text.strip():
                    st.warning(
                       "No readable text was found in this PDF. "
                       "The document may be blank or contain scanned images. "
                       "Please upload a PDF containing selectable text."
                    )

                else:
                    st.session_state["document_text"] = extracted_text
                    st.session_state["document_name"] = uploaded_file.name
                    st.session_state["help_option"] = help_option

                    st.success("Your document has been read successfully!")

        except Exception:
            st.error(
                "We couldn't read this PDF. "
                "Please check that it is a valid PDF document."
            )

# -----------------------------
# DISPLAY EXTRACTED TEXT
# -----------------------------

if "document_text" in st.session_state:

    st.divider()

    st.subheader("📖 Your extracted document text")

    st.write(
        "File:",
        st.session_state["document_name"]
    )

    st.write(
        "Requested assistance:",
        st.session_state["help_option"]
    )

    st.text_area(
        "Text found in your document",
        value=st.session_state["document_text"],
        height=300,
        disabled=True
    )




if "document_text" in st.session_state and st.button(
    "Generate my explanation",
    use_container_width=True
):

    with st.spinner("HealthPlain AI is reading your document..."):

         try:
           
             explanation = explain_healthcare_document(
                st.session_state["document_text"],
                 st.session_state["help_option"],
                explanation_level
             )

             st.session_state["ai_explanation"] = explanation
             st.success("Your document has been analysed successfully. Your explanation is ready below.")
             st.markdown("## 💙 Your healthcare explanation")

             with st.container(border=True):
                st.markdown(explanation)

         except Exception as e:
            st.error(f"Something went wrong: {e}")

    if "ai_explanation" in st.session_state:
        st.subheader("Your plain-English explanation")

        st.markdown(st.session_state["ai_explanation"])

        st.info(
            "HealthPlain AI provides general information to help you "
            "understand healthcare documents. It does not provide a "
            "diagnosis or replace advice from a qualified healthcare professional."
        )

    st.divider()

    st.subheader("Medical Terminology Translator")

    st.write(
        "Discover what complicated medical words and phrases "
        "in your document mean."
    )

if "document_text" in st.session_state and st.button(
    "Translate medical terminology",
    use_container_width=True
):

        with st.spinner("HealthPlain AI is explaining medical terminology..."):

            try:
                terminology = translate_medical_terms(
                    st.session_state["document_text"]
                )

                st.session_state["medical_terminology"] = terminology

            except Exception as e:
                st.error(f"Something went wrong: {e}")

if "medical_terminology" in st.session_state:

    st.subheader("💬 Your medical terminology explained")

    with st.container(border=True):
        st.markdown(st.session_state["medical_terminology"])

    st.divider()

    st.subheader("Prepare for Your Doctor's Appointment")

    st.write(
        "Generate helpful questions based on your uploaded "
        "healthcare document to prepare for your next appointment."
    )

    if st.button("Generate questions for my doctor", use_container_width=True):

        with st.spinner("HealthPlain AI is preparing your questions..."):

            try:
                questions = generate_doctor_questions(
                    st.session_state["document_text"]
                )

                st.session_state["doctor_questions"] = questions

            except Exception as e:
                st.error(f"Something went wrong: {e}")
st.markdown('<div id="appointment-preparation"></div>', unsafe_allow_html=True)

if "doctor_questions" in st.session_state:

    st.subheader("📝 Your appointment preparation")

    with st.container(border=True):
        st.markdown("### Questions to consider asking")
        st.markdown(st.session_state["doctor_questions"])

        st.info(
            "These questions are suggestions to help you prepare "
            "for a conversation with your healthcare professional. "
            "They are not medical advice."
        )


# -----------------------------
# SAFETY NOTICE
# -----------------------------

st.divider()

st.caption(
    "Important: HealthPlain AI provides general explanations "
    "of healthcare information. It does not diagnose medical "
    "conditions, recommend treatments or replace professional "
    "medical advice."
)
st.divider()
st.markdown('<div id="ask-question"></div>', unsafe_allow_html=True)
st.subheader("💬 Ask HealthPlain AI")

st.write(
    "Have a question about your healthcare document? "
    "Ask below and HealthPlain AI will help explain it."
)

if "document_text" in st.session_state:

    user_question = st.text_area(
        "Type your question here:",
        placeholder="For example: What does follow-up appointment mean?",
        height=100
    )

    if st.button("Ask HealthPlain AI", use_container_width=True):

        if not user_question.strip():
            st.warning("Please enter a question first.")

        else:
            try:
                with st.spinner("HealthPlain AI is preparing your answer..."):

                    answer = answer_document_question(
                        st.session_state["document_text"],
                        user_question
                    )

                    st.session_state["document_answer"] = answer

                st.success("Your answer is ready!")

            except Exception as e:
                st.error(f"Something went wrong: {e}")

    if "document_answer" in st.session_state:

        st.subheader("Your answer")

        with st.container(border=True):
            st.markdown(st.session_state["document_answer"])

else:
    st.info("Please upload and read a healthcare document before asking a question.")
st.divider()

st.subheader("ℹ️ About HealthPlain AI")

st.write(
    """
    HealthPlain AI is a student-developed artificial
    intelligence prototype designed to make healthcare
    information easier for patients to understand.
    """
)

with st.expander("What can HealthPlain AI do?"):
    st.write(
        """
        - Explain healthcare documents in simpler language.
        - Translate unfamiliar medical terminology.
        - Prepare questions for healthcare appointments.
        - Answer questions using uploaded document information.
        """
    )

with st.expander("Important limitations and safety"):
    st.write(
        """
        - HealthPlain AI does not diagnose medical conditions.
        - It does not prescribe medication or recommend treatment changes.
        - AI-generated information may contain errors.
        - Always discuss medical concerns with a qualified healthcare professional.
        - In an emergency, contact emergency services.
        """
    )

with st.expander("Privacy and data protection"):
    st.write(
        """
        This is a student prototype, not a clinical service.

        Do not upload identifiable medical records or sensitive
        personal information during testing.

        Uploaded document text is sent to an external AI service
        to generate responses. Do not assume this prototype is
        suitable for processing real patient information.
        """
    )