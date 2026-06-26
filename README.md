# Resume-Job Match Analyzer (Backend — Week 1-3)

## What this does
Takes a resume and a job description, and:
1. Calculates a **semantic match score** (0-100%) using a pre-trained sentence-embedding model
2. Finds **missing skills** — things the job needs but your resume doesn't mention — ranked by importance
3. Suggests a free learning resource for each missing skill

## Setup (on your own machine)

```bash
pip install -r requirements.txt
```

## Test the core ML logic first (no server needed)

```bash
python matcher.py      # tests the similarity scoring
python skill_gap.py    # tests the skill gap detection
```

You should see output like:
```
Match Score: 67.3%
```
and
```
Missing skills (ranked by importance):
  - docker (mentioned 2x) -> https://...
```

## Run the API server

```bash
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000 in your browser. FastAPI serves the frontend
from the same app, and /docs is still available for testing the API.

## Run the frontend

The frontend is now served by FastAPI from the project root, so you do not need
to run a separate frontend server for deployment.

For local development, you can still open the `frontend/` folder with a static
server if you want, but the deployed version should use the single FastAPI app.

## Endpoints

### POST /analyze-text
For quick testing — paste resume text and job description directly.
```json
{
  "resume_text": "Experienced developer skilled in React, Node.js...",
  "job_description": "Looking for a Full-Stack Developer with React..."
}
```

### POST /analyze-pdf
For the real version — upload an actual PDF resume + job description as form fields.

## Next steps (Week 4)
- Swap the static frontend for a React app if you want a richer component model
- Deploy the FastAPI app as one service on Render, Railway, or Fly.io

## Deploy on Render

This repo includes a `render.yaml` file, so you can deploy the whole folder as a
single Python web service. Push the repo to GitHub, create a new Render web
service from the repo, and let Render use the provided build and start commands.
