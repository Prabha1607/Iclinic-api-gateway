import os
import httpx
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from config import settings

app = FastAPI()

AUTH_SERVICE = settings.AUTH_SERVICE
MAIN_SERVICE = settings.MAIN_SERVICE

AUTH_PREFIXES = ["/api/v1/auth/", "/api/v1/users/"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["x-transcript", "x-response-text"],
)

def resolve_service(path: str) -> str:
    return AUTH_SERVICE if any(path.startswith(p) for p in AUTH_PREFIXES) else MAIN_SERVICE

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def gateway(path: str, request: Request):
    target = resolve_service(f"/{path}")
    url = f"{target}/{path}"

    if request.query_params:
        url += f"?{request.query_params}"

    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    async with httpx.AsyncClient() as client:
        response = await client.request(
            method=request.method,
            url=url,
            headers=headers,
            content=body,
            cookies=request.cookies,
        )

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=dict(response.headers),
        media_type=response.headers.get("content-type"),
    )



if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)

