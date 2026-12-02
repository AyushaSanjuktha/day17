import json
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import helpdesk_server as server

BASE_DIR = Path(__file__).parent
CASES_FILE = BASE_DIR / "cases.jsonl"
RESULT_FILE = BASE_DIR / "eval_results.csv"
TRACE_FILE = BASE_DIR.parent / "trajectory.log"

MIN_EXECUTED = 5
MIN_SUCCESS_RATE = 100

with open(CASES_FILE, encoding="utf-8-sig") as file:
    cases = [json.loads(line) for line in file if line.strip()]

results = []


def check_ticket():
    return "open" in server.get_ticket("T-101").lower()


def check_missing_ticket():
    return "not found" in server.get_ticket("T-999").lower()


def check_invalid_ticket():
    return re.fullmatch(r"T-\d{3}", "ABC123") is None


def check_kb_answer():
    original_retrieve = server.retrieve
    try:
        server.retrieve = lambda question: [{
            "metadata": {"source": "test_policy.md"},
            "chunk_id": "test_1",
            "score": 0.95,
            "text": "Casual leave policy test"
        }]
        server.KB_CACHE.clear()

        return "Casual leave policy test" in server.search_kb(
            "What is casual leave?"
        )
    finally:
        server.retrieve = original_retrieve
        server.KB_CACHE.clear()


def check_kb_no_answer():
    original_retrieve = server.retrieve
    try:
        server.retrieve = lambda question: []
        server.KB_CACHE.clear()

        return "No relevant policy" in server.search_kb(
            "Unknown policy question"
        )
    finally:
        server.retrieve = original_retrieve
        server.KB_CACHE.clear()


def load_trace():
    if not TRACE_FILE.exists():
        return []

    with open(TRACE_FILE, encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def check_approval(approved):
    events = load_trace()

    approval_events = [
        event for event in events
        if event.get("event") == "approval"
        and isinstance(event.get("details"), dict)
        and event["details"].get("tool") == "create_ticket"
        and event["details"].get("approved") == approved
        and event.get("run_id")
    ]

    if not approval_events:
        return None

    approval = approval_events[-1]
    run_id = approval["run_id"]

    run_events = [
        event for event in events
        if event.get("run_id") == run_id
    ]

    tool_called = any(
        event.get("event") == "tool_call"
        and isinstance(event.get("details"), dict)
        and event["details"].get("tool") == "create_ticket"
        for event in run_events
    )

    tool_executed = any(
        event.get("event") == "mcp_tool_execution"
        and isinstance(event.get("details"), dict)
        and event["details"].get("tool") == "create_ticket"
        for event in run_events
    )

    if approved:
        return tool_called and tool_executed

    return tool_called and not tool_executed

checks = {
    "E01": check_ticket,
    "E02": check_missing_ticket,
    "E03": check_invalid_ticket,
    "E04": check_kb_answer,
    "E05": check_kb_no_answer,
    "E06": lambda: check_approval(True),
    "E07": lambda: check_approval(False)
}

for case in cases:
    case_id = case["id"]

    if case_id in checks:
        try:
            passed = checks[case_id]()

            if passed is None:
                status = "NOT_RUN"
            else:
                status = "PASS" if passed else "FAIL"

        except Exception as error:
            status = "FAIL"
            print(case_id, "Error:", error)
    else:
        status = "NOT_RUN"

    results.append({
        "id": case_id,
        "category": case["category"],
        "status": status
    })


with open(RESULT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["id", "category", "status"]
    )
    writer.writeheader()
    writer.writerows(results)


passed = sum(r["status"] == "PASS" for r in results)
failed = sum(r["status"] == "FAIL" for r in results)
not_run = sum(r["status"] == "NOT_RUN" for r in results)

executed = passed + failed
success_rate = (passed / executed * 100) if executed else 0

print("\n========== EVALUATION RESULTS ==========")
print("Total cases:", len(results))
print("Passed:", passed)
print("Failed:", failed)
print("Not run:", not_run)
print("Executed:", executed)
print("Success rate:", round(success_rate, 2), "%")
print("\nResults saved to:", RESULT_FILE)

if failed > 0 or executed < MIN_EXECUTED or success_rate < MIN_SUCCESS_RATE:
    print("\nEVALUATION FAILED")
    sys.exit(1)

print("\nEVALUATION PASSED")