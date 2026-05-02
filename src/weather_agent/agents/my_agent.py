# src/weather_agent/agents/my_agent.py
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from weather_agent.config import settings
from weather_agent.tools.search_tool import search


def build_agent():
    llm = ChatOpenAI(
        model=settings.model_name,
        temperature=settings.temperature,
        api_key=settings.openai_api_key,
    )
    tools = [search]
    return create_agent(llm, tools)