# app.py
import streamlit as st
from state_manager import HiringStateManager
from interview_manager import InterviewManager
from storage_manager import save_candidate_profile

st.set_page_config(page_title="TalentScout Hiring Assistant")
st.title("🤖 TalentScout Hiring Assistant")

if "manager" not in st.session_state:
    st.session_state.manager = HiringStateManager()

if "interview" not in st.session_state:
    st.session_state.interview = None

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome! Please provide your full name."}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Type here...")

if user_input:
    
    st.chat_message("user").markdown(user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})
    manager = st.session_state.manager

    if manager.state != "interview":
        response = manager.process_input(user_input)
        st.session_state.messages.append({"role": "assistant", "content": response})

        if manager.state == "interview":
            # TODO store_user_data
            save_candidate_profile(manager.candidate_data)
            st.session_state.interview = InterviewManager(manager.candidate_data)
            interview = st.session_state.interview
            print(f" Starting the interview.")
            question = interview.generate_question()
            st.session_state.messages.append({"role": "assistant", "content": question})
            

        st.rerun()

    else:
        interview = st.session_state.interview

        if interview.phase == "evaluate":
            
            evaluation = interview.evaluate_answer(user_input)
            st.session_state.messages.append({"role": "assistant", "content": evaluation})
            
        if interview.phase == 'ask_question':
            question = interview.generate_question()
            st.session_state.messages.append({"role": "assistant", "content": question})

        st.rerun()