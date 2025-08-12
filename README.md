# Mind Scraper

A small Flask-based pipeline that:
1. Scrapes current Google DeepMind job postings ("scrape_jobs.py")
2. Evaluates each job against your CV using a local / self-hosted LLM endpoint ("evaluate_jobs.py")
3. Stores raw job data (deepmind_jobs.json) and model-generated evaluations (deepmind_jobs_evaluation.json)
4. Merges and displays results in a simple web UI (Flask app at app.py)
5. (Optional) Sends emails via SMTP (send_email.py)
6. Schedules daily scraping with APScheduler

---
## Components

### 1. scrape_jobs.py
Scrapes DeepMind job listings using either Selenium (for dynamic content) or fallback Requests + BeautifulSoup. Results are saved to `deepmind_jobs.json`.

Key packages:
- requests
- beautifulsoup4 / bs4
- selenium
- logging

### 2. evaluate_jobs.py
Reads `deepmind_jobs.json`, extracts your CV text (`cv.pdf`), and sends a structured prompt to a local Ollama-compatible chat endpoint (streaming) to produce relevance scores + explanations. Saves JSON response to `deepmind_jobs_evaluation.json`.

Key packages:
- pdfplumber (extract CV text)
- requests (LLM HTTP call)
- python-dotenv (env var loading)
- logging

Environment variables used:
- `OLLAMA_URL` (e.g. http://localhost:11434)
- `OLLAMA_API_KEY` (if your endpoint requires it; blank allowed)

### 3. app.py (Flask UI)
Combines the two JSON files into a unified list of job dicts and renders them in a table via `templates/index.html`. Also exposes a JSON API at `/api`. A BackgroundScheduler job runs daily at 05:00 to invoke `scrape_jobs.py` so fresh jobs are available.

Key packages:
- Flask
- APScheduler

### 4. send_email.py (Optional)
Reusable helper for sending emails (plain or HTML) and attachments. Auto-detects SMTP host from sender domain. Supports environment variables `EMAIL_ADDRESS` / `EMAIL_PASSWORD` or explicit parameters.

### 5. Data Files
- `deepmind_jobs.json`: Raw scraped job postings
- `deepmind_jobs_evaluation.json`: Model-evaluated postings with relevance scores and explanations
- `cv.pdf`: Your CV used for evaluation

---
## Install & Setup

### 1. Clone & Enter Project
```bash
git clone <repo-url>
cd mind-scraper
```

### 2. Python Version
Use Python 3.11+ (earlier 3.10 may work; untested). Create a virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
If using Selenium headless Chrome, also install Chrome/Chromium & matching chromedriver (many Selenium versions now auto-manage if using Selenium Manager).

### 4. Environment Variables
Create a `.env` file (or set in your shell):
```
OLLAMA_URL=http://localhost:11434
OLLAMA_API_KEY=
EMAIL_ADDRESS=you@example.com
EMAIL_PASSWORD=your_app_password_or_smtp_password
```
If using Gmail with 2FA, set an App Password (see Google account security settings) and place it in `EMAIL_PASSWORD`.

### 5. Start Local LLM (Ollama Example)
Install Ollama (https://ollama.ai) and pull the model referenced in `evaluate_jobs.py`:
```bash
ollama pull llama3:latest
```
Ensure it listens at the URL you configured in `OLLAMA_URL`.

### 6. Initial Scrape
```bash
python scrape_jobs.py
```
This creates/updates `deepmind_jobs.json`.

### 7. Evaluate Jobs
```bash
python evaluate_jobs.py
```
This generates `deepmind_jobs_evaluation.json` (expects a JSON-only response from the model).

### 8. Run the Web App
```bash
python app.py
```
Navigate to: http://127.0.0.1:5000/

The scheduler will attempt a scrape daily at 05:00 server time.

### 9. (Optional) Send a Test Email
```bash
python send_email.py
```
Adjust parameters in the main block or import `send_email` from elsewhere.

---
## Workflow Summary
1. scrape_jobs.py -> deepmind_jobs.json
2. evaluate_jobs.py -> deepmind_jobs_evaluation.json
3. app.py merges (title, description, link, full_description, relevance_score, explanation) and serves UI/API
4. Optional: email or automate additional steps

---
## JSON Merge Logic
The Flask app loops `len(data1)` and builds combined dicts pulling descriptive fields from the first file and evaluation metadata from the second. Ensure both JSON files align in order and length. Add defensive checks if they may diverge.

---
## Extending
Ideas:
- Add persistence (SQLite) instead of raw JSON
- Add retry / robustness to scraping
- Add authentication to the API
- Add filtering / search (client-side or server-side)
- Automatically trigger evaluate_jobs.py after scraping finishes (scheduler chain)
- Email daily digest of top-N roles

---
## Troubleshooting
- IndexError in app.py: One JSON file empty or mismatched lengths.
- NoneType errors in template: Provide default strings (already handled by .get(..., ""))
- SMTP auth errors (Gmail): Use App Password with 2FA or switch to another provider.
- LLM endpoint errors: Verify OLLAMA_URL reachable and model installed.
- Selenium failures: Ensure Chrome installed; fallback to requests path by setting use_selenium=False.

---
## License
Add your chosen license here (MIT, Apache-2.0, etc.).

---
## Disclaimer
For personal/educational use. Scraping must respect target site terms of service.
