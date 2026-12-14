# 100x BTEC Optimizer — Gemini edition

## Provider
This build uses the Google Gemini Developer API instead of OpenAI API.
A free quota may be available depending on model, region, account eligibility and current Google limits. It is not unlimited or guaranteed. Check the current AI Studio pricing/limits before use.

## Deploy on Render
1. Upload all files in this folder to the root of your GitHub repository.
2. In Render, create a Python Web Service from that repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variable `GEMINI_API_KEY` in Render. Never put it in GitHub or index.html.
6. Optional: `GEMINI_MODEL` = `gemini-2.5-flash`.

## Get a Gemini API key
Use Google AI Studio: https://aistudio.google.com/app/apikey
Review the current free-tier availability and limits for your account before using it.

## Notes
- API quotas can change; free use is not unlimited or guaranteed.
- The API key is secret. Do not share screenshots that reveal it.
- The tool supports educational review; verify sources and edits yourself.
