from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from datetime import datetime, UTC
import json

app = FastAPI()


@app.post("/invocations")
async def invoke(request: Request):
    body = await request.body()
    try:
        data = json.loads(body)
    except Exception:
        data = {}

    if isinstance(data, dict) and "input" in data:
        prompt = data["input"].get("prompt", str(data))
    elif isinstance(data, dict) and "prompt" in data:
        prompt = data["prompt"]
    else:
        prompt = str(data)

    return JSONResponse(content={
        "output": {
            "message": f"Hello from AgentCore Runtime! You said: {prompt}",
            "timestamp": datetime.now(UTC).isoformat(),
        }
    })


@app.get("/ping")
async def ping():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
