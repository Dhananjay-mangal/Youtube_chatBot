from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document


def create_vectorStore(transcript):
    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    document = Document(page_content=transcript)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_documents([document])

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vectorStore = FAISS.from_documents(
        chunks,
        embeddings
    )

    return vectorStore


def create_retriever(vectorStore):

    retriever = vectorStore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )

    return retriever
