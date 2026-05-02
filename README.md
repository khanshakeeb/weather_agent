# weather-agent

A LangChain agent project.

## Setup

```bash
uv sync
uv pip install -e .
```

## Run

```bash
uv run weather-agent
```

 # Run all tests                                                                                               
 ` uv run pytest`                                                                                                                                
                                                                                                                                               
  # Run only the API integration tests                                                                                                         
  `uv run pytest tests/test_api.py -v`                                                                                                           
                                                                                                                                               
  # Run a specific test class
  `uv run pytest tests/test_api.py::TestChat -v`                                                                                                 
                                                            
  # Run a single test
  `uv run pytest tests/test_api.py::TestChat::test_returns_200_with_response -v`
                                                                                                                                               
  The -v flag gives verbose output (shows each test name with pass/fail). Without it you just get a summary line.    