import streamlit as st
import requests
import json
import time

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="EduBot Pro", 
    page_icon="🎓", 
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- MODERN UI CUSTOM CSS ---
st.markdown("""
    <style>
    /* Mengimpor Font Modern */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #fcfdfe;
    }

    /* Styling Header / Judul */
    .main-header {
        background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
        padding: 2.5rem 1.5rem;
        border-radius: 24px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px -10px rgba(37, 99, 235, 0.3);
    }
    
    .main-header h1 {
        margin: 0;
        font-weight: 800;
        letter-spacing: -1.5px;
        font-size: 2.5rem;
    }

    /* Styling Chat Bubbles */
    .stChatMessage {
        border-radius: 24px !important;
        padding: 12px 18px !important;
        margin-bottom: 12px !important;
        border: 1px solid #f1f5f9 !important;
    }

    /* Kotak Analogi Modern */
    .analogy-box {
        background-color: #f8fbff;
        border-left: 6px solid #2563eb;
        padding: 1.5rem;
        border-radius: 16px;
        margin: 1.5rem 0;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.05);
    }
    
    .analogy-title {
        color: #1e40af;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 10px;
        font-size: 1.1rem;
    }

    /* Input Area Styling */
    .stChatInputContainer {
        border-radius: 24px !important;
        border: 1px solid #e2e8f0 !important;
        background: white !important;
        box-shadow: 0 -4px 20px rgba(0,0,0,0.03) !important;
        padding: 5px !important;
    }

    /* Tombol Chips / Rekomendasi */
    div.stButton > button {
        border-radius: 16px !important;
        border: 1.5px solid #f1f5f9 !important;
        background-color: white !important;
        color: #1e293b !important;
        padding: 0.6rem 1.2rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        font-weight: 600 !important;
    }
    
    div.stButton > button:hover {
        border-color: #2563eb !important;
        color: #2563eb !important;
        background-color: #f0f7ff !important;
        transform: translateY(-3px);
        box-shadow: 0 10px 15px -3px rgba(37, 99, 235, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- KONFIGURASI API ---
apiKey = "AIzaSyBf9AlMGGGX7sVFVkAUAWtgDCoIMhcncMw" 
MODEL_NAME = "gemini-2.5-flash"

# --- INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3429/3429433.png", width=70)
    st.title("Pengaturan")
    tone = st.selectbox("Gaya Bahasa", ["Formal", "Santai"], index=0)
    
    st.divider()
    if st.button("🗑️ Reset Percakapan", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- FUNGSI API ---
def get_ai_response(prompt, history, tone_style):
    system_prompt = f"""
    Kamu adalah EduBot Pro, asisten akademik elit. 
    Gunakan gaya bahasa {tone_style} yang profesional, kredibel, dan inspiratif. 
    FORMAT OUTPUT:
    1. Mulai dengan ringkasan singkat.
    2. Gunakan poin-poin jika menjelaskan lebih dari satu hal.
    3. Gunakan kata "**Analogi:**" diikuti penjelasan sederhana untuk konsep sulit.
    4. Selalu berikan satu pertanyaan tindak lanjut di akhir untuk memicu rasa ingin tahu.
    """
    
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={apiKey}"
    
    contents = []
    for msg in history:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    
    contents.append({"role": "user", "parts": [{"text": prompt}]})
    
    payload = {
        "contents": contents,
        "systemInstruction": {"parts": [{"text": system_prompt}]}
    }
    
    headers = {"Content-Type": "application/json"}
    
    for retry in range(5):
        try:
            response = requests.post(api_url, headers=headers, json=payload)
            if response.status_code == 200:
                result = response.json()
                return result['candidates'][0]['content']['parts'][0]['text']
            elif response.status_code == 429:
                time.sleep(2**retry)
            else:
                return f"Error {response.status_code}: {response.text}"
        except Exception as e:
            if retry == 4:
                return f"Koneksi terganggu: {str(e)}"
            time.sleep(2**retry)

# --- FUNGSI RENDER PESAN ---
def display_message(role, content):
    with st.chat_message(role):
        if "**Analogi:**" in content:
            parts = content.split("**Analogi:**")
            st.markdown(parts[0])
            st.markdown(f"""
                <div class="analogy-box">
                    <div class="analogy-title">
                        <span>💡</span><span>Analogi Konsep</span>
                    </div>
                    <div style="color: #475569; line-height: 1.6;">{parts[1]}</div>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(content)

# --- UI UTAMA ---
# Header Modern
st.markdown("""
    <div class="main-header">
        <h1>🎓 EduBot Pro</h1>
        <p style="opacity: 0.85; font-weight: 500; font-size: 1.1rem; margin-top: 10px;">Asisten Akademik Cerdas Anda</p>
    </div>
    """, unsafe_allow_html=True)

# Tampilkan chat yang sudah ada
chat_placeholder = st.container()
with chat_placeholder:
    for message in st.session_state.messages:
        display_message(message["role"], message["content"])

# Input Logic
user_input = None
if prompt := st.chat_input("Tanyakan konsep pelajaran yang sulit..."):
    user_input = prompt

# Tombol Rekomendasi (Hanya tampil di awal)
if not st.session_state.messages:
    st.markdown("<p style='text-align: center; color: #64748b; font-weight: 700; margin-bottom: 15px; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px;'>Mulai Belajar:</p>", unsafe_allow_html=True)
    cols = st.columns(2)
    if cols[0].button("🛡️ Apa itu Keamanan Siber?", use_container_width=True):
        user_input = "Apa itu Keamanan Siber?"
    if cols[1].button("⚖️ Jelaskan Hukum Newton", use_container_width=True):
        user_input = "Jelaskan Hukum Newton"

# Pemrosesan Respon
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with chat_placeholder:
        display_message("user", user_input)

    with chat_placeholder:
        with st.chat_message("assistant"):
            with st.spinner("Sedang merumuskan penjelasan terbaik..."):
                response = get_ai_response(user_input, st.session_state.messages[:-1], tone)
                display_message("assistant", response)
                st.session_state.messages.append({"role": "assistant", "content": response})
    
    st.rerun()