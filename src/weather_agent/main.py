# src/weather_agent/main.py
import uvicorn


def main():
    uvicorn.run(
        "weather_agent.api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,    # auto-restart on code changes (like nodemon)
    )


if __name__ == "__main__":
    main()