import os
from typing import Literal, Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

SVU_API_URL = os.getenv(
    "SVU_API_URL",
    "https://web-production-45d6482b.up.railway.app",
).rstrip("/")

SVNU_API_URL = os.getenv(
    "SVNU_API_URL",
    "https://svnu-semantic-search-api-production.up.railway.app",
).rstrip("/")

REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "120"))

app = FastAPI(
    title="Unified University Search API",
    description=(
        "A single API gateway for searching student activities at "
        "South Valley University (SVU) and South Valley National University (SVNU)."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SVURequest(BaseModel):
    question: str = Field(..., min_length=1, description="Search question")
    top_k: int = Field(5, ge=1, le=50)


class SVNURequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    mode: Literal["hybrid", "keyword", "vector", "all"] = "hybrid"
    top_k: int = Field(5, ge=1, le=50)
    candidate_k: int = Field(20, ge=1, le=200)
    rrf_k: int = Field(60, ge=1)


class UnifiedRequest(BaseModel):
    university: Literal["svu", "svnu"] = Field(
        ..., description="'svu' for the government university or 'svnu' for the national university"
    )
    question: Optional[str] = Field(
        None, description="Required for SVU searches"
    )
    query: Optional[str] = Field(
        None, description="Required for SVNU searches"
    )
    mode: Literal["hybrid", "keyword", "vector", "all"] = "hybrid"
    top_k: int = Field(5, ge=1, le=50)
    candidate_k: int = Field(20, ge=1, le=200)
    rrf_k: int = Field(60, ge=1)


async def forward_search(url: str, payload: dict):
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.post(f"{url}/search", json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The university search service took too long to respond.",
        )
    except httpx.HTTPStatusError as exc:
        detail = "The university search service returned an error."
        try:
            detail = exc.response.json()
        except ValueError:
            detail = exc.response.text or detail
        raise HTTPException(status_code=exc.response.status_code, detail=detail)
    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the university search service.",
        )
    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="The university search service returned an invalid response.",
        )


@app.get("/")
async def root():
    return {
        "message": "Unified University Search API is running",
        "docs": "/docs",
        "endpoints": {
            "government_university": "/svu/search",
            "national_university": "/svnu/search",
            "unified_search": "/search",
            "health": "/health",
        },
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "unified-university-search-api",
        "upstreams": {
            "svu": SVU_API_URL,
            "svnu": SVNU_API_URL,
        },
    }


@app.post("/svu/search")
async def search_svu(request: SVURequest):
    """Search activities at South Valley University (government university)."""
    return await forward_search(
        SVU_API_URL,
        {"question": request.question, "top_k": request.top_k},
    )


@app.post("/svnu/search")
async def search_svnu(request: SVNURequest):
    """Search activities at South Valley National University."""
    return await forward_search(
        SVNU_API_URL,
        {
            "query": request.query,
            "mode": request.mode,
            "top_k": request.top_k,
            "candidate_k": request.candidate_k,
            "rrf_k": request.rrf_k,
        },
    )


@app.post("/search")
async def unified_search(request: UnifiedRequest):
    """Search either university using one endpoint and the university field."""
    if request.university == "svu":
        if not request.question and not request.query:
            raise HTTPException(
                status_code=422,
                detail="Provide 'question' when university is 'svu'.",
            )
        search_text = request.question or request.query
        return await forward_search(
            SVU_API_URL,
            {"question": search_text, "top_k": request.top_k},
        )

    search_text = request.query or request.question
    if not search_text:
        raise HTTPException(
            status_code=422,
            detail="Provide 'query' when university is 'svnu'.",
        )
    return await forward_search(
        SVNU_API_URL,
        {
            "query": search_text,
            "mode": request.mode,
            "top_k": request.top_k,
            "candidate_k": request.candidate_k,
            "rrf_k": request.rrf_k,
        },
    )
