from openai import OpenAI
import streamlit as st

st.set_page_config(page_title="Streamlit Chat", page_icon=":speech_balloon:")
st.title("Chatbot")

client = st.set_page_config(page_title="Streamlit Chat", page_icon=":speech_balloon:")
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
if "openai_model" not in st.session_state:
    st.session_state.openai_model = "gpt-5.4"

if "messages" not in st.session_state:
    st.session_state.messages = []

if prompt :=st.chat_input("Your answer."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model=st.session_state["open_model"],
            messages=[
                {"role": m["role"], "content": m["content"]} 
                for m in st.session_state.messages
            ],
                stream=True,
        )
        response = st.write_stream(stream)
    st.session_state.messages.append({"role": "assistant", "content": response})
            
