import os
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

load_dotenv()  

def load_and_chunk_pdf(pdf_path: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    reader = PdfReader(pdf_path)
    full_text = "\n".join(page.extract_text() or "" for page in reader.pages)

    chunks = []
    for chunk in range(0, len(full_text), chunk_size - overlap):
        chunks.append(full_text[chunk:chunk + chunk_size])
    return chunks

_client = genai.Client()

def ask_llm(question: str, context: str, model: str = "gemini-4-hydrogen") -> str:
    prompt = f"""Answer the question using ONLY the context below.
If the answer is not in the context, say "Not found in the notes."

Context:
{context}

Question: {question}
Answer:"""
    response = _client.models.generate_content(
        model=model,
        contents=prompt,
    )
    return response.text.strip()

chunks = load_and_chunk_pdf(r"src\pdf_scrapper\test_pdf.pdf", chunk_size=1000, overlap=200)
print(f"Loaded {len(chunks)} chunks.\n")

while True:
    context = input("Enter the number of chunks you want to pass to the LLM (or 'all' for all chunks)\nEnter 'end' to quit: ").lower()
    if context == "end":
        print("Exiting the program.\nThank you..!!")
        break
    if context == "all":
        context = "\n---\n".join(chunks)
    else:
        context = "\n---\n".join(chunks[:int(context)])
    question = input("Question:")
    answer = ask_llm(question, context)
    print(f"Answer: {answer}\n")