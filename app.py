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

if "chain" not in st.session_state:
    st.session_state.chain = None

if "messages" not in st.session_state:
    st.session_state.messages = []

url = st.text_input("Enter YouTube URL")

if st.button("Process Video"):

    if not url.strip():
        st.warning("Please enter a YouTube URL.")
    else:
        try:
            with st.spinner("Processing video..."):

                video_id = extract_video_id(url)

                transcript = fetch_transcript(video_id)

                vector_store = create_vectorStore(transcript)

                retriever = create_retriever(vector_store)

                st.session_state.chain = create_chain(retriever)

                st.session_state.messages = []

            st.success("Video processed successfully!")

        except Exception as e:
            st.error(f"Error: {str(e)}")


for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


if st.session_state.chain is not None:

    query = st.chat_input("Ask something about the video...")

    if query:

        with st.chat_message("user"):
            st.markdown(query)

        history = "\n".join(
            f"{msg['role']}: {msg['content']}"
            for msg in st.session_state.messages
        )

        with st.chat_message("assistant"):
            try:
                with st.spinner("Thinking..."):

                    answer = st.session_state.chain.invoke({
                        "query": query,
                        "chat_history": history
                    })

                    st.markdown(answer)

                st.session_state.messages.append({
                    "role": "user",
                    "content": query
                })
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")

else:
    st.info("Process a YouTube video before asking questions.")
