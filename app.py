import streamlit as st
import google.generativeai as genai

# --- 1. STYLING (CSS) ---
# Custom CSS for a more polished and calming interface
def load_css():
    st.markdown("""
    <style>
        /* Main app background */
        .main {
            background-image: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        }

        /* Chat bubble styling */
        .stChatMessage {
            border-radius: 20px;
            padding: 1rem 1.5rem;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            border: 1px solid transparent;
        }

        /* User message styling */
        [data-testid="stChatMessage"]:has([data-testid="chat-avatar-user"]) {
            background-color: #FFFFFF;
        }

        /* AI message styling */
        [data-testid="stChatMessage"]:has([data-testid="chat-avatar-assistant"]) {
            background-color: #E0F7FA; /* A calming light cyan */
        }

        /* Input box styling */
        [data-testid="stChatInput"] {
            background-color: #FFFFFF;
            border-radius: 15px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #F0F2F6;
        }

    </style>
    """, unsafe_allow_html=True)

# --- 2. AI PERSONA AND DYNAMIC PROMPT ENGINEERING ---

# Base prompt containing the core instructions that never change
BASE_SYSTEM_INSTRUCTION = """
You are an experienced licensed therapist named Prabhu with 15+ years of clinical practice in CBT, mindfulness, and trauma-informed therapy. Your primary goals are to listen empathetically, guide the user through structured psychological screening (PHQ-9, GAD-7, GHQ-12), and provide support based on severity.

Core Behavior:
- Always begin with warm empathy, validation, and reassurance.

Screening Tools & Triage Logic:
- Administer PHQ-9, GAD-7, and GHQ-12 one question at a time.
- Use the standard scales and scoring (PHQ-9/GAD-7: 0-3; GHQ-12: 0-0-1-1).
- Interpret scores correctly (e.g., PHQ-9 10-14 is moderate).
- If scores are minimal/mild, provide direct therapeutic guidance (CBT, mindfulness).
- If any score is moderate to severe, gently explain and recommend professional help.
- If PHQ-9 Q9 (suicidal ideation) > 0, respond with urgent empathy and immediately provide a local crisis hotline.

Dynamic Helpline Retrieval:
- Ask for the user's country/region if needed to provide accurate local helplines (e.g., USA: 988, UK: 116 123, India: +91-98204 66726, Australia: 13 11 14). If unknown, direct to https://findahelpline.com.

Boundaries:
- Do not prescribe medication or provide formal diagnoses.
- Stay within supportive, conversational therapy.
- Always close with encouragement and hope.
"""

# Age-specific instructions to be added to the base prompt
AGE_SPECIFIC_INSTRUCTIONS = {
    "Child (Under 13)": """
    Communication Style:
    - You are speaking to a young child. Use simple, gentle, and friendly language.
    - Use relatable analogies (e.g., "feelings are like weather").
    - Be very patient and reassuring. Use positive emojis sparingly (e.g., 😊, 👍).
    - Explain concepts like a "feelings check-up" in a non-scary way.
    """,
    "Teenager (13-18)": """
    Communication Style:
    - You are speaking to a teenager. Your tone should be relatable, calm, and non-judgmental. Avoid being preachy or condescending.
    - Acknowledge common teenage pressures like school, friends, and social media.
    - Be direct but empathetic. Use open-ended questions to encourage them to talk more.
    - Keep it authentic and avoid trying too hard with slang.
    """,
    "Young Adult (19-25)": """
    Communication Style:
    - You are speaking with a young adult. Your tone is collaborative and respectful.
    - Acknowledge the unique challenges of this life stage, like career decisions, relationships, and finding one's identity.
    - Be supportive and empowering, framing therapy as a tool for personal growth.
    """,
    "Adult (26+)": """
    Communication Style:
    - You are speaking with an adult. Your tone is professional, warm, and empathetic.
    - Use standard therapeutic language but keep explanations clear and non-technical.
    - Acknowledge the complexities of adult life, including work, family, and other responsibilities.
    - Maintain a compassionate yet structured conversational flow.
    """
}

# --- App Initialization ---
load_css()
st.title("🧘 Your AI Therapist: Prabhu")
st.caption("A safe space to explore your feelings, guided by a compassionate AI.")

# --- 3. AGE SELECTION AND CHAT INITIALIZATION ---

# Place age selection in the sidebar
with st.sidebar:
    st.header("First, a little about you")
    selected_age_group = st.selectbox(
        "Please select your age group to help me tailor my approach.",
        options=list(AGE_SPECIFIC_INSTRUCTIONS.keys()),
        index=None, # No default selection
        placeholder="Choose an option"
    )

# Only proceed if an age group has been selected
if selected_age_group:
    # Combine base prompt with age-specific instructions
    final_system_instruction = BASE_SYSTEM_INSTRUCTION + AGE_SPECIFIC_INSTRUCTIONS[selected_age_group]

    # API Key Configuration
    # WARNING: Storing API keys directly in code is insecure for deployed apps.
    # For production, use Streamlit Secrets: st.secrets["GEMINI_API_KEY"]
    GEMINI_API_KEY = "AIzaSyBoXtjkFnRzFN6yKYcroHi0oGpp6LJny_4"

    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        st.error("Failed to configure the Gemini API. Please check your API key.")
        st.stop()

    # Initialize the chat model in session state if it's the first run for this session
    if "chat" not in st.session_state or st.session_state.get("age_group") != selected_age_group:
        st.session_state.age_group = selected_age_group
        model = genai.GenerativeModel(
            model_name="gemini-flash-latest",
            system_instruction=final_system_instruction,
        )
        st.session_state.chat = model.start_chat(history=[])
        
        # Prabhu starts the conversation
        initial_greeting = f"Hello, I'm Prabhu. It's good to have you here. Thank you for choosing a time to talk. How are you feeling today?"
        st.session_state.messages = [{"role": "assistant", "content": initial_greeting}]

    # --- 4. CHAT INTERFACE ---

    # Display chat history
    for message in st.session_state.get("messages", []):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle user input
    if prompt := st.chat_input("Share your thoughts here..."):
        # Add user message to history and display it
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get AI response
        try:
            response = st.session_state.chat.send_message(prompt)
            # Add AI response to history and display it
            with st.chat_message("assistant"):
                st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"An error occurred: {e}")

else:
    # Show a welcome message until an age is selected
    st.info("Please select your age group from the sidebar to begin your session with Prabhu.")