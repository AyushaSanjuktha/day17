from pathlib import Path
import chromadb
import os
from dotenv import load_dotenv
from google import genai
from ai_project_skeleton.embedding_utils import embed
load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
chroma_client = chromadb.PersistentClient(
    path=".chroma"
)
collection = chroma_client.get_or_create_collection(
    name="policy_rag_v1",
    metadata={"hnsw:space": "cosine"}
)

DATA_DIR = Path("data/policies")
CHUNK_SIZE = 100
CHUNK_OVERLAP = 20
TOP_K =2
SCORE_THRESHOLD = 0.65
print("Policy RAG initialized successfully!")
def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping word chunks."""
    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def ingest():
    """Load policy files, create chunks and store them in ChromaDB."""
    all_chunks = []
    all_ids = []
    all_metadata = []

    for file_path in DATA_DIR.glob("*.md"):
        text = file_path.read_text(encoding="utf-8")

        current_section = "General"

        for line in text.splitlines():
            if line.startswith("#"):
                current_section = line.lstrip("#").strip()
                continue

            if not line.strip():
                continue

            # Collect content under each section
            chunks = chunk_text(line)

            for chunk in chunks:
                chunk_id = f"{file_path.stem}_{len(all_chunks)}"

                all_chunks.append(chunk)
                all_ids.append(chunk_id)
                all_metadata.append({
                    "source": file_path.name,
                    "section": current_section
                })

    if not all_chunks:
        print("No policy documents found.")
        return

    vectors = embed(all_chunks)

    collection.upsert(
        ids=all_ids,
        documents=all_chunks,
        embeddings=vectors,
        metadatas=all_metadata
    )

    print("Documents processed:", len(list(DATA_DIR.glob("*.md"))))
    print("Chunks stored:", collection.count())

def retrieve(query, top_k=TOP_K):
    """Retrieve the most relevant policy chunks."""
    query_vector = embed([query])[0]

    results = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []

    for i in range(len(results["ids"][0])):
        distance = results["distances"][0][i]
        similarity = 1 - distance

        retrieved.append({
            "chunk_id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "score": similarity
        })

    return retrieved
def answer(query):
    """Generate an answer using retrieved policy context."""

    results = retrieve(query)

    if not results:
        return "I don't know based on the provided policies."

    best_score = results[0]["score"]

    print("\nRetrieval results:")
    for item in results:
        print(
            f'{item["chunk_id"]} | '
            f'Score: {item["score"]:.4f} | '
            f'Source: {item["metadata"]["source"]}'
        )

    # Refuse if the best result is below the threshold
    if best_score < SCORE_THRESHOLD:
        return "I don't know based on the provided policies."

    context = ""

    for item in results:
        context += (
            f'\nChunk ID: {item["chunk_id"]}\n'
            f'Source: {item["metadata"]["source"]}\n'
            f'Section: {item["metadata"]["section"]}\n'
            f'Content: {item["text"]}\n'
        )

    prompt = f"""
You are an HR and IT Policy Assistant.
Answer using only the policy context.
Do not use outside knowledge or invent rules.
Include the relevant chunk ID as a citation.
If the answer is unavailable, say:
"I don't know based on the provided policies."

Policy Context:
{context}

Question:
{query}

Answer:
"""

    complex_words = [
        "compare", "explain", "analyze",
        "difference", "summarize", "evaluate"
    ]

    is_complex = (
        len(query.split()) > 15
        or any(word in query.lower() for word in complex_words)
    )

    if is_complex:
        model = "gemini-3.6-flash"
    else:
        model = "gemini-3.1-flash-lite"

    print("Selected model:", model)

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text
TEST_QUESTIONS = [
    # HR policy questions
    ("How many casual leave days are provided annually?", True),
    ("How many sick leave days do employees receive?", True),
    ("How many days in advance should casual leave be requested?", True),
    ("Can employees take half-day sick leave?", True),
    ("How many casual leave days can be carried forward?", True),
    ("What happens to unused sick leave?", True),

    # IT policy questions
    ("What is the minimum password length?", True),
    ("Is multi-factor authentication mandatory?", True),
    ("What should employees do before installing software?", True),
    ("How should employees access internal resources remotely?", True),
    ("How quickly should security incidents be reported?", True),
    ("Where should employees store important work files?", True),

    # Unanswerable questions
    ("What is the annual performance bonus?", False),
    ("What are the cafeteria operating hours?", False),
    ("How much travel reimbursement do employees receive?", False),
    ("Who should employees contact to report security incidents?", True),
    ("Where should sensitive files be stored?", True),
    ("Does the IT policy specify a maximum password length?", False),
    ("What is the penalty for installing software without IT approval?", False),
    ("How many days can employees work remotely each month?", False),
]

if __name__ == "__main__":

    print("\n========== NEW DAY 16 TEST QUESTIONS ==========")

    for query, expected in TEST_QUESTIONS[15:]:

        print("\nQuestion:", query)

        result = answer(query)

        print("\nGenerated Answer:")
        print(result)

        print("\nExpected Answerable:", expected)
        print("-" * 50)