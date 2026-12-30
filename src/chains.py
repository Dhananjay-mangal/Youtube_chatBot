from langchain_ollama import ChatOllama
from langchain_core.runnables import RunnableLambda, RunnablePassthrough, RunnableParallel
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
        temperature=0.2
    )

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a helpful YouTube video assistant.

            Answer questions using ONLY the provided
            transcript context.

            If the answer is not available in the
            transcript, clearly say that you don't know.

            Keep answers simple and accurate.

            Transcript Context:
            {context}
            """
        ),
        (
            "human",
            """
            Previous conversation:
            {chat_history}

            Current question:
            {question}
            """
        )
    ])

    parser = StrOutputParser()

    
    parallel_chain = RunnableParallel({
        "context": RunnableLambda(lambda x: x["query"]) | retriever | RunnableLambda(format_docs),
        "query": RunnableLambda(lambda x: x["query"]),
        "chat_history": RunnableLambda(lambda x: x["chat_history"])
    })

    main_chain = parallel_chain | prompt | llm | parser

    return main_chain