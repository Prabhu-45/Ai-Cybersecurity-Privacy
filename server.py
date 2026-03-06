import flwr as fl
import json
import os
from datetime import datetime

# Central Aggregator Status Logger
def log_federation_status(round_num, status):
    LOG_FILE = 'federation_status.json'
    entry = {
        "timestamp": datetime.now().isoformat(),
        "round": round_num,
        "status": status
    }
    
    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, 'r') as f:
                logs = json.load(f)
        except json.JSONDecodeError:
            logs = []
            
    logs.append(entry)
    with open(LOG_FILE, 'w') as f:
        json.dump(logs, f, indent=4)

# Define a custom strategy to log rounds
class LoggingStrategy(fl.server.strategy.FedAvg):
    def aggregate_fit(self, server_round, results, failures):
        aggregated_weights = super().aggregate_fit(server_round, results, failures)
        if aggregated_weights is not None:
            print(f"[SERVER] Round {server_round} aggregation successful.")
            log_federation_status(server_round, "Aggregation Successful")
        return aggregated_weights

def main():
    print("--------------------------------------------------")
    print("  [SYSTEM] FEDERATED AGGREGATOR IS LIVE          ")
    print("  [INFO] Protocol: Flower (flwr)                 ")
    print("  [INFO] Port: 8080                             ")
    print("  [INFO] Requirement: 2 Clients to start fit    ")
    print("--------------------------------------------------")

    # 1. Initialize federation_status.json
    log_federation_status(0, "Server Initialized - Waiting for Clients")

    # 2. Configure FedAvg Strategy
    strategy = LoggingStrategy(
        min_fit_clients=2,          # Requirement: 2 clients to begin training
        min_available_clients=2,    # Requirement: 2 clients available
        min_evaluate_clients=2,
    )

    # 3. Start Flower Server for 3 rounds
    fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(num_rounds=3),
        strategy=strategy,
    )

if __name__ == "__main__":
    main()
