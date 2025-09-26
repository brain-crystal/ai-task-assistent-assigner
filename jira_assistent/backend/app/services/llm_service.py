from jira_assistent.ai.agents.jira_assistent_agent.agent import main as agent_main


def invoke_agent(message: str) -> str:
    return agent_main(message)


