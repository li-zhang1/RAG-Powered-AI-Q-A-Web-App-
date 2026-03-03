from langchain_core.prompts.chat import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_openai import ChatOpenAI
from operator import itemgetter

import os
from dotenv import load_dotenv
load_dotenv()

# from .qdrant import vector_store

model = ChatOpenAI(
    model_name="gpt-4o",
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0
)

prompt_template = """
Answer the question based on the context, in a concise manner, in markdown and using bullet points where applicable.

Context:{context}

Question: {question}
"""

prompt = ChatPromptTemplate.from_template(prompt_template)

# retriever = vector_store.as_retriever(
#     search_kwargs={"k": 3}
# )

def get_retriever():
    """Get a fresh retriever instance"""
    from .qdrant import vector_store
    return vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 3
        }
    )


def create_chain():
    retriever = get_retriever() 
    chain = (
        {
            "context": retriever,
            "question": RunnablePassthrough(),
        }
        | RunnableParallel({
            "response": prompt | model,
            "context": itemgetter("context")
        })  
    )
    return chain

def get_answer_and_docs(question: str):
    chain = create_chain()
    response = chain.invoke(question)
    answer = response["response"].content
    context = response["context"]
    return {
        "answer": answer,
        "context": context
    }

response = get_answer_and_docs("what is A/B testing?")
print(response)
