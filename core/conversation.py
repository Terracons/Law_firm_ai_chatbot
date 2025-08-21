from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationalRetrievalChain
from langchain_openai import ChatOpenAI

def make_conversation_chain(vectorstore, temperature=0.2, k_docs=3):
    print("[DEBUG] Creating conversation chain...")
    
    llm = ChatOpenAI(temperature=temperature, model="gpt-3.5-turbo")

    memory = ConversationBufferWindowMemory(
        memory_key="chat_history",
        return_messages=True,
        k=5,
        output_key="answer"   # ✅ tell memory which output to keep
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": k_docs})
    print("[DEBUG] Retriever ready")

    return ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        output_key="answer"   # ✅ also set on the chain
    )
