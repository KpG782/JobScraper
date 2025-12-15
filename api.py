from flask import Flask, jsonify, request
import subprocess
import json
import os
from datetime import datetime

app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "service": "Romega Jobs API",
        "version": "1.0.0",
        "endpoints": {
            "/health": "Health check",
            "/scrape": "Trigger job scraping",
            "/jobs": "Get latest scraped jobs"
        }
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/scrape', methods=['GET'])
def scrape():
    try:
        # Use current directory for local development
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Capture as bytes to avoid encoding issues
        result = subprocess.run(
            ['python', 'scrape_romega_jobs.py'],
            capture_output=True,
            cwd=current_dir,
            timeout=300  # 5 minute timeout
        )
        
        # Decode with error handling
        stdout = result.stdout.decode('utf-8', errors='replace') if result.stdout else ""
        stderr = result.stderr.decode('utf-8', errors='replace') if result.stderr else ""
        
        # Read results
        jobs_file = os.path.join(current_dir, 'romega_jobs.json')
        if os.path.exists(jobs_file):
            with open(jobs_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return jsonify({
                "status": "success",
                "data": data,
                "message": "Jobs scraped successfully"
            })
        else:
            return jsonify({
                "status": "error",
                "message": "No data file generated",
                "stdout": stdout,
                "stderr": stderr
            }), 500
            
    except subprocess.TimeoutExpired:
        return jsonify({
            "status": "error",
            "message": "Scraping timeout (5 minutes exceeded)"
        }), 504
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route('/jobs', methods=['GET'])
def get_jobs():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        jobs_file = os.path.join(current_dir, 'romega_jobs.json')
        if os.path.exists(jobs_file):
            with open(jobs_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return jsonify(data)
        else:
            return jsonify({
                "status": "error",
                "message": "No jobs data available. Run /scrape first."
            }), 404
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5555))
    app.run(host='0.0.0.0', port=port, debug=False)