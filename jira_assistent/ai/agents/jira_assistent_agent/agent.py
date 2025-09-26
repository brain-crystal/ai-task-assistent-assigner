from __future__ import annotations

from typing import Any, Dict, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph


# Ensure environment variables are loaded from .env files
load_dotenv()  # project root .env

class State(TypedDict):
    query: str
    response: str

def _call_llm(state: State) -> Dict[str, Any]:
    prompt = f"""Graph node that calls the LLM with the provided query.
    the query is = {state['query']}
    give answer for the query in 20 words
    Expected state format: {{"query": str}}
    Returns: {{"response": str}}
    """
    llm = ChatOpenAI(model="gpt-5-nano")
    result = llm.invoke(prompt)
    content = getattr(result, "content", "")
    return {"response": content}


def _build_graph():
    graph = StateGraph(State)
    graph.add_node("llm", _call_llm)
    graph.set_entry_point("llm")
    graph.set_finish_point("llm")
    return graph.compile()


_compiled_graph = _build_graph()


def main(message: str) -> str:
    """Execute the minimal graph and return the model's response text."""
    result = _compiled_graph.invoke({"query": message})
    print(result)
    return str(result.get("response", ""))

if __name__ == "__main__":
    main("What qualifications are required for the task of deployment pipeline?")


