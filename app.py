from flask import Flask, render_template, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import subprocess  # If your script is separate
import json

app = Flask(__name__)

# Load and combine data from two JSON files
def load_data():
    with open('deepmind_jobs.json', 'r') as f1, open('deepmind_jobs_evaluation.json', 'r') as f2:
        data1 = json.load(f1)
        data2 = json.load(f2)
        final_data = []
        for i in range(len(data1)):
            combined = {
                "title": data1[i].get("title",""),
                "description": data1[i].get("description",""),
                "link": data1[i].get("link",""),
                "full_description": data2[i].get("full_description",""),
                "relevance_score": data2[i].get("relevance_score",""),
                "explanation": data2[i].get("explanation","")
            }
            final_data.append(combined)
        if final_data:
            print(final_data[0].keys())
        else:
            print("No data loaded.")
        return final_data

@app.route("/")
def index():
    data = load_data()
    return render_template("index.html", data=data)

# Optional: serve the raw JSON too
@app.route("/api")
def api():
    return jsonify(load_data())

# --- Your scheduled function ---
def run_daily_task():
    print("Running daily task at 5 AM...")

    # Option B: Run an external Python script
    subprocess.run(["python", "scrape_jobs.py"])

# --- Setup APScheduler ---
scheduler = BackgroundScheduler()
scheduler.add_job(func=run_daily_task, trigger="cron", hour=5, minute=0)
scheduler.start()

# Shut down gracefully when exiting
import atexit
atexit.register(lambda: scheduler.shutdown())

if __name__ == "__main__":
    app.run(debug=True)