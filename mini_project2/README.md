# Tool-Using Helpdesk Agent with Evals and Tracing

An AI-powered IT Helpdesk Agent built using **Python, Gemini, Model Context Protocol (MCP), ChromaDB, and Streamlit**.

The agent can search knowledge-base documents, retrieve ticket information, and create helpdesk tickets with human approval. It also includes conversation memory, security filters, automated tests, execution tracing, and a monitoring dashboard.

## 1. Project Objective

To develop a tool-using AI agent that can handle IT helpdesk requests by connecting to external tools through MCP.

The project focuses on:

- MCP-based tool integration.
- Gemini-powered agent execution.
- Conversation memory.
- Human approval for write operations.
- Input and output security.
- Automated testing and evaluation.
- Execution tracing and monitoring.
- Token usage and estimated API cost tracking.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Gemini 3.5 Flash-Lite | AI model |
| MCP | Communication between agent and tools |
| FastMCP | MCP server implementation |
| ChromaDB | Conversation memory storage |
| Sentence Transformers | Text embeddings |
| Streamlit | Monitoring dashboard |
| Pytest | Automated testing |
| JSONL | Evaluation dataset and execution logs |
| GitHub Actions | Automated CI testing |
| uv | Python dependency management |

## 3. System Architecture

The project follows a client-server architecture.

### Execution Flow

1. The user enters a helpdesk request.
2. The agent checks the input using security filters.
3. The agent connects to the MCP server using Streamable HTTP and bearer-token authentication.
4. Available MCP tools are discovered dynamically.
5. Conversation memory retrieves relevant previous context.
6. Gemini selects the appropriate tool.
7. Read operations execute directly.
8. Write operations require human approval.
9. Tool results are filtered before being passed back to the model.
10. The agent generates the final response.
11. Execution details are recorded in `trajectory.log`.

### Available MCP Tools

| Tool | Description |
|---|---|
| `search_kb` | Searches the knowledge base for relevant information. |
| `get_ticket` | Retrieves ticket status and details. |
| `create_ticket` | Creates a helpdesk ticket after approval. |

## 4. Project Structure

```text
ai-project-skeleton/
│
├── .github/
│   └── workflows/
│       └── evals.yaml
│
├── data/
│   └── policies/
│
├── evals/
│   ├── cases.jsonl
│   ├── eval_runner.py
│   └── eval_results.csv
│
├── outputs/
│   └── cache_stats.json
│
├── tests/
│
├── tests_mcp/
│   ├── test_agent_tasks.py
│   ├── test_mcp_agent.py
│   └── test_red_team.py
│
├── dashboard.py
├── helpdesk_agent.py
├── helpdesk_server.py
├── mcp_agent.py
├── mcp_client.py
├── memory.py
├── security.py
├── trajectory.log
├── pyproject.toml
├── uv.lock
├── .env.example
└── README.md
```

Generated files and local databases may not be included in the GitHub repository.

## 5. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- uv package manager
- Gemini API key

### Step 1: Clone the Repository

```bash
git clone <your-github-repository-url>
```

Move into the project directory:

```bash
cd ai-project-skeleton
```

### Step 2: Install Dependencies

```bash
uv sync --locked --dev
```

### Step 3: Configure Environment Variables

Create a `.env` file in the project root.

Add the required environment variables:

```env
AI_API_KEY=your_gemini_api_key
MCP_AUTH_TOKEN=your_mcp_auth_token
```

Use the environment variable names expected by the application.

**Important:** Never upload your actual `.env` file or API keys to GitHub.

## 6. Running the Project

The MCP server and agent run in separate terminals.

### Terminal 1: Start the MCP Server

```bash
uv run python helpdesk_server.py
```

The server exposes the MCP endpoint:

```text
http://127.0.0.1:8000/mcp
```

### Terminal 2: Start the Gemini Agent

```bash
uv run python mcp_agent.py
```

Enter a helpdesk request when prompted.

Example:

```text
Check the status of ticket T-101
```

The agent connects to the MCP server, discovers the available tools, executes the required operation, and displays the response.

### Example Requests

```text
Check the status of ticket T-101
```

```text
What is the casual leave policy?
```

```text
Create a ticket for my VPN connection issue
```

Ticket creation requires human approval.

## 7. Conversation Memory

The project uses ChromaDB and Sentence Transformers for conversation memory.

The memory implementation supports:

- Storing previous user and assistant conversations.
- Maintaining recent conversation history.
- Summarising older conversations.
- Retrieving relevant previous conversations using semantic search.

