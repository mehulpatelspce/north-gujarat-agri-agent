import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="North Gujarat Agriculture Agent",
    page_icon="🌾",
    layout="wide"
)

# Styling
st.markdown("""
    <style>
        .main-header {
            color: #2e7d32;
            text-align: center;
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #558b2f;
            text-align: center;
            font-size: 1.1em;
            margin-bottom: 20px;
        }
        .response-box {
            background-color: #f1f8e9;
            border-left: 4px solid #2e7d32;
            padding: 15px;
            border-radius: 5px;
            margin: 15px 0;
        }
        .error-box {
            background-color: #ffebee;
            border-left: 4px solid #c62828;
            padding: 15px;
            border-radius: 5px;
            margin: 15px 0;
        }
    </style>
""", unsafe_allow_html=True)

# Title and Logo - Side by side
col_logo, col_text = st.columns([1, 3])

with col_logo:
    st.image("data/spu_logo.png", use_container_width=True)

with col_text:
    st.markdown("<div class='main-header'>🌾 AI Agent - North Gujarat Agriculture</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>AI-Powered Agricultural Advisory System</div>", unsafe_allow_html=True)


# Server configuration
st.sidebar.header("⚙️ Configuration")
server_url = st.sidebar.text_input(
    "Server URL",
    value="http://127.0.0.1:8000",
    help="FastAPI server endpoint"
)

backend = st.sidebar.selectbox(
    "Model backend",
    options=["llama-cpp", "ollama"],
    index=1,
    help="Choose the inference backend. Use Ollama for model names like Jayasimma/Puzhavan:latest."
)

model_path = st.sidebar.text_input(
    "Model path or Ollama model name",
    value="Jayasimma/Puzhavan:latest",
    help="For Ollama, enter the model name; for llama-cpp, enter a local file path."
)

st.sidebar.markdown(
    f"**Selected Backend:** {backend}  \
**Model Path:** {model_path}"
)

# Initialize session state for chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Main chat interface
st.markdown("### Ask Your Agricultural Question")

# Create two columns: input and button
col1, col2 = st.columns([4, 1])

with col1:
    user_question = st.text_input(
        "Enter your question:",
        placeholder="e.g., What is the best crop to grow in summer in North Gujarat?",
        label_visibility="collapsed"
    )

with col2:
    submit_button = st.button("🔍 Ask", use_container_width=True)

# Process the question
if submit_button and user_question:
    with st.spinner("Consulting the agricultural expert..."):
        try:
            # Make request to the FastAPI server
            response = requests.post(
                f"{server_url}/query",
                json={
                    "question": user_question,
                    "backend": backend,
                    "model_path": model_path,
                },
                timeout=120,
            )

            if response.status_code == 200:
                answer = response.json().get("answer", "No answer received")

                # Add to chat history
                st.session_state.chat_history.append({
                    "question": user_question,
                    "answer": answer,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })

                # Display response
                st.markdown("<div class='response-box'>", unsafe_allow_html=True)
                st.markdown(f"**Q:** {user_question}")
                st.markdown(f"\n**A:** {answer}")
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.error(f"Server error: {response.status_code}")
                st.markdown("<div class='error-box'>", unsafe_allow_html=True)
                st.write(response.text)
                st.markdown("</div>", unsafe_allow_html=True)

        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to the server")
            st.markdown("<div class='error-box'>", unsafe_allow_html=True)
            st.markdown(f"""
            **Server not running!** 
            
            Start the FastAPI server with:
            ```powershell
            cd 'c:/Users/AI SERVER/north-gujarat-agri-agent'
            $env:PYTHONPATH = 'src'
            ./.venv/Scripts/python.exe -m agri_agent.main --serve
            ```
            """)
            st.markdown("</div>", unsafe_allow_html=True)
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Display chat history
if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("### 📜 Chat History")
    
    for idx, chat in enumerate(reversed(st.session_state.chat_history), 1):
        with st.expander(f"Q{len(st.session_state.chat_history) - idx + 1}: {chat['question'][:60]}..."):
            st.markdown(f"**Question:** {chat['question']}")
            st.markdown(f"\n**Answer:** {chat['answer']}")
            st.caption(f"Asked at: {chat['timestamp']}")
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.chat_history = []
        st.rerun()

# Footer with information
st.markdown("---")
st.markdown("""
### 📚 About This Agent
This AI-powered agricultural advisory system provides personalized recommendations for farmers in North Gujarat region.
It uses local knowledge and machine learning to deliver accurate agricultural guidance.

**Features:**
- 🌱 Crop recommendations
- 💧 Irrigation advice
- 🌾 Pest management
- 📅 Seasonal planning
- 🌍 Weather-based guidance
""")
