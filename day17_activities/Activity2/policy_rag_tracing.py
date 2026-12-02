import time

from langfuse import get_client

from ai_project_skeleton import policy_rag as rag


langfuse = get_client()


def answer_with_tracing(query):

    with langfuse.start_as_current_observation(
        name="policy-rag-request",
        as_type="span",
        input={"question": query}
    ) as trace:

        # 1. Retrieval
        with langfuse.start_as_current_observation(
            name="retrieval",
            as_type="retriever",
            input={"query": query}
        ) as retrieval:

            # 2. Query embedding
            with langfuse.start_as_current_observation(
                name="query-embedding",
                as_type="embedding",
                model="gemini-embedding-001"
            ) as embedding:

                query_vector = rag.embed([query])[0]
                embedding.update(output="Query embedding completed")

            # 3. Vector search
            with langfuse.start_as_current_observation(
                name="vector-search",
                as_type="span"
            ) as search:

                results = rag.collection.query(
                    query_embeddings=[query_vector],
                    n_results=rag.TOP_K,
                    include=[
                        "documents",
                        "metadatas",
                        "distances"
                    ]
                )

                search.update(
                    output={"retrieved_chunks": len(results["ids"][0])}
                )

            retrieved = []

            for i in range(len(results["ids"][0])):
                distance = results["distances"][0][i]

                retrieved.append({
                    "chunk_id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1 - distance
                })

            retrieval.update(
                output={"chunks": [item["chunk_id"] for item in retrieved]}
            )

        # 4. Check retrieval score
        if not retrieved or retrieved[0]["score"] < rag.SCORE_THRESHOLD:

            answer = "I don't know based on the provided policies."
            trace.update(output=answer)
            return answer

        # 5. Prepare context
        context = ""

        for item in retrieved:
            context += (
                f'\nChunk ID: {item["chunk_id"]}\n'
                f'Source: {item["metadata"]["source"]}\n'
                f'Section: {item["metadata"]["section"]}\n'
                f'Content: {item["text"]}\n'
            )

        prompt = f"""
You are an HR and IT Policy Assistant.

Answer using ONLY the policy context below.
Include relevant chunk IDs as citations.
Do not invent policy rules.

Policy Context:
{context}

User Question:
{query}

Answer:
"""

        # 6. Gemini generation
        with langfuse.start_as_current_observation(
            name="llm-generate",
            as_type="generation",
            model="gemini-3.5-flash-lite",
            input=prompt
        ) as generation:

            response = rag.client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            answer = response.text

            usage = response.usage_metadata

            if usage:
                token_usage = {
                    "input": usage.prompt_token_count or 0,
                    "output": usage.candidates_token_count or 0
                }

                generation.update(
                    output=answer,
                    usage_details=token_usage
                )
            else:
                generation.update(output=answer)

        trace.update(output=answer)

        return answer


if __name__ == "__main__":

    question = "How should employees access internal resources remotely?"

    print("\nQuestion:", question)

    answer = answer_with_tracing(question)

    print("\nAnswer:")
    print(answer)

    langfuse.flush()

    print("\nTrace sent to Langfuse!")