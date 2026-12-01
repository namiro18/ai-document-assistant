from app.rag_pipeline import (
    build_rag_pipeline,
    ask_question
)

PDF_PATH = "data/sample.pdf"

def main():
    print("=" * 50)
    print("         AI DOCUMENT ASSISTANT")
    print("=" * 50)

    # Build RAG pipeline once
    rag_data = build_rag_pipeline(PDF_PATH)

    print("\nDocument is ready!")
    print("You can now ask questions about the document.")
    print("Type 'exit' to quit.")

    while True:
        query = input("\nYour question: ").strip()

        if query.lower() == "exit":
            print("Goodbye!")
            break

        if not query:
            print("Please enter a question.")
            continue

        print("\nSearching document and generating answer...")

        try:
            result = ask_question(
                query=query,
                rag_data=rag_data,
                top_k=5
            )

            print("\n=== ANSWER ===")
            print(result["answer"])

            print("\n=== SOURCES ===")

            if result["sources"]:
                for page in result["sources"]:
                    print(f"- Page {page}")
            else:
                print("No sources found.")

        except Exception as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    main()