from google import genai
from google.genai import types
from pathlib import Path
from dotenv import load_dotenv
import time

load_dotenv()

client = genai.Client()
model = "gemini-3.6-flash"

files = [
    "data/policies/hr_leave_policy.md",
    "data/policies/it_policy.md",
    "data/policies/demo_reference.md",
    "data/policies/technical_security_reference.md",
    "data/policies/secure_operations_reference.md"
]

static_content = ""

for file in files:
    static_content += Path(file).read_text() + "\n\n"

print("Creating cache...")

cache = client.caches.create(
    model=model,
    config=types.CreateCachedContentConfig(
        contents=static_content,
        display_name="policy-rag-cache",
        ttl="3600s"
    )
)

print("Cache created:", cache.name)
print("Cached tokens:", cache.usage_metadata.total_token_count)

questions = [
    "What are the main password security guidelines?",
    "How should employees report security incidents?"
]

for i, question in enumerate(questions, 1):

    start = time.perf_counter()

    response = client.models.generate_content(
        model=model,
        contents="Question: " + question,
        config=types.GenerateContentConfig(
            cached_content=cache.name
        )
    )

    latency = time.perf_counter() - start
    usage = response.usage_metadata

    cached_tokens = getattr(
        usage, "cached_content_token_count", 0
    ) or 0

    print("\nRequest:", i)
    print("Question:", question)
    print("Answer:", response.text)
    print("Latency:", round(latency, 3), "seconds")
    print("Input tokens:", usage.prompt_token_count)
    print("Cached tokens:", cached_tokens)
    print("Total tokens:", usage.total_token_count)

print("\nExperiment completed.")