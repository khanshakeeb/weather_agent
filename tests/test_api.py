"""
FastAPI integration tests for the Weather Agent API.

Strategy:
- Use FastAPI's TestClient for all endpoint tests (in-process, no server needed).
- Mock the LLM agent so tests never hit OpenAI.
- The search tool tests call the real Open-Meteo API (free, no key).
"""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from weather_agent.api.server import app
from weather_agent.tools.search_tool import search


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def client():
    """TestClient with a fresh app instance."""
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def mock_agent():
    """Patch the agent in the route module so no OpenAI calls are made."""
    fake_agent = MagicMock()
    with patch("weather_agent.api.routes.agent.agent", fake_agent):
        yield fake_agent


def _agent_reply(text: str) -> dict:
    """Build a minimal agent result dict the route handler expects."""
    return {"messages": [AIMessage(content=text)]}


# ---------------------------------------------------------------------------
# Health endpoint
# ---------------------------------------------------------------------------

class TestHealth:
    def test_returns_200(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_response_body(self, client):
        response = client.get("/health")
        assert response.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# POST /agent/chat – happy path
# ---------------------------------------------------------------------------

class TestChat:
    def test_returns_200_with_response(self, client, mock_agent):
        mock_agent.invoke.return_value = _agent_reply("It is sunny in London.")

        response = client.post("/agent/chat", json={"message": "What is the weather in London?"})

        assert response.status_code == 200
        assert response.json() == {"response": "It is sunny in London."}

    def test_agent_receives_correct_message(self, client, mock_agent):
        mock_agent.invoke.return_value = _agent_reply("Rainy in Tokyo.")

        client.post("/agent/chat", json={"message": "Tokyo weather?"})

        call_args = mock_agent.invoke.call_args[0][0]
        assert call_args["messages"][0]["role"] == "user"
        assert call_args["messages"][0]["content"] == "Tokyo weather?"

    def test_empty_message_is_accepted(self, client, mock_agent):
        mock_agent.invoke.return_value = _agent_reply("Please provide a location.")

        response = client.post("/agent/chat", json={"message": ""})

        assert response.status_code == 200

    def test_missing_message_field_returns_422(self, client):
        response = client.post("/agent/chat", json={})
        assert response.status_code == 422

    def test_wrong_content_type_returns_422(self, client):
        response = client.post("/agent/chat", data="not json")
        assert response.status_code == 422

    def test_agent_exception_returns_500(self, client, mock_agent):
        mock_agent.invoke.side_effect = RuntimeError("LLM timeout")

        response = client.post("/agent/chat", json={"message": "Weather?"})

        assert response.status_code == 500
        assert "LLM timeout" in response.json()["detail"]


# ---------------------------------------------------------------------------
# search tool – real Open-Meteo API calls
# ---------------------------------------------------------------------------

class TestSearchTool:
    def test_known_city_returns_weather_data(self):
        result = search.invoke("London")

        assert "London" in result
        assert "Temperature" in result
        assert "°C" in result

    def test_forecast_section_present(self):
        result = search.invoke("Paris")

        assert "3-day forecast" in result

    def test_unknown_location_returns_error_message(self):
        result = search.invoke("xyznonexistentplace12345")

        assert "not found" in result.lower()

    def test_city_with_country_resolves(self):
        result = search.invoke("Sydney, Australia")

        assert "Sydney" in result
        assert "°C" in result
