# StarTrail Mission Brief Generator

A small REST API that generates themed space mission briefs for StarTrail mission planners. A planner picks an expedition theme and a difficulty level (1-5) and instantly gets a unique brief, instead of writing each one from scratch.

## Features

- `POST /generate-brief` creates a brief from a theme and a difficulty level
- `GET /last-briefs` returns the last 5 generated briefs, newest first
- Input validation with friendly `400` error messages
- In-memory storage (no database needed)
- Automated tests with pytest
- Interactive API docs at `/docs`

## Tech stack

Python 3.9+, FastAPI, Uvicorn, pytest

## Setup and run

```bash
# 1. Clone the repository
git clone <https://github.com/hansitha-1/startrail-brief-generator.git >
cd startrail-brief-generator

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate       # Mac / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000. Open http://127.0.0.1:8000/docs for an interactive page where you can try every endpoint.

## Running the tests

```bash
pytest -v
```

## API reference

Valid themes: `exploration`, `rescue`, `research`, `supply`. Valid difficulty: a whole number from 1 to 5.

### POST /generate-brief

Request:

```json
{ "theme": "rescue", "difficulty": 2 }
```

Response (`200`):

```json
{
  "theme": "rescue",
  "difficulty": 2,
  "brief": "Mission 3F9A1C (Aurora): Your crew of 5 must locate and recover the stranded crew near Relay Station Vega. Expect level 2 challenges (moderate risk), including unstable fuel readings."
}
```

Invalid theme and difficulty, `{ "theme": "unknown", "difficulty": 6 }` (`400`):

```json
{ "error": "Invalid theme 'unknown'. Choose one of: exploration, rescue, research, supply." }
```

Empty fields, `{ "theme": "", "difficulty": "" }` (`400`):

```json
{ "error": "Both 'theme' and 'difficulty' are required." }
```

### GET /last-briefs

Response (`200`): the last 5 briefs, newest first. The list is empty if none have been generated yet.

```json
[
  "Mission 8B21DE (Zenith): Your crew of 5 must ...",
  "Mission 3F9A1C (Aurora): Your crew of 5 must ..."
]
```

### Example calls (PowerShell)

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/generate-brief `
  -ContentType "application/json" `
  -Body '{"theme": "rescue", "difficulty": 2}'

Invoke-RestMethod -Uri http://127.0.0.1:8000/last-briefs
```

### Example calls (curl, Mac / Linux)

```bash
curl -X POST http://127.0.0.1:8000/generate-brief \
  -H "Content-Type: application/json" \
  -d '{"theme": "rescue", "difficulty": 2}'

curl http://127.0.0.1:8000/last-briefs
```

## Project structure

```
app/
  generator.py   # brief generation logic (no web code)
  storage.py     # in-memory store for the last 5 briefs
  main.py        # FastAPI routes and error handling
tests/
  test_generator.py
  test_storage.py
  test_api.py
```

## Key decisions

- **Separation of concerns.** The generator, the storage and the API each live in their own file. The generator knows nothing about HTTP, so it can be tested and reused on its own.
- **Content kept as data.** Themes and difficulty profiles are dictionaries at the top of `generator.py`. Adding a theme means adding data, not changing logic. The list of valid themes is built from that data, so it cannot drift out of sync.
- **Uniqueness.** Each brief has a random mission code, plus a random codename, destination and hazard, so repeated requests give different briefs.
- **Validation in one place.** The generator raises `ValueError` for bad input, and the API turns it into a `400` response, so the rules are not duplicated.
- **Loosely typed request model.** The request fields are deliberately untyped. A strict `int` would make FastAPI reject `""` with its own `422` before our code ran, and the assignment asks for a `400` with a clear message. We validate by hand instead.
- **One error format.** Every error is `{"error": "..."}` with status `400`, including malformed JSON, so clients always get the same shape.
- **`deque(maxlen=5)` for storage.** The oldest brief is dropped automatically, so memory cannot grow forever. A lock keeps it safe when several requests arrive at once. Only successful briefs are stored.
- **Trade-off.** Briefs are lost when the server restarts. That is acceptable because the assignment asks for simple in-memory storage, not a database.

## AI usage

**Tool used:** Claude (Anthropic), as a step-by-step coding assistant.

**Parts it touched:**
- Project setup guidance (virtual environment, Git, `.gitignore`)
- The first drafts of `generator.py`, `storage.py` and `main.py`
- The first drafts of the test files
- Help structuring this README

**What I verified or changed afterwards:**
- (- Ran the full pytest suite after each step and confirmed every test passed
- Ran the generator several times and confirmed the briefs are unique and always contain the required phrases ("chart the uncharted sector" and "level N challenges")
- Manually tested every endpoint in the `/docs` page with valid, invalid and empty inputs, and confirmed `/last-briefs` returned the generated brief
- Checked with `git status` that the `venv` folder is ignored, and made small commits after each piece of work
- Reviewed the code and tests and made sure I can explain the design decisions listed above
- Added a fifth theme to the data in `generator.py` to confirm new themes need no logic changes, then re-ran the tests)