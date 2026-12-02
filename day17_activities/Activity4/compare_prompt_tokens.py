from ai_project_skeleton.policy_rag import retrieve as original_retrieve
from ai_project_skeleton.policy_rag_optimized import retrieve as optimized_retrieve
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

query = "How many casual leave days are provided annually?"


def create_prompt(results, question):
    context = ""

    for item in results:
        context += (
            f'\nChunk ID: {item["chunk_id"]}\n'
            f'Source: {item["metadata"]["source"]}\n'
            f'Section: {item["metadata"]["section"]}\n'
            f'Content: {item["text"]}\n'
        )

    return f"""
You are an HR and IT Policy Assistant.
Answer using only the policy context.
Do not use outside knowledge or invent rules.
Include the relevant chunk ID as a citation.
If the answer is unavailable, say:
"I don't know based on the provided policies."

Policy Context:
{context}

Question:
{question}

Answer:
"""


original_prompt = create_prompt(original_retrieve(query, top_k=3), query)
optimized_prompt = create_prompt(optimized_retrieve(query, top_k=2), query)

original_count = client.models.count_tokens(
    model="gemini-3.1-flash-lite",
    contents=original_prompt
)

optimized_count = client.models.count_tokens(
    model="gemini-3.1-flash-lite",
    contents=optimized_prompt
)

print("Original prompt tokens:", original_count.total_tokens)
print("Optimized prompt tokens:", optimized_count.total_tokens)

saved = original_count.total_tokens - optimized_count.total_tokens

print("Tokens saved:", saved)

if original_count.total_tokens:
    percentage = saved / original_count.total_tokens * 100
    print(f"Reduction: {percentage:.2f}%")