## jira-assistent

End-to-end project with AI agent (LangGraph + LangChain), FastAPI backend, and Streamlit frontend.

### 1) Setup

Run these from the project root:

```bash
python3.11 -m venv virtual_env
source virtual_env/bin/activate

pip install -r requirements.txt
```

Set your environment variables in `.env` at project root (and/or in `jira_assistent/ai/agents/jira_assistent_agent/.env`):

```env
OPENAI_API_KEY=your_api_key_here
LANGCHAIN_TRACING_V2=false
```

### 2) AI Agent

Minimal graph calling the LLM.

Run quick test:

```bash
python -c "from jira_assistent.ai.agents.jira_assistent_agent.agent import main; print(main('Hello'))"
```

### 3) Backend

Start FastAPI with autoreload:

```bash
uvicorn jira_assistent.backend.main:app --reload
```

API endpoint:

- POST `http://127.0.0.1:8000/invoke`

Example:

```bash
curl -X POST http://127.0.0.1:8000/invoke \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello"}'
```

### 4) Frontend

Run Streamlit app:

```bash
streamlit run jira_assistent/frontend/app.py
```

Open `http://localhost:8501`.

### 5) Notes

- Uses absolute imports (e.g., `from jira_assistent.ai...`).
- Single virtual environment for all components.
- Keep `.env` values set for the OpenAI call to succeed.


