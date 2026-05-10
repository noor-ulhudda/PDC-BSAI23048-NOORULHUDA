from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware
import httpx
import time

YOUR_STUDENT_ID = "BSAI23048"

app = FastAPI()

class StudentIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Student-ID"] = YOUR_STUDENT_ID
        return response

app.add_middleware(StudentIDMiddleware)

@app.post("/ask-llm-broken")
async def ask_llm_broken(prompt: str):
    """BROKEN: This will hang for 60 seconds if LLM is down"""
    # Simulates a synchronous blocking call
    time.sleep(5)  # Simulates 5 second timeout (instead of 60)
    return {"answer": f"Response for: {prompt}"}

@app.get("/")
async def root():
    return {"message": "BROKEN Version - No Circuit Breaker"}