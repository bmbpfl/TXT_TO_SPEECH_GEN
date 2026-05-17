import streamlit as st
from gtts import gTTS
import tempfile
import os

# NEW IMPORTS
from docx import Document
import PyPDF2

# --- Page Config ---

st.set_page_config(
    page_title="Text to Voice Converter",
    page_icon="🎙️",
    layout="centered"
)

st.title("🎙️ Text to Voice Converter")
st.markdown(
    "Upload a TXT, DOCX, or PDF file, choose your language and voice gender, then generate speech."
)

# --- Language Configuration ---

LANGUAGE_MAP = {
    "English":    {"code": "en", "male_tld": "com",    "female_tld": "co.uk"},
    "Hindi":      {"code": "hi", "male_tld": "co.in",  "female_tld": "co.in"},
    "Tamil":      {"code": "ta", "male_tld": "co.in",  "female_tld": "co.in"},
    "Telugu":     {"code": "te", "male_tld": "co.in",  "female_tld": "co.in"},
    "Malayalam":  {"code": "ml", "male_tld": "co.in",  "female_tld": "co.in"},
    "Kannada":    {"code": "kn", "male_tld": "co.in",  "female_tld": "co.in"},
    "Marathi":    {"code": "mr", "male_tld": "co.in",  "female_tld": "co.in"},
    "Gujarati":   {"code": "gu", "male_tld": "co.in",  "female_tld": "co.in"},
    "Urdu":       {"code": "ur", "male_tld": "co.in",  "female_tld": "co.in"},
}

# --- Helper Functions ---

def extract_text_from_txt(uploaded_file):
    return uploaded_file.read().decode("utf-8")


def extract_text_from_docx(uploaded_file):
    doc = Document(uploaded_file)

    text = []
    for para in doc.paragraphs:
        if para.text.strip():
            text.append(para.text)

    return "\n".join(text)


def extract_text_from_pdf(uploaded_file):
    pdf_reader = PyPDF2.PdfReader(uploaded_file)

    text = ""

    for page in pdf_reader.pages:
        extracted = page.extract_text()

        if extracted:
            text += extracted + "\n"

    return text


def extract_text(uploaded_file):
    file_extension = uploaded_file.name.split(".")[-1].lower()

    if file_extension == "txt":
        return extract_text_from_txt(uploaded_file)

    elif file_extension == "docx":
        return extract_text_from_docx(uploaded_file)

    elif file_extension == "pdf":
        return extract_text_from_pdf(uploaded_file)

    else:
        raise ValueError("Unsupported file type")


# --- Step 1: File Upload ---

st.markdown("### 📄 Step 1: Upload File")

uploaded_file = st.file_uploader(
    "Choose a TXT, DOCX, or PDF file",
    type=["txt", "docx", "pdf"]
)

text_content = ""

if uploaded_file is not None:

    try:
        text_content = extract_text(uploaded_file)

        if text_content.strip():

            with st.expander("📃 Preview File Content", expanded=True):
                st.text_area(
                    "File Content",
                    text_content,
                    height=220,
                    disabled=True
                )

            st.success(
                f"✅ File uploaded: {uploaded_file.name} "
                f"({len(text_content)} characters)"
            )

        else:
            st.warning("⚠️ No readable text found in the uploaded file.")

    except Exception as e:
        st.error(f"❌ Error reading file: {str(e)}")

# --- Step 2: Gender Selection ---

st.markdown("### 🚻 Step 2: Select Voice Gender")

gender = st.radio(
    "Voice Gender",
    options=["Female 👩", "Male 👨"],
    horizontal=True
)

selected_gender = "female" if "Female" in gender else "male"

# --- Step 3: Language Selection ---

st.markdown("### 🌐 Step 3: Select Text Language")

selected_language = st.selectbox(
    "Language of the text",
    options=list(LANGUAGE_MAP.keys()),
    index=0
)

lang_info = LANGUAGE_MAP[selected_language]

lang_code = lang_info["code"]

tld = (
    lang_info["male_tld"]
    if selected_gender == "male"
    else lang_info["female_tld"]
)

st.info(
    f"🔊 Will generate {selected_gender.capitalize()} voice in "
    f"{selected_language} "
    f"(lang code: {lang_code}, accent: {tld})"
)

# --- Step 4: Generate Voice ---

st.markdown("### 🎧 Step 4: Generate & Download Audio")

if st.button(
    "🎙️ Generate Voice",
    use_container_width=True,
    type="primary"
):

    if not text_content.strip():

        st.error(
            "⚠️ Please upload a file with readable text before generating audio."
        )

    else:

        with st.spinner("Generating audio... please wait ⏳"):

            try:

                # Limit for gTTS stability
                MAX_CHARACTERS = 4500

                if len(text_content) > MAX_CHARACTERS:
                    st.warning(
                        f"⚠️ Text is very large ({len(text_content)} chars). "
                        f"Only first {MAX_CHARACTERS} characters will be used."
                    )

                    text_content = text_content[:MAX_CHARACTERS]

                # Generate speech
                tts = gTTS(
                    text=text_content,
                    lang=lang_code,
                    tld=tld,
                    slow=False
                )

                # Save temp MP3
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".mp3"
                ) as tmp_file:

                    tts.save(tmp_file.name)
                    tmp_path = tmp_file.name

                # Read generated audio
                with open(tmp_path, "rb") as audio_file:
                    audio_bytes = audio_file.read()

                # Cleanup
                os.unlink(tmp_path)

                st.success("✅ Audio generated successfully!")

                # Audio player
                st.audio(audio_bytes, format="audio/mp3")

                # Download button
                output_filename = (
                    f"output_{selected_language.lower()}_"
                    f"{selected_gender}.mp3"
                )

                st.download_button(
                    label="⬇️ Download Audio (.mp3)",
                    data=audio_bytes,
                    file_name=output_filename,
                    mime="audio/mpeg",
                    use_container_width=True
                )

            except Exception as e:

                st.error(f"❌ Error generating audio: {str(e)}")

                st.info(
                    "Make sure required packages are installed:\n"
                    "`pip install gTTS python-docx PyPDF2`"
                )

# --- Footer ---

st.markdown("---")

st.markdown(
    """
    <div style='text-align:center; color:gray; font-size:13px;'>
    Powered by Google Text-to-Speech (gTTS) <br>
    Supports TXT, DOCX, PDF + 9 Languages
    </div>
    """,
    unsafe_allow_html=True
)