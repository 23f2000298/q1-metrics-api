import time
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

ALLOWED_ORIGIN = "https://dash-zdw70r.example.com"
EMAIL = "23f2000298@ds.study.iitm.ac.in"

app = FastAPI()


# ---------- Middleware 1: Request ID + Process Time (runs on every response) ----------
class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        response.headers["X-Request-ID"] = str(uuid.uuid4())
        response.headers["X-Process-Time"] = f"{time.time() - start:.6f}"
        return response


app.add_middleware(TimingMiddleware)


# ---------- Middleware 2: Strict single-origin CORS ----------
@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    origin = request.headers.get("origin")

    # Handle preflight requests directly
    if request.method == "OPTIONS":
        headers = {}
        if origin == ALLOWED_ORIGIN:
            headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
            headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            headers["Access-Control-Allow-Headers"] = "*"
        return JSONResponse(content={}, headers=headers)

    response = await call_next(request)
    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
    return response


# ---------- Main endpoint ----------
@app.get("/stats")
async def stats(values: str):
    nums = [int(x.strip()) for x in values.split(",") if x.strip() != ""]

    if not nums:
        return JSONResponse(status_code=400, content={"error": "no values provided"})

    return {
        "email": EMAIL,
        "count": len(nums),
        "sum": sum(nums),
        "min": min(nums),
        "max": max(nums),
        "mean": sum(nums) / len(nums),
    }


@app.get("/")
async def root():
    return {"status": "ok", "try": "/stats?values=1,2,3,4,5"}
