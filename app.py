from openai import OpenAI
import streamlit as st
from streamlit_js_eval import streamlit_js_eval
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

# ADD THIS FUNCTION HERE
def show_feedback():
    st.session_state.feedback_shawn = True

# Initialize session state
if "openai_model" not in st.session_state:
    st.session_state.openai_model = "gpt-3.5-turbo"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "feedback_shawn" not in st.session_state:
    st.session_state.feedback_shawn = False
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
feedback_client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])  # ADD THIS LINE

st.set_page_config(page_title="Chatbot", page_icon="🤖")
st.title("🤖 Interview Bot")
st.markdown("🧠 **AI-Powered Job Interview**")

def complete_setup():
    st.session_state.setup_complete = True

# Setup form
if not st.session_state.setup_complete:
    st.subheader('👤 Personal Information', divider='rainbow')
    
    st.session_state["name"] = st.text_input(
        label="Name", max_chars=40, value=st.session_state.get("name", ""),
        placeholder="Enter your name", key="name_input"
    )
    st.session_state["experience"] = st.text_area(
        label="Experience", value=st.session_state.get("experience", ""),
        max_chars=200, placeholder="Enter your experience", key="experience_input"
    )
    st.session_state["skills"] = st.text_area(
        label="Skills", value=st.session_state.get("skills", ""),
        max_chars=200, placeholder="Enter your skills", key="skills_input"
    )

    st.write(f"**Name**: {st.session_state['name']}")
    st.write(f"**Experience**: {st.session_state['experience']}")
    st.write(f"**Skills**: {st.session_state['skills']}")

    st.subheader('Company and Position', divider='rainbow')
    
    if "level" not in st.session_state: st.session_state["level"] = "Junior"
    if "position" not in st.session_state: st.session_state["position"] = "Data Scientist"
    if "company" not in st.session_state: st.session_state["company"] = "Google"

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["level"] = st.radio("Level", ["Junior", "Mid-level", "Senior"], key="level_radio")
    with col2:
        st.session_state["position"] = st.selectbox("Position", 
            ("Data Scientist", "Data engineer", "ML Engineer", "BI Analyst", "Financial Analyst"), key="position_select")
        st.session_state["company"] = st.selectbox("Company", 
            ("Google", "Amazon", "Meta", "Microsoft", "Apple", "Netflix", "Tesla", "IBM", "Salesforce", "Oracle"), key="company_select")

    st.write(f"**Applying for**: {st.session_state['level']} {st.session_state['position']} at {st.session_state['company']}")

    if st.button("Start Interview", on_click=complete_setup):
        st.success("Setup complete! Interview starting...")

# Interview chat
if st.session_state.setup_complete and not st.session_state.chat_complete:
    st.info("**Introduce yourself to start!**", icon="👋")
    
    # System message (only once)
    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system", 
            "content": f"""You are an HR executive interviewing {st.session_state['name']} 
for {st.session_state['level']} {st.session_state['position']} at {st.session_state['company']}.

Ask EXACTLY ONE SHORT question per response. Wait for answer. Focus on {st.session_state['experience']}, {st.session_state['skills']}. After 4 questions: "Interview complete." ONLY."""
        }]

    # Display chat
    for message in st.session_state.messages[1:]:  # Skip system
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input (5 exchanges max)
    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Your answer:"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                stream = client.chat.completions.create(
                    model=st.session_state["openai_model"],
                    messages=st.session_state.messages,
                    stream=True,
                )
                response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.user_message_count += 1

    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True
        st.balloons()
        st.success("🎉 **Interview Complete!** Great job!")
        
if st.session_state.chat_complete and not st.session_state.feedback_shawn:
    st.subheader("📊 Get Interview Feedback", divider='rainbow')
    if st.button("Get Feedback", on_click=show_feedback):
        st.rerun()

if st.session_state.feedback_shawn:
    st.subheader("📋 Interview Feedback")

    conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])
    feedback_completion = feedback_client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": """You are a helpful HR expert providing feedback on a job interview.
Before the Feedback give a score of 1 to 10.
Follow this format:
Overall Score: X/10
[Your feedback here]
Give only the feedback. Do not ask any additional questions."""},
            {"role": "user", "content":f"Evaluate this interview. {conversation_history}"}
        ]
    ) 
    st.markdown(feedback_completion.choices[0].message.content)

    if st.button("🔄 Restart Interview", type="primary"):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")
