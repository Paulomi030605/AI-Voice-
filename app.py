import io
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from gtts import gTTS

# Load environment variables
load_dotenv()

# Initialize Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Page configuration
st.set_page_config(
    page_title="Google Voice Assistant",
    page_icon="💡",
    layout="centered"
)

st.title("🎙️ Gemini Text to Speech Voice Assistant")
st.write("Ask me anything, or enter text, and listen to the response!")

# Mode and Language Controls
col1, col2 = st.columns(2)

with col1:
    mode = st.radio(
        "Choose Mode",
        ["Ask Gemini and Speak Answer", "Read My Text Only"]
    )

with col2:
    lang_map = {
        "English (US)": ("en", "com"),
        "English (UK)": ("en", "co.uk"),
        "Hindi (India)": ("hi", "co.in")
    }

    selected_lang = st.selectbox(
        "Select Language",
        list(lang_map.keys())
    )

    lang_code, tld = lang_map[selected_lang]

# User Input
user_input = st.text_area(
    "Enter your question or text here...",
    placeholder="Type your question or text...",
    height=120
)

# Generate Text and Audio
if st.button("🎙️ Generate Speech", type="primary"):

    if not user_input.strip():
        st.warning("Please enter some text first!")

    else:
        try:
            with st.spinner("Processing..."):

                # Decide what text to speak
                if mode == "Ask Gemini and Speak Answer":

                    response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=(
                            f"Answer the following question in "
                            f"{selected_lang}. Keep the answer clear "
                            f"and conversational:\n{user_input}"
                        )
                    )

                    text_to_speak = response.text

                    if not text_to_speak:
                        st.error("Gemini could not generate a response.")
                        st.stop()

                else:
                    text_to_speak = user_input

                # Display generated text
                st.subheader("🖊️ Script")
                st.info(text_to_speak)

                # Generate audio using gTTS
                tts = gTTS(
                    text=text_to_speak,
                    lang=lang_code,
                    tld=tld,
                    slow=False
                )

                # Store audio in memory
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)

                # Get audio bytes
                audio_bytes = audio_buffer.getvalue()

                # Play audio in Streamlit
                st.subheader("🔊 Audio Output")

                st.audio(
                    audio_bytes,
                    format="audio/mp3"
                )

                # Download audio
                st.download_button(
                    label="⬇️ Download Audio",
                    data=audio_bytes,
                    file_name="gemini_speech.mp3",
                    mime="audio/mpeg"
                )

                st.success("Speech generated successfully!")

        except Exception as e:
            st.error(f"An error occurred: {e}")