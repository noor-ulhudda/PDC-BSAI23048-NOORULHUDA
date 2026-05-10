from fastapi import FastAPI, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware  # Changed this line
import httpx
import pybreaker


ID = "bsai23048" 

app = FastAPI()

# REQUIRED: Custom Header Middleware
class StudentIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Student-ID"] = ID
        return response

app.add_middleware(StudentIDMiddleware)

# Circuit Breaker: Open after 3 failures in 30 sec
llm_breaker = pybreaker.CircuitBreaker(
    fail_max=3, 
    reset_timeout=30,
    name="LLM_CircuitBreaker"
)

# Fallback response when LLM is down
FALLBACK_DATA = {
    "answer": "AI service unavailable.",
    "fallback": True
}

@llm_breaker
async def call_llm(prompt: str) -> dict:
    """Makes LLM API call with timeout"""
    async with httpx.AsyncClient(timeout=5.0) as client:
        # Using httpbin to simulate delay/failure
        response = await client.post(
            "https://httpbin.org/delay/2",  # 2 second delay
            json={"prompt": prompt}
        )
        response.raise_for_status()
        return {"answer": f"AI response for: {prompt}", "mock": True}

@app.post("/ask-llm")
async def ask_llm_endpoint(prompt: str):
    try:
        result = await call_llm(prompt)
        return {"status": "success", "data": result}
    except pybreaker.CircuitBreakerError:
        # Circuit is OPEN - serve fallback immediately
        return {
            "status": "fallback",
            "reason": "LLM circuit breaker OPEN",
            "data": FALLBACK_DATA
        }
    except Exception as e:
        # Other errors count toward circuit breaker
        raise HTTPException(status_code=503, detail=f"LLM Error: {str(e)}")

@app.get("/health")
async def health():
    return {"status": "alive", "circuit_state": llm_breaker.state}

@app.get("/")
async def root():
    return {"message": "StudySync API", "student_id": ID}