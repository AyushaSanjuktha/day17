import streamlit as st
import pandas as pd
import json
import os
from collections import Counter

st.set_page_config(
    page_title="Agent Evaluation Dashboard",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Tool-Using Agent Dashboard")
st.write("Evaluation, caching and execution monitoring")

# Evaluation results
file_path = "evals/eval_results.csv"

if os.path.exists(file_path):
    df = pd.read_csv(file_path)

    total = len(df)
    passed = (df["status"] == "PASS").sum()
    not_run = (df["status"] == "NOT_RUN").sum()
    failed = (df["status"] == "FAIL").sum()

    executed = passed + failed
    success_rate = (passed / executed * 100) if executed else 0
    completion = (executed / total * 100) if total else 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Cases", total)
    col2.metric("Passed", passed)
    col3.metric("Success Rate", f"{success_rate:.1f}%")
    col4.metric("Completion", f"{completion:.1f}%")

    st.subheader("Evaluation Results")
    st.dataframe(df, use_container_width=True)

    st.subheader("Evaluation Status")
    st.bar_chart(df["status"].value_counts())
else:
    st.warning("Evaluation results file not found.")

# Trajectory logs
st.subheader("Agent Execution Logs")

if os.path.exists("trajectory.log"):
    events = []

    with open("trajectory.log", "r", encoding="utf-8") as file:
        for line in file:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    if events:
        event_counts = Counter(
            event.get("event", "unknown") for event in events
        )

        st.write("Recorded Events")
        st.bar_chart(pd.Series(event_counts))

        st.write("Recent Events")
        st.json(events[-5:])
    else:
        st.info("No valid trajectory events found.")
else:
    st.info("Trajectory log not found.")

# Cache metrics

# Agent Latency
st.subheader("Agent Latency")

latencies = []

if os.path.exists("trajectory.log"):
    with open("trajectory.log", "r", encoding="utf-8") as file:
        for line in file:
            try:
                event = json.loads(line)

                if event.get("event") == "task_completed":
                    latency = event.get("details", {}).get(
                        "latency_seconds"
                    )

                    if latency is not None:
                        latencies.append(latency)

            except json.JSONDecodeError:
                continue

if latencies:
    average_latency = sum(latencies) / len(latencies)
    p95_latency = pd.Series(latencies).quantile(0.95)

    col1, col2, col3 = st.columns(3)

    col1.metric("Recorded Executions", len(latencies))
    col2.metric("Average Latency", f"{average_latency:.2f} sec")
    col3.metric("P95 Latency", f"{p95_latency:.2f} sec")
else:
    st.info("No latency data available yet.")

st.subheader("API Usage")

prompt_tokens = 0
output_tokens = 0
total_tokens = 0

if os.path.exists("trajectory.log"):
    with open("trajectory.log", "r", encoding="utf-8") as file:
        for line in file:
            try:
                event = json.loads(line)

                if event.get("event") == "token_usage":
                    details = event.get("details", {})
                    prompt_tokens += details.get("prompt_tokens", 0)
                    output_tokens += details.get("output_tokens", 0)
                    total_tokens += details.get("total_tokens", 0)

            except json.JSONDecodeError:
                continue

col1, col2, col3 = st.columns(3)
col1.metric("Input Tokens", prompt_tokens)
col2.metric("Output Tokens", output_tokens)
col3.metric("Total Tokens", total_tokens)

# Gemini 3.5 Flash-Lite paid-tier pricing (USD per 1M tokens)
INPUT_PRICE = 0.30
OUTPUT_PRICE = 2.50

estimated_cost = (
    (prompt_tokens / 1_000_000) * INPUT_PRICE
    + (output_tokens / 1_000_000) * OUTPUT_PRICE
)

st.metric("Estimated API Cost (USD)", f"${estimated_cost:.8f}")

st.caption(
    "Estimated using Gemini 3.5 Flash-Lite paid-tier pricing. "
    "Actual billing may differ. Free-tier usage within its limits is free."
)

# Cost and latency
st.subheader("Knowledge Base Cache")

cache_file = "outputs/cache_stats.json"

if os.path.exists(cache_file):
    with open(cache_file, "r") as file:
        cache = json.load(file)

    col1, col2, col3 = st.columns(3)

    col1.metric("Cache Hits", cache["hits"])
    col2.metric("Cache Misses", cache["misses"])
    col3.metric("Cache Hit Rate", f"{cache['hit_rate']}%")

    st.write("Total Cache Requests:", cache["total_requests"])
else:
    st.info("No cache statistics available yet.")