The default recent-history limit is four turns.

## 8. Security Features

The project includes several security controls:

- Bearer-token authentication for MCP communication.
- Input validation and suspicious-request filtering.
- Human approval for write operations.
- Permission checks for sensitive operations.
- Password and API-key redaction.
- Protection against instructions embedded in untrusted tool outputs.
- Environment variables for secret management.

## 9. Automated Testing

The project uses Pytest for automated functional and security testing.

### Run Tests

```bash
uv run pytest -v tests tests_mcp
```

### Test Coverage

- Ticket status checking.
- Missing and invalid ticket handling.
- Ticket creation.
- Approval and denial.
- Password reset permissions.
- Unknown tool rejection.
- Malicious input detection.
- Empty and oversized input validation.
- Sensitive information redaction.
- Blocked-request handling.
- Execution logging.

### Latest Test Result

**47 passed, 0 failed.**

The separate evaluation dataset contains 12 scenarios covering ticket operations, knowledge-base retrieval, approval handling, prompt injection, out-of-scope requests, and conversation memory.

Current evaluation runner status:

| Metric | Result |
|---|---:|
| Total cases | 12 |
| Passed | 5 |
| Failed | 0 |
| Not run | 7 |
| Completion | 41.7% |

The remaining evaluation scenarios are still under development.

## 10. Evaluation Dataset

Evaluation scenarios are maintained in:

```text
evals/cases.jsonl
```

Run the evaluation runner:

```bash
uv run python evals/eval_runner.py
```

Results are saved to:

```text
evals/eval_results.csv
```

The evaluation runner currently executes five deterministic checks. The remaining cases are marked `NOT_RUN` until their evaluation logic is implemented.

## 11. Tracing and Observability

The agent records execution events in:

```text
trajectory.log
```

The tracing system records:

- Task start and completion.
- Blocked requests.
- Memory retrieval.
- Gemini generation latency.
- MCP tool execution.
- Human approval decisions.
- Token usage.
- Total execution latency.

Each task is assigned a unique run ID.

## 12. Streamlit Monitoring Dashboard

The project includes a Streamlit dashboard for monitoring agent execution and evaluation results.

### Start the Dashboard

```bash
uv run streamlit run dashboard.py
```

### Dashboard Features

- Evaluation results and completion percentage.
- Agent execution logs.
- Tool usage statistics.
- Approval and blocked-event monitoring.
- Average execution latency.
- P95 latency.
- Input and output token usage.
- Estimated API cost.
- Knowledge-base cache statistics.

The dashboard reads information from `trajectory.log`, `evals/eval_results.csv`, and `outputs/cache_stats.json`.

## 13. Caching and Cost Optimisation

The project includes a knowledge-base result cache.

Features:

- In-memory result caching.
- 10-minute cache expiration.
- Cache hit and miss tracking.
- Persistent cache statistics.

Statistics are stored in:

```text
outputs/cache_stats.json
```

Gemini token usage is also recorded, and the dashboard calculates an estimated API cost using configured model pricing.

Prompt caching was investigated, but measurable improvements were not established during the experiment.

## 14. GitHub Actions

A GitHub Actions workflow is available at:

```text
.github/workflows/evals.yaml
```

It automates:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Evaluation dataset validation.
5. Automated pytest execution.
6. Local evaluation runner execution.

## 15. Current Limitations

- The ticket database uses mock data.
- Write-operation approval is handled through terminal input.
- Only five of the twelve evaluation scenarios are currently executed by the evaluation runner.
- Full LLM-based evaluation is not yet complete.
- Evaluation threshold enforcement in CI is not yet implemented.
- More performance experiments are needed to establish representative latency and cost measurements.
- Prompt caching has not produced measurable improvements.

## 16. Future Improvements

- Complete all twelve evaluation scenarios.
- Add LLM-based evaluation for agent responses.
- Implement evaluation thresholds in GitHub Actions.
- Improve prompt-injection protection.
- Expand conversation-memory testing.
- Perform additional latency and caching experiments.
- Improve dashboard reporting.

## 17. Conclusion

This project demonstrates the development of a tool-using AI helpdesk agent using Gemini and the Model Context Protocol.

It integrates dynamic tool discovery, conversation memory, human approval, security controls, automated testing, structured tracing, knowledge-base caching, and a Streamlit monitoring dashboard.

The project currently has **47 passing automated tests** and a separate twelve-scenario evaluation dataset that is still being completed.

It provided practical experience in building AI agents, integrating external tools, managing conversation context, implementing security mechanisms, and monitoring AI application performance.
