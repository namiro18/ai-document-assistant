from google import genai
from google.genai import types
from app.config import GEMINI_API_KEY, GEMINI_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)

def generate_answer(query, retrieved_chunks):
    """
    Generate an answer using retrieved document chunks.
    """
    context = "\n\n".join(
        [
            f"[Halaman {chunk['page']}]\n{chunk['text']}"
                    for chunk in retrieved_chunks
        ]            
    )
    prompt = f"""
Kamu adalah AI Document Assistant yang bertugas
menjawab pertanyaan berdasarkan dokumen yang diberikan.

INSTRUKSI:
1. Jawab berdasarkan CONTEXT yang tersedia.
2. Jangan mengarang informasi di luar dokumen.
3. Jika informasi tidak ditemukan, katakan bahwa
   informasi tersebut tidak tersedia dalam dokumen.
4. Gunakan bahasa yang sama dengan pertanyaan pengguna.
5. Sertakan nomor halaman sebagai sumber jawaban.

CONTEXT:
{context}

PERTANYAAN:
{query}

JAWABAN:
"""
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=1000
        )
    )
    return response.text