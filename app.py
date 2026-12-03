
import streamlit as st
from pypdf import PdfReader
from io import BytesIO
from datetime import datetime, date, time, timedelta
import calendar
import uuid
from openai import OpenAI
from supabase import create_client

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
       if they need personal medical advice.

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
    page_icon="H",
    layout="wide",
    initial_sidebar_state="expanded"
)


# -----------------------------

# -----------------------------
# PREMIUM DESIGN FOUNDATION
# -----------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600&display=swap');
:root { --navy:#172D43; --navy2:#263F55; --ivory:#F3F5F4; --paper:#FFFFFF; --ink:#2D3B45; --muted:#77838A; --line:#E2E7E5; --gold:#B69A68; }
.stApp { background:var(--ivory); color:var(--ink); font-family:'DM Sans',sans-serif; }
.main .block-container { max-width:1280px; padding:2.4rem 3rem 4rem; }
section[data-testid="stSidebar"] { background:#EDF1F0; border-right:1px solid #DDE4E1; }
section[data-testid="stSidebar"] > div { padding:1.6rem 1.15rem; }
.brand { padding:10px 0 22px; }
.brand-name { color:var(--navy)!important; font-family:'Playfair Display',serif; font-size:31px; font-weight:600; letter-spacing:-.7px; }
.brand-name span { color:var(--gold); }
.brand-caption,.eyebrow { color:#9B8968!important; font-size:9px; letter-spacing:2px; font-weight:700; }
h1,h2,h3,h4 { color:var(--navy)!important; font-family:'Playfair Display',Georgia,serif!important; font-weight:500!important; letter-spacing:-.35px; }
h1 { font-size:2.55rem!important; } h2 {font-size:1.9rem!important;} h3 {font-size:1.4rem!important;} h4 {font-size:1.12rem!important;}
p,li,label,.stMarkdown { color:var(--ink); line-height:1.68; }
.stCaption, small { color:var(--muted)!important; }
hr { border-color:var(--line); }
.stButton > button,.stFormSubmitButton > button { background:var(--navy); border:1px solid var(--navy); color:#fff!important; border-radius:5px; padding:.58rem 1rem; font-weight:600; transition:all .18s ease; }
.stButton > button:hover,.stFormSubmitButton > button:hover { background:var(--navy2); border-color:var(--navy2); transform:translateY(-1px); }
.stDownloadButton > button { border-radius:5px; }
.stTextInput input,.stTextArea textarea,.stDateInput input,.stTimeInput input,.stSelectbox div[data-baseweb="select"] { background:var(--paper); border:1px solid #DED8CB; border-radius:5px; color:var(--ink); }
[data-testid="stVerticalBlockBorderWrapper"] { background:var(--paper); border:1px solid var(--line); border-radius:9px; box-shadow:0 4px 18px rgba(23,45,67,.025); }
[data-testid="stFileUploader"] { background:var(--paper); border:1px dashed #C9BEAA; border-radius:8px; }
[data-testid="stAlert"] { border-radius:6px; }
.stProgress > div > div { background:var(--gold); }
/* Single, consistent seven-item navigation system */
html { scroll-behavior:smooth; }
a.navigation-item,a.navigation-item:link,a.navigation-item:visited { display:flex!important; align-items:center; box-sizing:border-box; width:100%; color:#4B5960!important; background:transparent; text-decoration:none!important; font:500 13px/1.4 'DM Sans',sans-serif!important; letter-spacing:.1px; padding:11px 13px; margin:3px 0; border-left:2px solid transparent; border-radius:0 4px 4px 0; transition:background .18s,color .18s,border-color .18s; }
a.navigation-item:hover,a.navigation-item:focus { color:var(--navy)!important; background:#E2E9E6!important; border-left-color:var(--gold); }
.navigation-item.active { color:var(--navy)!important; background:#E2E9E6!important; border-left-color:var(--gold); font-weight:700!important; }
.navigation-group { margin:18px 0 12px; }
.assistant-feature { background:var(--navy); border-radius:9px; padding:30px; margin-top:12px; box-shadow:none; }
.assistant-feature .assistant-eyebrow { color:#D0BD98; font-size:9px; letter-spacing:2px; font-weight:700; margin-bottom:12px; }
.assistant-feature h2 { color:#FFFEFA!important; font-size:26px!important; }
.assistant-feature p { color:#E2E7E8; max-width:720px; }
.dashboard-intro { padding:10px 0 28px; }
.dashboard-intro .eyebrow { margin-bottom:12px; }
.dashboard-intro h1 { font-size:2.65rem!important; margin-bottom:8px; }
.dashboard-intro p { color:#717C7B; max-width:680px; font-size:15px; }
.dashboard-link { color:#8C744B!important; font-size:12px; font-weight:700; text-decoration:none!important; }
.status-pill { display:inline-block; padding:4px 9px; border-radius:20px; font-size:10px; letter-spacing:.4px; font-weight:700; background:#EEF1EF; color:#56636A; }
.status-upcoming { background:#EEF0E8; color:#56694F; } .status-due { background:#F3EEE3; color:#916F3C; } .status-overdue { background:#F4E8E4; color:#945D50; } .status-completed { background:#E8EFEB; color:#547260; } .status-cancelled { background:#EFF0EF; color:#7B7771; }
div[data-testid="stSegmentedControl"] button[aria-pressed="true"] { background:var(--navy)!important; color:var(--ivory)!important; border-color:var(--navy)!important; }
@media(max-width:900px){ .main .block-container{padding:1.4rem 1.1rem 3rem;} h1,.dashboard-intro h1{font-size:2rem!important;} }

/* Refined neutral palette: ivory is a subtle tint, not the dominant surface. */
.stApp { background:#F3F5F4; }
.main .block-container { max-width:1320px; padding-top:2.1rem; padding-bottom:5rem; }
section[data-testid="stSidebar"] { background:#EDF1F0; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#FFFFFF; border-color:#E2E7E5; box-shadow:0 5px 22px rgba(23,45,67,.035); }
.stTextInput input,.stTextArea textarea,.stDateInput input,.stTimeInput input,.stSelectbox div[data-baseweb="select"] { background:#FFFFFF; border-color:#DCE3E0; }
/* Anchor links stay on this single page; they never change the URL route or reload a page. */
html { scroll-behavior:smooth; scroll-padding-top:24px; }
[id] { scroll-margin-top:26px; }
a.navigation-item { cursor:pointer; }
body:has(#overview:target) a.navigation-item[href="#overview"],
body:has(#my-documents:target) a.navigation-item[href="#my-documents"],
body:has(#appointments-planner:target) a.navigation-item[href="#appointments-planner"],
body:has(#preventive-care:target) a.navigation-item[href="#preventive-care"],
body:has(#ai-assistant:target) a.navigation-item[href="#ai-assistant"],
body:has(#appointment-preparation:target) a.navigation-item[href="#appointment-preparation"],
body:has(#my-profile:target) a.navigation-item[href="#my-profile"] { color:var(--navy)!important; background:#E2E9E6!important; border-left-color:var(--gold)!important; font-weight:700!important; }
/* Give the major content areas clear editorial separation without forcing short content into empty space. */
.dashboard-intro { padding:18px 0 38px; }
#overview, #my-documents, #appointments-planner, #preventive-care, #ai-assistant, #appointment-preparation, #my-profile { display:block; scroll-margin-top:28px; }
#overview + h3, #my-documents + h3, #appointments-planner + h3, #preventive-care + h3 { margin-top:18px; }
/* Calendar: clean white day cells, quiet grid, champagne selected state, no navy blocks. */
.st-key-calendar_grid { background:#FFFFFF; border:1px solid #E1E7E4; border-radius:14px; padding:14px 12px 10px; }
.calendar-weekday { text-align:center; color:#89938F; font-size:10px; font-weight:700; letter-spacing:1px; padding:9px 0 12px; }
.calendar-empty { min-height:42px; }
.st-key-calendar_grid [data-testid="stButton"] { margin:2px 0 7px; }
.st-key-calendar_grid [data-testid="stButton"] button { min-height:43px; padding:5px 2px; border-radius:9px!important; background:#F7F9F8!important; border:1px solid #EDF0EE!important; color:#354651!important; box-shadow:none!important; font-weight:500!important; }
.st-key-calendar_grid [data-testid="stButton"] button:hover { background:#EEF2F0!important; border-color:#D6DFDA!important; color:#172D43!important; }
.st-key-calendar_grid [data-testid="stButton"] button[kind="primary"] { background:#E9DFC9!important; border:1px solid #D8C7A4!important; color:#26394A!important; font-weight:700!important; }
.st-key-calendar_grid [data-testid="stButton"] button:focus-visible { outline:2px solid #B69A68!important; outline-offset:2px!important; }
.st-key-calendar_grid [data-testid="stButton"] button p { color:inherit!important; font-size:13px!important; }
@media(max-width:900px) { .st-key-calendar_grid { padding:10px 6px 6px; } .st-key-calendar_grid [data-testid="stButton"] button { min-height:38px; font-size:12px!important; } }


/* HEALTHPLAIN — elevated editorial interface */
:root {
  --navy:#172B40; --navy2:#263F55; --paper:#FFFFFF;
  --canvas:#F7F8F7; --sidebar:#FBFCFB; --ink:#293943;
  --muted:#74818A; --line:#E6EAE8; --gold:#B49A70;
}
.stApp { background:var(--canvas)!important; }
.main .block-container { max-width:1380px; padding:2.2rem 3.2rem 5rem!important; }
section[data-testid="stSidebar"] { background:var(--sidebar)!important; border-right:1px solid #E8ECE9!important; }
section[data-testid="stSidebar"] > div { padding:1.8rem 1.25rem!important; }
.brand-name { font-size:34px!important; letter-spacing:-1.1px!important; }
.brand-caption,.eyebrow { color:#A18A64!important; }
h1,h2,h3,h4 { color:var(--navy)!important; }
h1 { font-size:2.75rem!important; line-height:1.12!important; }
h2 { font-size:2rem!important; }
h3 { font-size:1.48rem!important; }
p,li,label { color:var(--ink); }
.stCaption, small { color:var(--muted)!important; }
[data-testid="stVerticalBlockBorderWrapper"] {
  background:#FFFFFF!important; border:1px solid #E8ECE9!important;
  border-radius:13px!important; box-shadow:0 8px 28px rgba(23,43,64,.035)!important;
}
.stButton > button,.stFormSubmitButton > button {
  border-radius:8px!important; min-height:44px;
  background:#172B40!important; border:1px solid #172B40!important;
  color:#F8F6F0!important; font-weight:650!important;
  transition:background .18s ease,border-color .18s ease,transform .18s ease,box-shadow .18s ease;
  box-shadow:0 5px 14px rgba(23,43,64,.09)!important;
}
.stButton > button *, .stFormSubmitButton > button * { color:#F8F6F0!important; }
.stButton > button:hover,.stFormSubmitButton > button:hover {
  transform:translateY(-1px); background:#29445A!important; border-color:#29445A!important;
  box-shadow:0 8px 18px rgba(23,43,64,.14)!important;
}
.stButton > button:focus-visible,.stFormSubmitButton > button:focus-visible {
  outline:3px solid #C9B58E!important; outline-offset:2px!important;
}
.hp-prevention-hero {
  background:linear-gradient(115deg,#172B40 0%,#2B465B 100%);
  border-radius:16px; padding:27px 30px; color:#F8F6F0; margin:12px 0 20px;
  box-shadow:0 15px 34px rgba(23,43,64,.10);
}
.hp-prevention-hero .kicker { color:#D8C6A5; font-size:9px; letter-spacing:2px; font-weight:700; text-transform:uppercase; }
.hp-prevention-hero h2 { color:#FFFDF8!important; font-size:27px!important; margin:8px 0!important; }
.hp-prevention-hero p { color:#E4E9EA!important; max-width:760px; margin:0!important; line-height:1.7; }
.hp-prevention-card {
  background:#FFFFFF; border:1px solid #E6EBE8; border-radius:12px;
  padding:17px 18px; min-height:145px; box-shadow:0 7px 22px rgba(23,43,64,.025);
}
.hp-prevention-card .eyebrow { color:#A18A64; font-size:9px; font-weight:700; letter-spacing:1.3px; text-transform:uppercase; }
.hp-prevention-card h4 { color:#172B40; font-size:15px; margin:7px 0 5px; }
.hp-prevention-card p { color:#74818A; font-size:12px; line-height:1.6; margin:0; }
.hp-guidance-note {
  border-left:3px solid #B49A70; background:#F1F3F1; padding:13px 16px;
  color:#53636C; border-radius:0 8px 8px 0; font-size:12px; line-height:1.65;
}
.hp-checklist-bullet { color:#293943; font-size:13px; line-height:1.65; padding:3px 0; }
.hp-checklist-bullet strong { color:#172B40; }
.hp-next-step-panel { background:#F4F6F4; border:1px solid #E1E7E3; border-radius:14px; padding:18px 20px; margin:12px 0; }
.hp-next-step-panel h4 { color:#172B40; margin:0 0 6px; }
.hp-next-step-panel p { color:#687780; font-size:13px; line-height:1.65; }

.hp-source-link { color:#526C7D!important; font-size:11px; text-decoration:underline; text-underline-offset:3px; }
.stTextInput input,.stTextArea textarea,.stDateInput input,.stTimeInput input,
.stSelectbox div[data-baseweb="select"] {
  border-radius:7px!important; border-color:#DDE4E0!important; background:#FFFFFF!important;
}
.stProgress > div > div { background:#B49A70!important; }
hr { border-color:#E8ECE9!important; }
.navigation-group { margin:22px 0 14px!important; }
a.navigation-item,a.navigation-item:link,a.navigation-item:visited {
  padding:12px 14px!important; margin:4px 0!important; border-radius:7px!important;
  border-left:2px solid transparent!important; font-size:13px!important;
}
a.navigation-item:hover,a.navigation-item:focus,.navigation-item.active {
  background:#EEF2F0!important; border-left-color:var(--gold)!important; color:var(--navy)!important;
}
.dashboard-intro { padding:16px 0 20px!important; }
.dashboard-intro h1 { font-size:2.8rem!important; }
.dashboard-intro p { max-width:720px; color:#687780!important; font-size:15px!important; }
.hp-commandbar {
  display:flex; flex-wrap:wrap; gap:10px; align-items:center;
  margin:5px 0 27px; padding:13px 0 18px; border-bottom:1px solid #E7ECE9;
}
.hp-commandbar a {
  display:inline-block; text-decoration:none!important; color:#304657!important;
  background:#FFFFFF; border:1px solid #E5EAE7; border-radius:7px;
  padding:9px 14px; font-size:12px; font-weight:600; transition:all .18s ease;
}
.hp-commandbar a:hover { background:#EEF2F0; border-color:#D6DFDA; transform:translateY(-1px); }
.hp-stat {
  background:#FFFFFF; border:1px solid #E8ECE9; border-radius:12px;
  padding:17px 18px; min-height:104px; box-shadow:0 7px 24px rgba(23,43,64,.025);
}
.hp-stat-label { color:#849098; font-size:9px; letter-spacing:1.5px; font-weight:700; text-transform:uppercase; }
.hp-stat-value { color:#172B40; font-family:'Playfair Display',Georgia,serif; font-size:27px; margin-top:5px; }
.hp-stat-note { color:#879198; font-size:11px; margin-top:2px; }
.hp-section-kicker { color:#A18A64; font-size:9px; letter-spacing:1.8px; font-weight:700; text-transform:uppercase; margin-bottom:5px; }
.hp-section-intro { color:#74818A; font-size:13px; margin:0 0 16px; }
.assistant-feature {
  background:linear-gradient(115deg,#172B40 0%,#29445A 100%)!important;
  border-radius:14px!important; padding:34px!important;
  box-shadow:0 14px 36px rgba(23,43,64,.12)!important;
}
.assistant-feature h2 { font-size:29px!important; letter-spacing:-.5px!important; }
.assistant-feature p { color:#E3E9EC!important; }
.assistant-feature + div [data-testid="stButton"] button {
  background:#172B40!important; color:#F8F6F0!important; border:1px solid #172B40!important;
}
.assistant-feature + div [data-testid="stButton"] button * { color:#F8F6F0!important; }
.status-pill { padding:5px 10px!important; }
.st-key-calendar_grid {
  background:#FFFFFF!important; border:1px solid #E6EBE8!important;
  border-radius:13px!important; padding:15px 13px 10px!important;
}
.st-key-calendar_grid [data-testid="stButton"] button {
  min-height:58px!important; border-radius:9px!important; padding:6px 8px!important;
  background:#F4EFE4!important; border:1px solid #E9E1D2!important;
  color:#172B40!important; font-weight:650!important; box-shadow:none!important;
  align-items:flex-start!important; justify-content:flex-start!important;
}
.st-key-calendar_grid [data-testid="stButton"] button:hover {
  background:#EEF3F0!important; border-color:#D7E0DB!important;
}
.st-key-calendar_grid [data-testid="stButton"] button[kind="primary"] {
  background:#E9E1D2!important; border:1px solid #D5C5A6!important;
  color:#25394A!important; font-weight:700!important;
}
.st-key-calendar_grid [data-testid="stButton"] button p { color:#172B40!important; font-size:13px!important; line-height:1.15!important; white-space:pre-line!important; text-align:left!important; width:100%!important; margin:0!important; }
.calendar-weekday { color:#87938E!important; font-size:9px!important; letter-spacing:1.3px!important; }
@media(max-width:900px) {
 .main .block-container { padding:1.3rem 1rem 3rem!important; }
 h1,.dashboard-intro h1 { font-size:2.15rem!important; }
 .hp-stat { min-height:88px; padding:12px; }
}

</style>
""", unsafe_allow_html=True)


# -----------------------------
# SUPABASE AUTHENTICATION
# -----------------------------

if "supabase_client" not in st.session_state:
    # Keep the authenticated Supabase client inside this browser session.
    # Do not share an authenticated client globally between app users.
    st.session_state["supabase_client"] = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = st.session_state["supabase_client"]

# Durable, user-scoped records. Existing session data is retained as a fallback
# if the Supabase tables have not yet been provisioned in this prototype.
current_user_id = None
try:
    current_user_id = getattr(st.session_state.get("auth_user"), "id", None)
except Exception:
    current_user_id = None

def load_user_records(table_name, state_key):
    if state_key not in st.session_state:
        st.session_state[state_key] = []
    if not current_user_id:
        return st.session_state[state_key]
    try:
        result = supabase.table(table_name).select("*").eq("user_id", current_user_id).execute()
        rows = result.data or []
        st.session_state[state_key] = [row.get("record", row) for row in rows]
    except Exception:
        # Missing tables do not take down the core app; session fallback remains available.
        pass
    return st.session_state[state_key]

def save_user_records(table_name, state_key):
    if not current_user_id:
        return False
    try:
        # Replace only this account's records. The table policies also enforce ownership.
        supabase.table(table_name).delete().eq("user_id", current_user_id).execute()
        records = st.session_state.get(state_key, [])
        if records:
            supabase.table(table_name).insert([
                {"user_id": current_user_id, "record": record} for record in records
            ]).execute()
        return True
    except Exception:
        st.warning(f"Your changes are available in this session but could not be saved to your account. Check that the {table_name} table and its row-level security policies are configured in Supabase.")
        return False

if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = None

if not st.session_state["auth_user"]:
    st.markdown("""
    <div class="dashboard-intro">
        <div class="eyebrow">WELCOME TO HEALTHPLAIN</div>
        <h1>Your health information, in clearer language.</h1>
        <p>Sign in or create an account to access your personal HealthPlain space.</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])

    with login_tab:
        with st.form("healthplain_signin"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input(
                "Password", type="password", key="login_password"
            )
            login_submitted = st.form_submit_button(
                "Sign in", use_container_width=True
            )

        if login_submitted:
            if not login_email.strip() or not login_password:
                st.warning("Enter your email address and password.")
            else:
                try:
                    auth_response = supabase.auth.sign_in_with_password({
                        "email": login_email.strip(),
                        "password": login_password
                    })
                    if auth_response.user:
                        st.session_state["auth_user"] = auth_response.user
                        st.rerun()
                    else:
                        st.error("We couldn't sign you in. Please check your details.")
                except Exception:
                    st.error(
                        "We couldn't sign you in. Check your email and password, "
                        "then try again."
                    )

    with signup_tab:
        with st.form("healthplain_signup"):
            signup_name = st.text_input("Your name", key="signup_name")
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input(
                "Create a password (at least 8 characters)",
                type="password",
                key="signup_password"
            )
            signup_submitted = st.form_submit_button(
                "Create account", use_container_width=True
            )

        if signup_submitted:
            if not signup_name.strip() or not signup_email.strip() or not signup_password:
                st.warning("Please complete all three fields.")
            elif len(signup_password) < 8:
                st.warning("Please choose a password with at least 8 characters.")
            else:
                try:
                    signup_response = supabase.auth.sign_up({
                        "email": signup_email.strip(),
                        "password": signup_password,
                        "options": {
                            "data": {"full_name": signup_name.strip()}
                        }
                    })
                    if signup_response.session and signup_response.user:
                        st.session_state["auth_user"] = signup_response.user
                        st.success("Your account has been created.")
                        st.rerun()
                    else:
                        st.success(
                            "Your account request has been received. "
                            "Check your email for a confirmation link, then return "
                            "here to sign in."
                        )
                except Exception:
                    st.error(
                        "We couldn't create the account. The email may already be "
                        "registered, or the password may not meet the project's "
                        "password requirements."
                    )

    st.divider()
    st.caption(
        "HealthPlain AI is a student prototype. Do not upload identifiable "
        "medical records or use this prototype for urgent medical concerns."
    )
    st.stop()


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:

    st.markdown("""
    <div class="brand">
    <div class="brand-name">healthplain<span>.</span></div>
    <div class="brand-caption">YOUR PERSONAL HEALTH SPACE</div>
    </div>
""", unsafe_allow_html=True)
    st.caption("Your healthcare information assistant")

    current_user = st.session_state.get("auth_user")
    if current_user:
        user_metadata = getattr(current_user, "user_metadata", None) or {}
        display_name = user_metadata.get("full_name") or getattr(current_user, "email", "")
        st.caption(f"Signed in as {display_name}")
        if st.button("Sign out", use_container_width=True):
            try:
                supabase.auth.sign_out()
            except Exception:
                pass
            st.session_state["auth_user"] = None
            for key in (
                "document_text",
                "document_name",
                "help_option",
                "ai_explanation",
                "medical_terminology",
                "doctor_questions",
                "document_answer",
                "document_library",
                "active_library_document_id",
                "appointments",
                "checkup",
                "vaccines",
                "screening",
                "dental",
                "eye",
                "medication",
                "checkup_records",
                "editing_appointment_id",
                "confirm_cancel_appointment",
                "confirm_delete_appointment"
            ):
                st.session_state.pop(key, None)
            st.rerun()

    st.subheader("Choose your explanation level")

    explanation_level = st.segmented_control(
        "How would you like your healthcare information explained?",
        ["Simple", "Standard", "Detailed"],
        default="Simple",
        selection_mode="single",
        help="Choose the level of detail that feels comfortable for you."
    )


st.divider()


with st.sidebar:
    navigation_items = [
        ("overview", "Overview"), ("my-documents", "My Documents"),
        ("appointments-planner", "Appointments"), ("preventive-care", "Regular Check-ups"),
        ("ai-assistant", "AI Assistant"), ("appointment-preparation", "Appointment Preparation"),
        ("my-profile", "My Profile")
    ]
    nav_html = '<div class="navigation-group">'
    for slug, label in navigation_items:
        nav_html += f'<a class="navigation-item" href="#{slug}">{label}</a>'
    nav_html += '</div>'
    st.markdown(nav_html, unsafe_allow_html=True)

st.divider()


st.caption("Making healthcare information easier to understand.")

# -----------------------------

# -----------------------------
# HEALTHPLAIN PREMIUM DASHBOARD
# -----------------------------

# Load account-linked records where the matching Supabase tables are configured.
load_user_records("healthplain_appointments", "appointments")
load_user_records("healthplain_checkups", "checkup_records")

# Demo library: contents are held only in this active Streamlit session.
if "document_library" not in st.session_state:
    st.session_state["document_library"] = []

# Appointment records are temporary and remain in this active app session only.
if "appointments" not in st.session_state:
    st.session_state["appointments"] = []

current_user = st.session_state.get("auth_user")
user_metadata = getattr(current_user, "user_metadata", None) or {}
full_name = user_metadata.get("full_name") or ""
first_name = full_name.strip().split()[0] if full_name.strip() else "there"

st.markdown(f"""
<div class="dashboard-intro">
    <div class="eyebrow">YOUR PERSONAL HEALTH SPACE</div>
    <h1>Welcome back, {first_name}.</h1>
    <p>
        Your healthcare information, thoughtfully organised.
        Understand your documents and feel more prepared for appointments.
    </p>
</div>
""", unsafe_allow_html=True)

# Quick access: in-page anchors keep the experience in one continuous application.
st.markdown("""
<div class="hp-commandbar">
  <a href="#my-documents">＋ Add a document</a>
  <a href="#appointments-planner">＋ Plan an appointment</a>
  <a href="#preventive-care">Review check-ups</a>
  <a href="#ai-assistant">Explore HealthPlain AI</a>
</div>
""", unsafe_allow_html=True)

# A concise at-a-glance summary helps first-time users understand where to begin.
_today = date.today()
_appts_now = st.session_state.get("appointments", [])
_upcoming_now = [a for a in _appts_now if a.get("status", "upcoming") not in ("cancelled", "completed") and not a.get("completed") and a.get("date", "") >= _today.isoformat()]
_next_appt = sorted(_upcoming_now, key=lambda a: (a.get("date", ""), a.get("time", "")))
_checkups_now = st.session_state.get("checkup_records", [])
_due_now = 0
for _c in _checkups_now:
    try:
        if _c.get("next_due") and date.fromisoformat(_c["next_due"]) <= _today + timedelta(days=30):
            _due_now += 1
    except Exception:
        pass
_summary_cols = st.columns(3)
_summary_data = [
    ("UPCOMING APPOINTMENTS", str(len(_upcoming_now)), "Your next visits, all in one place"),
    ("CHECK-UPS TO REVIEW", str(_due_now), "Due or approaching in 30 days"),
    ("DOCUMENTS IN LIBRARY", str(len(st.session_state.get("document_library", []))), "Your current session library"),
]
for _col, (_label, _value, _note) in zip(_summary_cols, _summary_data):
    with _col:
        st.markdown(f"<div class='hp-stat'><div class='hp-stat-label'>{_label}</div><div class='hp-stat-value'>{_value}</div><div class='hp-stat-note'>{_note}</div></div>", unsafe_allow_html=True)
st.write("")

# Personal profile
st.markdown('<div id="my-profile"></div>', unsafe_allow_html=True)
with st.expander("My profile and preferences"):
    profile_col1, profile_col2 = st.columns(2)
    with profile_col1:
        st.markdown("**Account name**")
        st.write(full_name if full_name else "Name not provided")
    with profile_col2:
        st.markdown("**Email address**")
        st.write(getattr(current_user, "email", "Not available"))

        st.caption(
            "Your account details are managed securely by Supabase. "
            "Your explanation preference is saved to your account."
        )

        user_metadata = getattr(current_user, "user_metadata", None) or {}
        saved_preference = user_metadata.get(
            "preferred_explanation_level", "Simple"
        )

        if "preferred_explanation_level" not in st.session_state:
            st.session_state["preferred_explanation_level"] = saved_preference

        if "saved_preference" not in st.session_state:
            st.session_state["saved_preference"] = saved_preference

        preference = st.selectbox(
            "Preferred explanation level",
            ["Simple", "Standard", "Detailed"],
            index=["Simple", "Standard", "Detailed"].index(
                st.session_state["preferred_explanation_level"]
            ),
            key="profile_explanation_preference"
        )

        st.session_state["preferred_explanation_level"] = preference

        if preference != st.session_state["saved_preference"]:
            try:
                supabase.auth.update_user({
                    "data": {
                        "preferred_explanation_level": preference
                    }
                })
                st.session_state["saved_preference"] = preference
                st.success("Your preference has been saved to your account.")
            except Exception:
                st.error("Your preference could not be saved. Please try again.")

# My Documents library
st.markdown('<div id="my-documents"></div>', unsafe_allow_html=True)
st.markdown("### My Documents")
st.caption("Documents you've added during this session.")

with st.container(border=True):
    st.markdown("**Add a document to your library**")
    library_upload = st.file_uploader(
        "Upload a healthcare PDF",
        type=["pdf"],
        key="library_pdf_upload",
        help="Use fictional or anonymised documents only."
    )
    if st.button("Add to My Documents", key="add_library_document", use_container_width=True):
        if library_upload is None:
            st.warning("Please choose a PDF first.")
        else:
            try:
                library_reader = PdfReader(BytesIO(library_upload.getvalue()))
                library_text = "\n".join(
                    page.extract_text() or "" for page in library_reader.pages
                ).strip()
                if not library_text:
                    st.warning("No readable text was found in this PDF.")
                else:
                    items_now = st.session_state["document_library"]
                    existing = next(
                        (item for item in items_now if item["name"] == library_upload.name),
                        None
                    )
                    added_at = datetime.now().strftime("%d %b %Y, %H:%M")
                    if existing:
                        existing["text"] = library_text
                        existing["added_at"] = added_at
                        doc_id = existing["id"]
                    else:
                        doc_id = f"doc_{len(items_now) + 1}_{int(datetime.now().timestamp())}"
                        items_now.append({
                            "id": doc_id,
                            "name": library_upload.name,
                            "text": library_text,
                            "added_at": added_at
                        })
                    st.session_state["document_text"] = library_text
                    st.session_state["document_name"] = library_upload.name
                    st.session_state["active_library_document_id"] = doc_id
                    st.success("Your PDF has been added to My Documents.")
                    st.rerun()
            except Exception as error:
                st.error(f"We couldn't read this PDF: {error}")

library_items = st.session_state["document_library"]
if library_items:
    st.caption(f"{len(library_items)} document(s) in your current session")
    for item in library_items:
        with st.container(border=True):
            doc_col, action_col1, action_col2 = st.columns([5, 1.5, 1.2])
            with doc_col:
                st.markdown(f"**{item['name']}**")
                st.caption(f"Added {item['added_at']} · PDF")
            with action_col1:
                if st.button("Open", key=f"open_library_{item['id']}", use_container_width=True):
                    if item["text"] != st.session_state.get("document_text"):
                        for state_key in ("ai_explanation", "medical_terminology", "doctor_questions", "document_answer"):
                            st.session_state.pop(state_key, None)
                    st.session_state["document_text"] = item["text"]
                    st.session_state["document_name"] = item["name"]
                    st.session_state["help_option"] = "Plain-language explanation"
                    st.session_state["active_library_document_id"] = item["id"]
                    st.rerun()
            with action_col2:
                if st.button("Remove", key=f"remove_library_{item['id']}", use_container_width=True):
                    st.session_state["document_library"] = [
                        existing for existing in library_items if existing["id"] != item["id"]
                    ]
                    if st.session_state.get("active_library_document_id") == item["id"]:
                        for state_key in (
                            "document_text", "document_name", "help_option",
                            "ai_explanation", "medical_terminology",
                            "doctor_questions", "document_answer",
                            "active_library_document_id"
                        ):
                            st.session_state.pop(state_key, None)
                    st.rerun()
else:
    with st.container(border=True):
        st.markdown("**Your document library is empty**")
        st.caption("Upload a PDF below and read it to add it to your library.")

st.caption(
    "Prototype note: this library is temporary. Its contents are held in the "
    "current app session and are not saved permanently to your account or cloud storage."
)

# Overview heading
st.markdown('<div id="overview"></div>', unsafe_allow_html=True)
st.markdown("### Your personal overview")
st.caption("Your healthcare information, thoughtfully organised.")

# Overview cards
col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("**MY DOCUMENTS**")
        st.markdown(f"### {len(st.session_state['document_library'])} documents")
        st.caption("In your current session.")
        st.markdown(
    '<a class="dashboard-link" href="#upload-document">Explore documents →</a>',
    unsafe_allow_html=True
)

with col2:
    st.markdown('<div id="appointments"></div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("**MY APPOINTMENTS**")
        st.markdown(f"### {len(st.session_state['appointments'])} appointments")
        st.caption("Your personal healthcare schedule.")
        st.markdown(
            '<a class="dashboard-link" href="#appointments-planner">Manage appointments →</a>',
            unsafe_allow_html=True
        )

with col3:
    with st.container(border=True):

        st.markdown("**REGULAR CHECK-UPS**")
        checkup_total = len(st.session_state.get("checkup_records", []))
        st.markdown(f"### {checkup_total} check-ups tracked")
        st.caption("A clearer view of your routine health reminders.")
        st.markdown('<a class="dashboard-link" href="#preventive-care">View check-up schedule →</a>', unsafe_allow_html=True)


# My Appointments planner
st.markdown('<div id="appointments-planner"></div>', unsafe_allow_html=True)
st.markdown("### My Appointments")
st.caption("One calm, organised place for your upcoming and previous healthcare visits.")

if "appointments" not in st.session_state:
    st.session_state["appointments"] = []

# Appointment form supports create and update without duplicating the workflow.
editing_id = st.session_state.get("editing_appointment_id")
editing_record = next((a for a in st.session_state["appointments"] if a.get("id") == editing_id), {})
with st.container(border=True):
    st.markdown("**Edit appointment**" if editing_id else "**Add an appointment**")
    with st.form("healthplain_appointment_form", clear_on_submit=False):
        title_value = st.text_input("Appointment title or type", value=editing_record.get("title", ""), placeholder="e.g. GP review")
        col_date, col_time = st.columns(2)
        with col_date:
            try: default_date = date.fromisoformat(editing_record.get("date", date.today().isoformat()))
            except Exception: default_date = date.today()
            appt_date = st.date_input("Date", value=default_date)
        with col_time:
            try: default_time = datetime.strptime(editing_record.get("time", "09:00"), "%H:%M").time()
            except Exception: default_time = time(9,0)
            appt_time = st.time_input("Time", value=default_time)
        col_provider, col_location = st.columns(2)
        with col_provider:
            provider = st.text_input("Healthcare professional or provider", value=editing_record.get("provider", ""), placeholder="e.g. Dr Patel")
        with col_location:
            location = st.text_input("Location", value=editing_record.get("location", ""), placeholder="Clinic, hospital or online")
        reason = st.text_input("Reason or appointment type", value=editing_record.get("reason", ""))
        notes = st.text_area("Notes", value=editing_record.get("notes", ""), placeholder="Details you would like to remember", height=90)
        form_col1, form_col2 = st.columns([3,1])
        with form_col1:
            save_appt = st.form_submit_button("Save changes" if editing_id else "Add appointment", use_container_width=True)
        with form_col2:
            cancel_edit = st.form_submit_button("Discard", use_container_width=True) if editing_id else False
        if save_appt:
            if not title_value.strip():
                st.warning("Please enter an appointment title.")
            else:
                saved = {
                    "id": editing_id or str(uuid.uuid4()), "title": title_value.strip(),
                    "date": appt_date.isoformat(), "time": appt_time.strftime("%H:%M"),
                    "provider": provider.strip(), "location": location.strip(),
                    "reason": reason.strip(), "notes": notes.strip(),
                    "status": editing_record.get("status", "upcoming"),
                    "completed": editing_record.get("completed", False),
                    "created_at": editing_record.get("created_at", datetime.now().isoformat())
                }
                records = st.session_state["appointments"]
                if editing_id:
                    st.session_state["appointments"] = [saved if a.get("id") == editing_id else a for a in records]
                    st.session_state.pop("editing_appointment_id", None)
                else:
                    records.append(saved)
                save_user_records("healthplain_appointments", "appointments")
                st.success("Appointment saved.")
                st.rerun()
        if cancel_edit:
            st.session_state.pop("editing_appointment_id", None)
            st.rerun()

appointments = st.session_state.get("appointments", [])
view_mode = st.segmented_control("Appointment view", ["Calendar", "List"], default="Calendar", key="appointment_view_mode")
now_dt = datetime.now()
for a in appointments:
    if a.get("status") not in ("cancelled", "completed") and not a.get("completed"):
        try:
            if datetime.combine(date.fromisoformat(a["date"]), datetime.strptime(a["time"], "%H:%M").time()) < now_dt:
                a["status"] = "overdue"
            else:
                a["status"] = "upcoming"
        except Exception:
            a["status"] = "upcoming"

if view_mode == "Calendar":
    if "calendar_month" not in st.session_state:
        st.session_state["calendar_month"] = date.today().replace(day=1)
    month_start = st.session_state["calendar_month"]
    prev_col, month_col, next_col = st.columns([1,4,1])
    with prev_col:
        if st.button("‹ Previous", key="cal_prev"):
            y, m = (month_start.year-1,12) if month_start.month == 1 else (month_start.year,month_start.month-1)
            st.session_state["calendar_month"] = date(y,m,1); st.rerun()
    with month_col:
        st.markdown(f"<h3 style='text-align:center;margin:0'>{month_start.strftime('%B %Y')}</h3>", unsafe_allow_html=True)
    with next_col:
        if st.button("Next ›", key="cal_next"):
            y, m = (month_start.year+1,1) if month_start.month == 12 else (month_start.year,month_start.month+1)
            st.session_state["calendar_month"] = date(y,m,1); st.rerun()
    selected_day = st.session_state.get("selected_calendar_day", date.today())
    if (selected_day.year, selected_day.month) != (month_start.year, month_start.month):
        selected_day = month_start
        st.session_state["selected_calendar_day"] = selected_day
    st.caption("Choose any date to see the visits planned for that day. A small dot indicates a scheduled appointment.")
    month_cal = calendar.Calendar(firstweekday=0)
    with st.container(key="calendar_grid"):
        weekdays = st.columns(7, gap="small")
        for col, name in zip(weekdays, ["MON","TUE","WED","THU","FRI","SAT","SUN"]):
            col.markdown(f"<div class='calendar-weekday'>{name}</div>", unsafe_allow_html=True)
        for week in month_cal.monthdayscalendar(month_start.year, month_start.month):
            cols = st.columns(7, gap="small")
            for col, day_num in zip(cols, week):
                with col:
                    if day_num:
                        cell_date = date(month_start.year, month_start.month, day_num)
                        has_event = any(
                            a.get("date") == cell_date.isoformat()
                            and a.get("status") not in ("cancelled", "completed")
                            and not a.get("completed")
                            for a in appointments
                        )
                        # Put the date on the first line and a small event marker beneath it.
                        label = f"{day_num}  \n●" if has_event else str(day_num)
                        is_selected = cell_date == selected_day
                        if st.button(label, key=f"calendar_{month_start}_{day_num}", use_container_width=True, type="primary" if is_selected else "secondary"):
                            st.session_state["selected_calendar_day"] = cell_date
                            st.rerun()
                    else:
                        st.markdown("<div class='calendar-empty'>&nbsp;</div>", unsafe_allow_html=True)
    st.markdown(f"#### {selected_day.strftime('%A, %d %B %Y')}")
    day_records = [a for a in appointments if a.get("date") == selected_day.isoformat() and a.get("status") != "cancelled"]
    if day_records:
        for record in sorted(day_records, key=lambda x:x.get("time","")):
            with st.container(border=True):
                _kind = record.get("appointment_kind", "")
                _kind_label = "BOOKING REMINDER" if _kind == "booking_reminder" else ("PREVENTIVE CHECK-UP" if _kind == "health_checkup" else "APPOINTMENT")
                st.caption(_kind_label)
                st.markdown(f"**{record.get('time','')} · {record.get('title','Appointment')}**")
                st.caption(" · ".join(x for x in [record.get("provider", ""),record.get("location", "")] if x))
                if record.get("notes"):
                    st.caption(record.get("notes"))
    else:
        st.caption("A clear day. Nothing is scheduled here yet.")

if appointments:
    if view_mode == "List":
        filter_col1, filter_col2 = st.columns([2, 1])
        with filter_col1:
            appointment_search = st.text_input("Search appointments", placeholder="Search by title, provider or location", key="appointment_search")
        with filter_col2:
            appointment_filter = st.selectbox("Show", ["All appointments", "Upcoming", "Completed", "Cancelled"], key="appointment_filter")
    else:
        appointment_search = ""
        appointment_filter = "All appointments"
    upcoming = sorted([a for a in appointments if a.get("status") in ("upcoming","overdue")], key=lambda x:(x.get("date",""),x.get("time","")))
    completed = [a for a in appointments if a.get("status") == "completed" or a.get("completed")]
    cancelled = [a for a in appointments if a.get("status") == "cancelled"]
    with st.expander(f"Appointment list · {len(upcoming)} upcoming · {len(completed)} completed · {len(cancelled)} cancelled", expanded=(view_mode == "List")):
        _visible_appointments = sorted(appointments, key=lambda x:(x.get("date",""),x.get("time","")))
        if appointment_filter != "All appointments":
            _wanted_status = {"Upcoming": ("upcoming", "overdue"), "Completed": ("completed",), "Cancelled": ("cancelled",)}[appointment_filter]
            _visible_appointments = [r for r in _visible_appointments if (("completed" if r.get("completed") else r.get("status", "upcoming")) in _wanted_status)]
        if appointment_search.strip():
            _term = appointment_search.strip().casefold()
            _visible_appointments = [r for r in _visible_appointments if _term in " ".join(str(r.get(k, "")) for k in ("title", "provider", "location", "reason")).casefold()]
        if not _visible_appointments:
            st.info("No appointments match those filters.")
        for record in _visible_appointments:
            status = record.get("status", "upcoming")
            if record.get("completed"): status = "completed"
            status_label = {"upcoming":"Upcoming","overdue":"Date passed","completed":"Completed","cancelled":"Cancelled"}.get(status,"Upcoming")
            with st.container(border=True):
                info, actions = st.columns([4,2])
                with info:
                    display = date.fromisoformat(record["date"]).strftime("%a, %d %b %Y") if record.get("date") else "Date not set"
                    st.markdown(f"**{record.get('title','Appointment')}**  ·  <span class='status-pill status-{status}'>{status_label}</span>", unsafe_allow_html=True)
                    st.caption(f"{display} · {record.get('time','')}")
                    details = [record.get(k,"") for k in ["provider","location"] if record.get(k)]
                    if details: st.write(" · ".join(details))
                    if record.get("reason"): st.caption(f"Reason: {record['reason']}")
                    if record.get("notes"): st.caption(f"Notes: {record['notes']}")
                with actions:
                    if status != "cancelled":
                        if st.button("Edit", key=f"edit_{record['id']}", use_container_width=True):
                            st.session_state["editing_appointment_id"] = record["id"]; st.rerun()
                        if status not in ("completed",):
                            if st.button("Mark completed", key=f"done_{record['id']}", use_container_width=True):
                                record["status"] = "completed"; record["completed"] = True
                                save_user_records("healthplain_appointments", "appointments"); st.rerun()
                        if st.button("Cancel appointment", key=f"cancel_{record['id']}", use_container_width=True):
                            st.session_state["confirm_cancel_appointment"] = record["id"]; st.rerun()
                    if st.session_state.get("confirm_cancel_appointment") == record["id"]:
                        st.warning("Cancel this appointment? This will keep it in your history as cancelled.")
                        yes_col,no_col = st.columns(2)
                        with yes_col:
                            if st.button("Confirm cancellation", key=f"confirm_cancel_{record['id']}"):
                                record["status"]="cancelled"; save_user_records("healthplain_appointments", "appointments")
                                st.session_state.pop("confirm_cancel_appointment",None); st.rerun()
                        with no_col:
                            if st.button("Keep appointment", key=f"keep_{record['id']}"):
                                st.session_state.pop("confirm_cancel_appointment",None); st.rerun()
                    if st.button("Delete", key=f"delete_{record['id']}", use_container_width=True):
                        st.session_state["confirm_delete_appointment"] = record["id"]; st.rerun()
                    if st.session_state.get("confirm_delete_appointment") == record["id"]:
                        st.warning("Permanently delete this appointment?")
                        yes_col,no_col = st.columns(2)
                        with yes_col:
                            if st.button("Confirm delete", key=f"confirm_delete_{record['id']}"):
                                st.session_state["appointments"] = [a for a in appointments if a["id"] != record["id"]]
                                save_user_records("healthplain_appointments", "appointments")
                                st.session_state.pop("confirm_delete_appointment",None); st.rerun()
                        with no_col:
                            if st.button("Keep record", key=f"keep_delete_{record['id']}"):
                                st.session_state.pop("confirm_delete_appointment",None); st.rerun()
else:
    with st.container(border=True):
        st.markdown("**Your calendar is ready**")
        st.caption("Add an appointment above to see it appear in your calendar and upcoming list.")
st.caption("Appointment changes are saved to your account when the healthplain_appointments Supabase table is configured; otherwise they remain available for this session.")

# Regular Check-ups — annual prevention review and personal tracker
st.markdown('<div id="preventive-care"></div>', unsafe_allow_html=True)
st.markdown('<div class="hp-section-kicker">PREVENTIVE HEALTH · YOUR PERSONAL ROUTINE</div>', unsafe_allow_html=True)
st.markdown("### Regular Check-ups")
st.markdown(
    '<p class="hp-section-intro">A considered annual reset to help you stay on top of the routine care, invitations and reviews that may apply to you.</p>',
    unsafe_allow_html=True
)
st.markdown("""
<div class="hp-prevention-hero">
  <div class="kicker">A little attention, a lot of reassurance</div>
  <h2>Your yearly health review</h2>
  <p>Once a year, take a few minutes to review what is up to date, what is coming due and what you would like to ask your healthcare team. This is a planning checklist — not a rule that every test should happen annually. The right checks and intervals depend on your age, health, history and national guidance.</p>
</div>
""", unsafe_allow_html=True)

# Guidance is intentionally framed as a yearly review of due dates, not a universal annual testing schedule.
PREVENTION_GUIDE = [
    {
        "category": "Everyday foundations",
        "items": [
            ("Dental check-up", "Keep the next visit recommended by your dentist. Check-up intervals can range from 3 months to 2 years depending on oral health and risk.", "Dentist-set interval", "Dental care"),
            ("Eye test", "Review when your next sight test is due. In the UK, routine sight tests are generally recommended every 2 years, or sooner if your optometrist advises.", "Usually every 2 years", "Eye care"),
            ("Vaccination review", "Check whether seasonal or age-, work-, travel- or health-related vaccinations are due. Ask your GP or pharmacist if unsure.", "Based on eligibility", "Vaccinations"),
        ],
    },
    {
        "category": "Health reviews",
        "items": [
            ("Blood pressure and heart health", "Ask whether a blood pressure check or cardiovascular risk review is appropriate. The NHS Health Check is offered to eligible adults aged 40–74 every 5 years, not every year.", "Eligibility / clinician advice", "Heart health"),
            ("Medication review", "If you take regular medicines, check whether you have a planned review and whether your medicines list is up to date.", "As arranged with your care team", "Medication"),
            ("Long-term condition review", "If you have an ongoing condition, check your next review date and any monitoring your care team has arranged.", "Your care-plan schedule", "Long-term care"),
        ],
    },
    {
        "category": "Screening and personal wellbeing",
        "items": [
            ("Screening invitations", "Check letters, texts or NHS App messages for screening you are eligible for. Programmes have different age ranges and intervals.", "When invited / eligible", "Screening"),
            ("Mental wellbeing and lifestyle", "Make space to discuss sleep, mood, stress, activity, alcohol or smoking if any of these would be helpful to talk through.", "Whenever useful", "Wellbeing"),
        ],
    },
]

# Summary counters are based on the user's own saved tracker entries.
checkups = st.session_state.setdefault("checkup_records", [])
_today = date.today()
_due_count = 0
_overdue_count = 0
for _record in checkups:
    try:
        _d = date.fromisoformat(_record.get("next_due", ""))
        if not _record.get("completed") and _d <= _today:
            _due_count += 1
            if _d < _today:
                _overdue_count += 1
    except Exception:
        pass

sum1, sum2, sum3 = st.columns(3)
with sum1:
    st.markdown(f'<div class="hp-stat"><div class="hp-stat-label">IN YOUR PERSONAL TRACKER</div><div class="hp-stat-value">{len(checkups)}</div><div class="hp-stat-note">Items you have chosen to monitor</div></div>', unsafe_allow_html=True)
with sum2:
    st.markdown(f'<div class="hp-stat"><div class="hp-stat-label">DUE / NEEDS REVIEW</div><div class="hp-stat-value">{_due_count}</div><div class="hp-stat-note">Based on dates you entered</div></div>', unsafe_allow_html=True)
with sum3:
    st.markdown(f'<div class="hp-stat"><div class="hp-stat-label">OVERDUE</div><div class="hp-stat-value">{_overdue_count}</div><div class="hp-stat-note">Personal reminders only</div></div>', unsafe_allow_html=True)

st.markdown("#### Your annual review checklist")
st.caption("Use these prompts to check what is relevant to you. Add only the items you want to track.")
for group_index, group in enumerate(PREVENTION_GUIDE):
    st.markdown(f"**{group['category']}**")
    cards = st.columns(2)
    for item_index, (name, description, interval, category) in enumerate(group["items"]):
        with cards[item_index % 2]:
            st.markdown(
                f'<div class="hp-prevention-card"><div class="eyebrow">{category}</div><h4>{name}</h4><p>{description}</p><p style="margin-top:9px!important;color:#526C7D;font-weight:650;">{interval}</p></div>',
                unsafe_allow_html=True
            )
            _already = any(x.get("name") == name for x in checkups)
            if _already:
                st.button("Added to my tracker", key=f"guide_added_{group_index}_{item_index}", disabled=True, use_container_width=True)
            else:
                if st.button("＋ Add to my tracker", key=f"guide_add_{group_index}_{item_index}", use_container_width=True):
                    st.session_state["pending_checkup_template"] = {
                        "name": name, "category": category, "frequency": interval
                    }
                    st.session_state["checkup_action_mode"] = "I already have a visit booked"
                    st.rerun()

# Guided workflow: open the next-step questions in a focused pop-up dialog.
pending_checkup = st.session_state.get("pending_checkup_template")
if pending_checkup:
    @st.dialog("Add to your personal tracker", width="large")
    def _checkup_tracker_dialog():
        _pending = st.session_state.get("pending_checkup_template")
        if not _pending:
            return
        st.markdown(
            f"**{_pending['name']}**  ·  {_pending['category']}\n\n"
            "Would you like to record an appointment you already have, or set a reminder to arrange one?"
        )
        mode = st.radio(
            "What would you like to do?",
            ["I already have a visit booked", "I need a reminder to arrange this visit"],
            key="checkup_action_mode",
            help="Your choice will be added to your personal tracker and appointment calendar."
        )
        with st.form("checkup_next_step_form", clear_on_submit=False):
            if mode == "I already have a visit booked":
                st.caption("Enter the details of your confirmed visit.")
                visit_date = st.date_input("Appointment date", value=date.today() + timedelta(days=14), key="checkup_visit_date")
                visit_time = st.time_input("Appointment time", value=time(9, 0), key="checkup_visit_time")
                visit_provider = st.text_input("Healthcare professional or provider", placeholder="e.g. GP practice, dentist, optometrist", key="checkup_visit_provider")
                visit_location = st.text_input("Location", placeholder="Clinic, practice or online", key="checkup_visit_location")
                visit_notes = st.text_area("Notes (optional)", placeholder="Anything you would like to remember", key="checkup_visit_notes")
            else:
                st.caption("This creates a dated reminder in your calendar. It does not send a push notification or book the visit for you.")
                booking_reminder_date = st.date_input("When should we remind you to arrange this?", value=date.today() + timedelta(days=7), min_value=date.today(), key="checkup_booking_reminder_date")
                booking_reminder_time = st.time_input("Reminder time", value=time(9, 0), key="checkup_booking_reminder_time")
                booking_notes = st.text_area("A note to yourself (optional)", placeholder="e.g. Call the practice and ask about availability", key="checkup_booking_notes")
            confirm_add = st.form_submit_button("Save to my tracker and calendar", use_container_width=True)
        cancel_add = st.button("Cancel", key="cancel_pending_checkup", use_container_width=True)
        if cancel_add:
            st.session_state.pop("pending_checkup_template", None)
            st.rerun()
        if confirm_add:
            _template = _pending
            _new_checkup = {
                "id": str(uuid.uuid4()),
                "category": _template["category"],
                "name": _template["name"],
                "frequency": _template["frequency"],
                "last_completed": "",
                "next_due": (visit_date.isoformat() if mode == "I already have a visit booked" else booking_reminder_date.isoformat()),
                "completed": False,
                "source": "HealthPlain prevention checklist",
                "booking_status": "booked" if mode == "I already have a visit booked" else "needs_booking",
            }
            st.session_state.setdefault("checkup_records", []).append(_new_checkup)
            save_user_records("healthplain_checkups", "checkup_records")
            if mode == "I already have a visit booked":
                _new_appointment = {
                    "id": str(uuid.uuid4()),
                    "title": _template["name"],
                    "date": visit_date.isoformat(),
                    "time": visit_time.strftime("%H:%M"),
                    "provider": visit_provider.strip(),
                    "location": visit_location.strip(),
                    "reason": "Preventive check-up",
                    "notes": visit_notes.strip(),
                    "status": "upcoming",
                    "completed": False,
                    "appointment_kind": "health_checkup",
                    "created_at": datetime.now().isoformat(),
                }
                st.session_state.setdefault("appointments", []).append(_new_appointment)
                save_user_records("healthplain_appointments", "appointments")
                st.success("Your check-up is saved and the appointment is on your calendar.")
            else:
                _reminder = {
                    "id": str(uuid.uuid4()),
                    "title": f"Reminder: arrange {_template['name']}",
                    "date": booking_reminder_date.isoformat(),
                    "time": booking_reminder_time.strftime("%H:%M"),
                    "provider": "",
                    "location": "",
                    "reason": "Booking reminder",
                    "notes": booking_notes.strip() or "Arrange this preventive check-up.",
                    "status": "upcoming",
                    "completed": False,
                    "appointment_kind": "booking_reminder",
                    "created_at": datetime.now().isoformat(),
                }
                st.session_state.setdefault("appointments", []).append(_reminder)
                save_user_records("healthplain_appointments", "appointments")
                st.success("Your check-up is saved and a booking reminder has been added to your calendar.")
            st.session_state.pop("pending_checkup_template", None)
            st.rerun()

    _checkup_tracker_dialog()

st.markdown("""
<div class="hp-guidance-note">
  <strong>Important:</strong> There is no single set of annual check-ups that is right for everyone. For example, NHS Health Checks are offered to eligible adults aged 40–74 every five years; dental intervals are set by your dentist; and routine eye tests are generally every two years. Screening depends on eligibility and invitation. Use your GP, dentist, optometrist or pharmacist to confirm what applies to you.
</div>
""", unsafe_allow_html=True)
st.markdown(
    '<p><a class="hp-source-link" href="https://www.nhs.uk/tests-and-treatments/nhs-health-check/" target="_blank">NHS Health Check guidance</a> &nbsp;·&nbsp; '
    '<a class="hp-source-link" href="https://www.nhs.uk/Live-well/healthy-teeth-and-gums/dental-check-ups/" target="_blank">Dental check-up intervals</a> &nbsp;·&nbsp; '
    '<a class="hp-source-link" href="https://www.nhs.uk/nhs-services/opticians/how-often-can-i-have-a-free-nhs-eye-test/" target="_blank">NHS eye test guidance</a> &nbsp;·&nbsp; '
    '<a class="hp-source-link" href="https://www.nhs.uk/tests-and-treatments/nhs-screening/" target="_blank">NHS screening programmes</a></p>',
    unsafe_allow_html=True
)

st.divider()
st.markdown("#### Your personal check-up tracker")
st.caption("Record your own appointments and due dates. HealthPlain does not assign clinical intervals or decide which tests you need.")
with st.container(border=True):
    st.markdown("**Add a personal check-up or reminder**")
    with st.form("checkup_form", clear_on_submit=True):
        cat = st.selectbox("Category", ["Routine health", "Dental care", "Eye care", "Vaccinations", "Screening", "Medication", "Long-term care", "Wellbeing", "Other"])
        name = st.text_input("Check-up or reminder", placeholder="e.g. Follow-up recommended by my GP")
        frequency = st.text_input("How often? (as advised)", placeholder="e.g. Every 12 months, if advised")
        last_done = st.date_input("Last completed", value=None, key="checkup_last_done")
        due_date = st.date_input("Next due date (optional)", value=None, key="checkup_next_due")
        submit_checkup = st.form_submit_button("Save to my tracker", use_container_width=True)
        if submit_checkup:
            if not name.strip():
                st.warning("Please enter a check-up name.")
            else:
                checkups.append({
                    "id": str(uuid.uuid4()), "category": cat, "name": name.strip(),
                    "frequency": frequency.strip(),
                    "last_completed": last_done.isoformat() if last_done else "",
                    "next_due": due_date.isoformat() if due_date else "",
                    "completed": False
                })
                st.session_state["checkup_records"] = checkups
                save_user_records("healthplain_checkups", "checkup_records")
                if due_date:
                    _tracker_calendar_item = {
                        "id": str(uuid.uuid4()),
                        "title": name.strip(),
                        "date": due_date.isoformat(),
                        "time": "09:00",
                        "provider": "",
                        "location": "",
                        "reason": "Personal tracker due date",
                        "notes": "Added from your personal check-up tracker.",
                        "status": "upcoming",
                        "completed": False,
                        "appointment_kind": "tracker_due",
                        "source_checkup_id": st.session_state["checkup_records"][-1]["id"],
                        "created_at": datetime.now().isoformat(),
                    }
                    st.session_state.setdefault("appointments", []).append(_tracker_calendar_item)
                    save_user_records("healthplain_appointments", "appointments")
                    st.success("Your tracker item is saved, and its due date is marked on your calendar.")
                else:
                    st.success("Your personal reminder has been saved.")
                st.rerun()

if checkups:
    _grouped = {}
    for _item in checkups:
        _grouped.setdefault(_item.get("category", "Other"), []).append(_item)
    for _category, _items in _grouped.items():
        st.markdown(f"**{_category}**")
        for _item in _items:
            try:
                _due = date.fromisoformat(_item.get("next_due", ""))
            except Exception:
                _due = None
            if _item.get("completed"):
                _status, _status_class = "Completed", "completed"
            elif _due and _due < _today:
                _status, _status_class = "Overdue", "overdue"
            elif _due and (_due - _today).days <= 30:
                _status, _status_class = "Due soon", "due"
            elif _due:
                _status, _status_class = "Upcoming", "upcoming"
            else:
                _status, _status_class = "Date not set", "upcoming"
            with st.container(border=True):
                _info, _actions = st.columns([4, 1.6])
                with _info:
                    st.markdown(f"**{_item.get('name', 'Check-up')}**")
                    st.caption(f"Frequency: {_item.get('frequency') or 'Not specified'}")
                    st.caption(f"Last completed: {_item.get('last_completed') or 'Not recorded'} · Next due: {_item.get('next_due') or 'Not set'}")
                    st.markdown(f"<span class='status-pill status-{_status_class}'>{_status}</span>", unsafe_allow_html=True)
                with _actions:
                    if st.button("Mark completed", key=f"checkup_done_{_item['id']}", use_container_width=True):
                        _item["completed"] = True
                        _item["last_completed"] = date.today().isoformat()
                        save_user_records("healthplain_checkups", "checkup_records")
                        st.rerun()
                    if st.button("Remove", key=f"checkup_remove_{_item['id']}", use_container_width=True):
                        st.session_state["checkup_records"] = [x for x in checkups if x["id"] != _item["id"]]
                        save_user_records("healthplain_checkups", "checkup_records")
                        st.rerun()
else:
    st.info("Your personal tracker is empty. Add a prompt above when you want to keep an eye on it.")


# Featured AI assistant
st.markdown('<div id="ai-assistant"></div>', unsafe_allow_html=True)
st.markdown("""
<div class="assistant-feature">
    <div class="assistant-eyebrow">HEALTHPLAIN AI ASSISTANT</div>
    <h2>Healthcare information, made clearer.</h2>
    <p>
        Turn complex medical documents into clear explanations.
        Understand unfamiliar terminology and prepare meaningful
        questions for your healthcare professional.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")

_assistant_action_col, _assistant_spacer = st.columns([1.35, 4])
with _assistant_action_col:
    if st.button("Explore your AI assistant", key="explore_ai_assistant", use_container_width=True):
        st.session_state["show_ai_assistant"] = True
        st.session_state["ai_assistant_opened"] = True
        st.toast("Your AI assistant is ready below.", icon="✦")

# Recent activity
st.markdown("### Your recent activity")
st.caption("Your latest activity will appear here as you use HealthPlain AI.")

if st.session_state["document_library"]:
    latest_document = st.session_state["document_library"][-1]
    with st.container(border=True):
        st.markdown("**Most recently added document**")
        st.write(latest_document["name"])
        st.caption(f"Added {latest_document['added_at']} · Current session only")
else:
    with st.container(border=True):
        st.caption("No documents added in this session yet.")

# Privacy reminder
st.write("")
st.caption(
    "HealthPlain AI is a student prototype. "
    "Please use fictional or anonymised documents only. "
    "It does not replace professional medical advice."
)

st.divider()

# -----------------------------
# MAIN PAGE
# -----------------------------

st.markdown('<div id="appointment-preparation"></div>', unsafe_allow_html=True)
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
st.subheader("Upload your document")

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
                    if extracted_text != st.session_state.get("document_text"):
                        for key in ("ai_explanation", "medical_terminology", "doctor_questions", "document_answer"):
                            st.session_state.pop(key, None)
                    st.session_state["document_text"] = extracted_text
                    st.session_state["document_name"] = uploaded_file.name
                    st.session_state["help_option"] = help_option

                    existing_library = st.session_state["document_library"]
                    matching_document = next(
                        (item for item in existing_library if item["name"] == uploaded_file.name),
                        None
                    )
                    if matching_document:
                        matching_document["text"] = extracted_text
                        matching_document["added_at"] = datetime.now().strftime("%d %b %Y, %H:%M")
                        document_id = matching_document["id"]
                    else:
                        document_id = f"doc_{len(existing_library) + 1}_{int(datetime.now().timestamp())}"
                        existing_library.append({
                            "id": document_id,
                            "name": uploaded_file.name,
                            "text": extracted_text,
                            "added_at": datetime.now().strftime("%d %b %Y, %H:%M")
                        })
                    st.session_state["active_library_document_id"] = document_id

                    st.success("Your document has been read and added to your session library!")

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

    st.subheader("Your extracted document text")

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




if "document_text" in st.session_state:
    if st.button("Generate my explanation", use_container_width=True):
        with st.spinner("HealthPlain AI is reading your document..."):
            try:
                st.session_state["ai_explanation"] = explain_healthcare_document(
                    st.session_state["document_text"],
                    st.session_state["help_option"],
                    explanation_level
                )
                st.success("Your document has been analysed successfully.")
            except Exception as e:
                st.error(f"Something went wrong: {e}")

    if "ai_explanation" in st.session_state:
        st.subheader("Your plain-English explanation")
        with st.container(border=True):
            st.markdown(st.session_state["ai_explanation"])
        st.info(
            "HealthPlain AI provides general information to help you "
            "understand healthcare documents. It does not provide a "
            "diagnosis or replace advice from a qualified healthcare professional."
        )

    st.divider()
    st.subheader("Medical Terminology Translator")
    st.write("Discover what complicated medical words and phrases in your document mean.")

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

if "document_text" in st.session_state:
    if "medical_terminology" in st.session_state:
        st.subheader("Your medical terminology explained")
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
                st.session_state["doctor_questions"] = generate_doctor_questions(
                    st.session_state["document_text"]
                )
            except Exception as e:
                st.error(f"Something went wrong: {e}")
st.markdown('<div id="appointment-preparation"></div>', unsafe_allow_html=True)

if "doctor_questions" in st.session_state:

    st.subheader("Your appointment preparation")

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
st.subheader("Ask HealthPlain AI")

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
