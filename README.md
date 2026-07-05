# AI Image Search Skeleton

This workspace contains a minimal FastAPI project for searching a sample image catalog using a natural-language description.

## Run locally

1. Install dependencies:
   `py -m pip install -r requirements.txt`
2. Start the app:
   `py -m uvicorn app.main:app --host 0.0.0.0 --port 8000`
3. Open http://localhost:8000

## Notes

- The current search logic uses keyword matching plus optional AI-derived tags when an OpenAI API key is available.
- To enable the AI branch, set `OPENAI_API_KEY` in your environment before launching the app.
