from weather_agent.agents.my_agent import build_agent


def test_agent_builds():
    agent = build_agent()
    assert agent is not None
