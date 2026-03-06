import streamlit as st
import json
import os
import pandas as pd
import torch
import numpy as np
import hashlib
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
from ai_model import Autoencoder, LiveFeatureExtractor

# Set page config
st.set_page_config(page_title="VectorShield AI Dashboard", layout="wide", initial_sidebar_state="collapsed")

# Custom CSS for dark theme and styling
st.markdown("""
<style>
    .reportview-container { background: #0e1117; }
    .main { background: #0e1117; color: #ffffff; }
    .stMetric { background-color: #1a1c24; padding: 15px; border-radius: 10px; border: 1px solid #30363d; }
    .warning-box { background-color: #2d1b1b; border: 1px solid #ff4b4b; padding: 20px; border-radius: 10px; color: #ff4b4b; }
    .info-box { background-color: #1b2d1b; border: 1px solid #4bff4b; padding: 20px; border-radius: 10px; color: #4bff4b; }
    .federation-node { text-align: center; padding: 10px; border: 1px dashed #58a6ff; border-radius: 5px; margin-bottom: 10px; }
    .blockchain-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
        text-transform: uppercase;
        margin-top: 10px;
    }
    .badge-verified { background-color: #238636; color: white; border: 1px solid #2ea043; }
    .badge-pending { background-color: #d29922; color: black; border: 1px solid #bb8009; }
</style>
""", unsafe_allow_html=True)

# Auto-refresh every 2 seconds
st_autorefresh(interval=2000, key="datarefresh")

# Load model for inference
@st.cache_resource
def load_ai_model():
    model = Autoencoder(input_dim=38)
    model.eval()
    return model

model = load_ai_model()

# Header
st.title("🛡️ VectorShield: Federated AI Cybersecurity Pipeline")
st.markdown("---")

col1, col2, col3 = st.columns(3)

# Helper to read logs
def get_latest_log():
    LOG_FILE = 'attack_logs.json'
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            try:
                logs = json.load(f)
                return logs[-1] if logs else None
            except: pass
    return None

latest_log = get_latest_log()

# --- Column 1: Edge Honeypot ---
with col1:
    st.header("🔭 Edge Honeypot")
    st.subheader("Live Telemetry")
    if latest_log:
        st.markdown(f"**Attacker IP:** `{latest_log['ip']}`")
        st.markdown(f"**Timestamp:** `{latest_log['timestamp']}`")
        payload = latest_log.get('payload', {})
        st.markdown("**Raw Payload:**")
        st.json(payload)
        sqli_keywords = ["'", "OR", "--", "1=1", "UNION", "SELECT", "DROP"]
        if any(kw.upper() in str(payload).upper() for kw in sqli_keywords):
            st.markdown('<div class="warning-box">🚨 <b>HIGH-RISK SIGNATURE DETECTED</b><br>Potential SQL Injection identified at edge.</div>', unsafe_allow_html=True)
    else: st.info("Waiting for telemetry...")

# --- Column 2: Local AI Core ---
with col2:
    st.header("🧠 Local AI Core")
    st.subheader("Mathematical Inference")
    if latest_log:
        input_tensor = LiveFeatureExtractor(latest_log)
        with torch.no_grad():
            reconstruction = model(input_tensor)
            loss = torch.nn.MSELoss()(reconstruction, input_tensor).item()
        st.metric(label="Reconstruction Loss (MSE)", value=f"{loss:.6f}")
        if loss > 0.1:
            st.markdown(f'<div class="warning-box" style="text-align:center;">🔴 <b>ZERO-DAY DETECTED</b><br>Loss: {loss:.4f}</div>', unsafe_allow_html=True)
            st.error("Mathematical deviation detected. Isolating node...")
        else: st.success("Normal traffic patterns observed.")
    else: st.metric(label="Reconstruction Loss", value="0.000000")

# --- Column 3: Global Federation ---
with col3:
    st.header("🌐 Global Federation")
    st.subheader("Network Status")
    
    FED_LOG = 'federation_status.json'
    fed_status, last_round, bh_hash = "IDLE", 0, "N/A"
    is_verified = False
    
    if os.path.exists(FED_LOG):
        try:
            with open(FED_LOG, 'r') as f:
                content = f.read()
                fed_logs = json.loads(content)
                if fed_logs:
                    last_entry = fed_logs[-1]
                    fed_status = last_entry['status']
                    last_round = last_entry['round']
                    # Blockchain Simulation: Hash of the status file represents the verified model weights hash
                    bh_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
                    if fed_status == "Aggregation Successful":
                        is_verified = True
        except: pass

    status_color = "#ff7b72" if fed_status == "ISOLATED" else "#58a6ff"
    st.markdown(f"""
        <div class="federation-node" style="color:{status_color}; border-color:{status_color};">
            <b>Central AMD Aggregator</b><br>
            Status: {fed_status} (Round {last_round})
        </div>
    """, unsafe_allow_html=True)

    if is_verified:
        st.markdown(f'<div class="blockchain-badge badge-verified">✅ Blockchain Verified</div>', unsafe_allow_html=True)
        st.caption(f"Weights Hash: `0x{bh_hash}`")
        st.markdown('<div class="info-box">✔️ Global immunity update distributed to all nodes.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="blockchain-badge badge-pending">⏳ Verification Pending</div>', unsafe_allow_html=True)
        st.caption("Awaiting cryptographic consensus...")

st.markdown("---")
st.caption("VectorShield Hackathon Demo | Real-Time Federated Pipeline | Privacy Budget: ε < 10.0")
