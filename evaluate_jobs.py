#!/usr/bin/env python3
"""
Evaluate Jobs
Reads all of the jobs that are posted at Google DeepMind and evaluates them agains
my CV and preferences.
"""
#from openai import OpenAI
#client = OpenAI()
import os
import requests, json
import pdfplumber
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
host = os.getenv("OLLAMA_URL")
apiKey = os.getenv("OLLAMA_API_KEY")
model = "llama3:latest"

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def read_json_file(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)
    
def send_chat_prompt(model: str, system_prompt: str, user_prompt: str, host: str = "http://localhost:11434", apiKey: str="" ):
    url = f"{host}/api/chat"
    headers = {
        "Authorization": f"Bearer {apiKey}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": True
    }

    response = requests.post(url, headers=headers, json=payload, stream=True)
    if response.status_code != 200:
        logger.error(f"Error: {response.status_code} - {response.text}")
        return None
    
    output = ""
    for line in response.iter_lines():
        if not line:
            continue
        data = json.loads(line.decode('utf-8'))
        content = data.get("message", {}).get("content", "")
        output += content
        if data.get("done", False):
            break

    return output.strip()

def save_jobs(response_json, filename='deepmind_jobs_evaluation.json'):
    """Save jobs to JSON file"""
    try:
        jobs_data = json.loads(response_json)
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Jobs saved to {filename}")
    except Exception as e:
        logger.error(f"Error saving jobs: {e}")

if __name__ == "__main__":
    CV_PATH = "cv.pdf"
    CV_TEXT = extract_text_from_pdf(CV_PATH)
    jobs = read_json_file("deepmind_jobs.json")
    
    preferences = "Must be full time job; No 12 month fixed term contracts (FTC)."
    system_content = """You are a hiring manager at Google who evaluates applications based on CV. 
    You are deeply familiar with current postings at Google DeepMind.
    """
    
    user_content = f"""
    My CV:
    {CV_TEXT}

    Job Preferences:
    {preferences}

    Job Postings (JSON):
    {json.dumps(jobs, indent=2)}

    Task:
    For each job posting, evaluate its relevance to my CV and preferences.  Rate the relevance on a scale of 1 to 10, where 1 is not relevant at all and 10 is a perfect match.
    Provide a JSON response with the job title, relevance score, and a brief explanation of the score.
    Only return a JSON format.  DO NOT add any other text explanation, intro, or summary text.
    """
    print(system_content)
    print(user_content)
    
    response = send_chat_prompt(model, system_content, user_content, host, apiKey)
    print(response)
    save_jobs(response_json=response)