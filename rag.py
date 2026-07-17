from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.messages import SystemMessage, HumanMessage

# Load embedding model
embeddings = OllamaEmbeddings(model="bge-m3")

# Load LLM
llm = ChatOllama(model="qwen2.5:1.5b")

# Load FAISS vector database
vector_db = FAISS.load_local(
    "database/vector_db",
    embeddings,
    allow_dangerous_deserialization=True
)

def ask(question, vector_db, k=4):
    """
    Retrieve relevant chunks from the vector database and answer the question
    using only the retrieved context.
    """

    retriever = vector_db.as_retriever(
        search_kwargs={"k": k}
    )

    retrieved_chunks = retriever.invoke(question)

    context = ""

    for chunk in retrieved_chunks:
        document = chunk.metadata.get("document", "UNKNOWN")
        page = chunk.metadata.get("page", "UNKNOWN")

        context += (
            f"[{document}, p.{page}]: {chunk.page_content}\n\n"
        )

    system_instructions = """
You are a document question-answering assistant.

Answer the user's question using ONLY the provided context.

Rules:
- Do not use outside knowledge.
- If the answer is not contained in the context, say:
  "The provided documents do not contain enough information to answer this question."
- After every factual statement, include the supporting source in the format:
  [document, p.page]
"""

    prompt = f"""{context}

Question:
{question}
"""

    messages = [
        SystemMessage(content=system_instructions),
        HumanMessage(content=prompt)
    ]

    response = llm.invoke(messages)
    return response.content


def main():
    print("=" * 60)
    print("Document RAG Assistant")
    print("Type 'exit' or 'quit' to end the session.")
    print("=" * 60)

    while True:
        try:
            question = input("\nYou: ").strip()

            if not question:
                continue

            if question.lower() in {"exit", "quit"}:
                print("\nGoodbye!")
                break

            answer = ask(question, vector_db)

            print("\nAssistant:")
            print(answer)

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break

        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()