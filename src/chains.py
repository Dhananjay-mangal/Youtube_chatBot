from langchain_ollama import ChatOllama
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


def format_docs(docs):

    return "\n\n".join(
        doc.page_content if not isinstance(doc, tuple) else doc[0].page_content
        for doc in docs
    )


def create_chain(retriever):

    llm = ChatOllama(
        model="qwen:latest",
        temperature=0.0,
        repeat_penalty=1.12
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "You are a helpful YouTube video assistant.\n\n"
            "Answer questions using ONLY the provided Transcript Context below.\n"
            "- If the answer or summary is in the Transcript Context, answer clearly using only facts from the Transcript Context.\n"
            "- Do NOT use outside knowledge or general facts not stated in the Transcript Context.\n"
            "- If the answer is not in the Transcript Context, say: \"I do not know based on the video transcript.\"\n\n"
            "Transcript Context:\n"
            "{context}"
        ),
        (
            "human",
            "Previous conversation:\n"
            "{chat_history}\n\n"
            "Current question:\n"
            "{query}\n\n"
            "Answer using ONLY the Transcript Context above. If not mentioned there, say \"I do not know based on the video transcript.\""
        )
    ])

    parser = StrOutputParser()

    parallel_chain = RunnableParallel({
        "context": RunnableLambda(lambda x: x["query"]) | retriever | RunnableLambda(format_docs),
        "query": RunnableLambda(lambda x: x["query"]),
        "chat_history": RunnableLambda(lambda x: x.get("chat_history", ""))
    })

    main_chain = parallel_chain | prompt | llm | parser

    return main_chain
