"""REST API for the StarTrail mission brief generator.

This file only deals with HTTP: reading requests, returning responses and
status codes. Brief creation lives in generator.py and storage in storage.py.
"""

from typing import Any

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.generator import generate_brief
from app.storage import BriefStore

app = FastAPI(
    title="StarTrail Mission Brief Generator",
    description="Generate themed space mission briefs for mission planners.",
)

# One shared store for the whole running app.
store = BriefStore()


class BriefRequest(BaseModel):
    # Fields are deliberately loose (Any). If we typed difficulty as int,
    # FastAPI would reject '' or 'abc' itself with a 422 and we could not
    # give our own friendly 400 message. We validate by hand below instead.
    theme: Any = None
    difficulty: Any = None


def error_response(message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": message})


@app.exception_handler(RequestValidationError)
async def handle_malformed_request(request, exc):
    # Runs when the body is not valid JSON or not a JSON object.
    return error_response(
        "Request body must be a JSON object with 'theme' and 'difficulty'."
    )


@app.post("/generate-brief")
def create_brief(payload: BriefRequest):
    theme = payload.theme.strip() if isinstance(payload.theme, str) else payload.theme

    # Edge case: missing or empty fields.
    if theme in (None, "") or payload.difficulty in (None, ""):
        return error_response("Both 'theme' and 'difficulty' are required.")

    # Theme and difficulty rules live in the generator; we turn its
    # ValueError into a 400 response with the same message.
    try:
        brief = generate_brief(theme, payload.difficulty)
    except ValueError as error:
        return error_response(str(error))

    store.add(brief)
    return {
        "theme": str(theme).lower(),
        "difficulty": payload.difficulty,
        "brief": brief,
    }


@app.get("/last-briefs", response_model=list[str])
def last_briefs():
    """Return the last 5 generated briefs, newest first."""
    return store.last()