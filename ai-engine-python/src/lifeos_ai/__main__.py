"""Run the service with python -m lifeos_ai."""

import os

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "lifeos_ai.main:app",
        host=os.getenv("AI_SERVICE_HOST", "127.0.0.1"),
        port=int(os.getenv("AI_SERVICE_PORT", "8000")),
        reload=os.getenv("LIFEOS_ENVIRONMENT", "development") == "development",
    )
