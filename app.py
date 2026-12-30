import streamlit as st
from dotenv import load_dotenv

from src.youtube import extract_video_id, fetch_transcript
from src.rag import create_vectorStore, create_retriever
from src.chains import create_chain


load_dotenv()

st.set_page_config(
    page_title="YouTube Chatbot",
    page_icon="🎬"
)

st.title("🎬 YouTube Chatbot")
st.write("Paste a YouTube URL and start chatting with the video.")

# Initialize session state
if "chain" not in st.session_state:
    st.session_state.chain = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# YouTube URL input
url = st.text_input("Enter YouTube URL")

if st.button("Process Video"):

    try:
        with st.spinner("Processing video..."):

            video_id = extract_video_id(url)

            transcript = fetch_transcript(video_id)

            vector_store = create_vector_store(transcript)

            retriever = create_retriever(vector_store)

            st.session_state.chain = create_chain(retriever)

            st.session_state.messages = []

        st.success("Video processed successfully!")

    except Exception as e:
        st.error(f"Error: {str(e)}")


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
if st.session_state.chain is not None:

    question = st.chat_input("Ask something about the video...")

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Prepare conversation history
        history = "\n".join(
            f"{msg['role']}: {msg['content']}"
            for msg in st.session_state.messages[:-1]
        )

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                answer = st.session_state.chain.invoke({
                    "question": question,
                    "chat_history": history
                })

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

else:
    st.info("Process a YouTube video before asking questions.")
