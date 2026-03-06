from flask import Flask, request, jsonify
import json
from datetime import datetime
import os

app = Flask(__name__)

LOG_FILE = 'attack_logs.json'

@app.route('/login', methods=['POST'])
def login():
    # Extract payload and IP
    payload = request.get_json(silent=True) or request.form.to_dict()
    ip_address = request.remote_addr
    
    # Create telemetry object
    telemetry = {
        "timestamp": datetime.now().isoformat(),
        "endpoint": "/login",
        "payload": payload,
        "ip": ip_address
    }
    
    # Append to attack_logs.json
    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'r') as f:
                logs = json.load(f)
        except json.JSONDecodeError:
            logs = []
            
    logs.append(telemetry)
    
    with open(LOG_FILE, 'w') as f:
        json.dump(logs, f, indent=4)
    
    # Deceptive response
    return jsonify({"status": "failed", "message": "Invalid credentials"}), 401

if __name__ == '__main__':
    print("--------------------------------------------------")
    print("  [SYSTEM] HONEYPOT IS LIVE ON localhost:5000     ")
    print("  [INFO] Monitoring EHR Portal - /login endpoint  ")
    print("--------------------------------------------------")
    app.run(host='0.0.0.0', port=5000)
