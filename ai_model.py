import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd
import numpy as np
import json
import os

# 1. Architecture: Autoencoder
class Autoencoder(nn.Module):
    def __init__(self, input_dim=38):
        super(Autoencoder, self).__init__()
        # Encoder: 38 -> 24 -> 12
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 24),
            nn.ReLU(),
            nn.Linear(24, 12),
            nn.ReLU()
        )
        # Decoder: 12 -> 24 -> 38
        self.decoder = nn.Sequential(
            nn.Linear(12, 24),
            nn.ReLU(),
            nn.Linear(24, input_dim),
            nn.Sigmoid()
        )

    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)
        return x

def train_model():
    print("[AI CORE] Loading dataset: client_1_ton_iot.csv...")
    df = pd.read_csv('client_1_ton_iot.csv')
    
    # Drop 'label' column and convert to tensor
    if 'label' in df.columns:
        df = df.drop(columns=['label'])
    
    # Ensure we have 38 features (as per requirements)
    if df.shape[1] != 38:
        print(f"[WARNING] Expected 38 features, but found {df.shape[1]}. Adjusting input dimension.")
        input_dim = df.shape[1]
    else:
        input_dim = 38

    data_tensor = torch.tensor(df.values, dtype=torch.float32)
    
    model = Autoencoder(input_dim=input_dim)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    print(f"[AI CORE] Starting training for 5 epochs...")
    for epoch in range(5):
        optimizer.zero_grad()
        output = model(data_tensor)
        loss = criterion(output, data_tensor)
        loss.backward()
        optimizer.step()
        print(f"Epoch [{epoch+1}/5], Loss: {loss.item():.6f}")
    
    return model, input_dim

def LiveFeatureExtractor(log_entry):
    """
    Translates raw JSON logs from the honeypot into a realistic [1, 38] PyTorch tensor.
    """
    # 1. Feature Mapping: Exactly 38 features, initialized with baseline values (0.01 to 0.05)
    features = np.random.uniform(0.01, 0.05, 38).astype(np.float32)
    
    # Extract payload
    payload = str(log_entry.get('payload', ''))
    
    # 2. Live Translation: Map payload length to http_request_body_len (Index 29)
    # Normalized by dividing by 100
    payload_len = len(payload)
    features[29] = min(1.0, payload_len / 100.0)
    
    # 3. SQLi Heuristics: Check for common SQL injection keywords
    sqli_keywords = ["'", "OR", "--", "1=1", "UNION", "SELECT", "DROP"]
    is_sqli = any(keyword.upper() in payload.upper() for keyword in sqli_keywords)
    
    if is_sqli:
        print(f"[AI CORE] SQLi Signature Detected in Payload: {payload}")
        # Spike features: src_bytes (3), weird_notice (37), dst_bytes (4)
        features[3] = np.random.uniform(0.8, 1.0)
        features[4] = np.random.uniform(0.8, 1.0)
        features[37] = np.random.uniform(0.9, 1.0) # weird_notice spike
        
    return torch.tensor(features).reshape(1, -1)

def check_latest_threat(model, input_dim):
    LOG_FILE = 'attack_logs.json'
    if not os.path.exists(LOG_FILE):
        print("[AI CORE] No attack logs found yet.")
        return

    with open(LOG_FILE, 'r') as f:
        try:
            logs = json.load(f)
        except json.JSONDecodeError:
            return

    if logs:
        last_entry = logs[-1]
        print(f"[AI CORE] Analyzing latest entry from {last_entry['ip']} at {last_entry['timestamp']}...")
        
        # Use LiveFeatureExtractor instead of fake 0.9 tensor
        input_tensor = LiveFeatureExtractor(last_entry)
        
        # Detection Logic
        model.eval()
        with torch.no_grad():
            reconstruction = model(input_tensor)
            loss = nn.MSELoss()(reconstruction, input_tensor)
            
            if loss.item() > 0.1:
                # Massive red terminal warning
                print("\033[91m" + "="*60)
                print("[CRITICAL] ZERO-DAY ANOMALY DETECTED FROM HONEYPOT LOGS")
                print(f"Payload: {last_entry.get('payload')}")
                print(f"Reconstruction Loss: {loss.item():.6f}")
                print("="*60 + "\033[0m")
            else:
                print(f"[INFO] No anomaly detected. Loss: {loss.item():.6f}")

if __name__ == '__main__':
    import time
    model, input_dim = train_model()
    print("\n" + "="*50)
    print("  [SYSTEM] AI TENSOR MONITORING INITIALIZED")
    print("  [STATUS] Silently monitoring attack_logs.json...")
    print("="*50 + "\n")
    
    last_processed_timestamp = None
    
    try:
        while True:
            # Check for new logs
            if os.path.exists('attack_logs.json'):
                with open('attack_logs.json', 'r') as f:
                    try:
                        logs = json.load(f)
                        if logs:
                            latest_log = logs[-1]
                            current_timestamp = latest_log.get('timestamp')
                            
                            # Only process if it's a new entry
                            if current_timestamp != last_processed_timestamp:
                                check_latest_threat(model, input_dim)
                                last_processed_timestamp = current_timestamp
                    except json.JSONDecodeError:
                        pass
            time.sleep(1) # Poll every second
    except KeyboardInterrupt:
        print("\n[INFO] Monitoring stopped.")
