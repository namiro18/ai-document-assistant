from app.llm import generate_answer

query = "What model is used for food detection?"

retrieved_chunks = [
    {
        "page": 3,
        "text": (
            "The model used in this research is YOLOv5. "
            "YOLOv5 can outperform other YOLO models "
            "in terms of accuracy and speed."
        )
    }
]

answer = generate_answer(query, retrieved_chunks)

print("\n=== GEMINI RESPONSE ===")
print(answer)