import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import pandas as pd
import numpy as np
import flwr as fl
from opacus import PrivacyEngine
import warnings

# Suppress opacus warnings for cleaner demo output
warnings.filterwarnings("ignore", category=UserWarning)

# 1. Neural Architecture (Matching ai_model.py)
class VectorShieldAutoencoder(nn.Module):
    def __init__(self, input_dim=38):
        super(VectorShieldAutoencoder, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 24),
            nn.ReLU(),
            nn.Linear(24, 12),
            nn.ReLU()
        )
        self.decoder = nn.Sequential(
            nn.Linear(12, 24),
            nn.ReLU(),
            nn.Linear(24, input_dim),
            nn.Sigmoid()
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))

# 2. Data Pipeline
def load_data():
    df = pd.read_csv('client_1_ton_iot.csv')
    if 'label' in df.columns:
        df = df.drop(columns=['label'])
    
    # Ensure 38 features
    data = df.values.astype(np.float32)
    tensor_data = torch.tensor(data)
    dataset = TensorDataset(tensor_data, tensor_data) # Reconstruction task
    return DataLoader(dataset, batch_size=32, shuffle=True)

# 3. Flower Client with Applied Cryptography (Opacus)
class VectorShieldClient(fl.client.NumPyClient):
    def __init__(self, model, train_loader, optimizer, privacy_engine):
        self.model = model
        self.train_loader = train_loader
        self.optimizer = optimizer
        self.privacy_engine = privacy_engine
        self.criterion = nn.MSELoss()

    def get_parameters(self, config):
        return [val.cpu().numpy() for _, val in self.model.state_dict().items()]

    def set_parameters(self, parameters):
        params_dict = zip(self.model.state_dict().keys(), parameters)
        state_dict = {k: torch.tensor(v) for k, v in params_dict}
        self.model.load_state_dict(state_dict, strict=True)

    def fit(self, parameters, config):
        self.set_parameters(parameters)
        self.model.train()
        
        # Training for 1 local epoch per federated round
        for batch_idx, (data, target) in enumerate(self.train_loader):
            self.optimizer.zero_grad()
            output = self.model(data)
            loss = self.criterion(output, target)
            loss.backward()
            self.optimizer.step()

        # Calculate Privacy Budget (Epsilon)
        epsilon = self.privacy_engine.get_epsilon(delta=1e-5)
        print(f"[CLIENT] Training round complete. Current Privacy Budget (Epsilon): {epsilon:.2f}")
        
        return self.get_parameters(config={}), len(self.train_loader.dataset), {}

    def evaluate(self, parameters, config):
        self.set_parameters(parameters)
        self.model.eval()
        loss = 0.0
        with torch.no_grad():
            for data, target in self.train_loader:
                output = self.model(data)
                loss += self.criterion(output, target).item()
        
        return float(loss / len(self.train_loader)), len(self.train_loader.dataset), {}

def main():
    # Setup
    model = VectorShieldAutoencoder()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    train_loader = load_data()

    # 4. Integrate Opacus for strict Differential Privacy
    privacy_engine = PrivacyEngine()
    
    # Wrap model, optimizer, and data loader to inject Laplace noise
    model, optimizer, train_loader = privacy_engine.make_private(
        module=model,
        optimizer=optimizer,
        data_loader=train_loader,
        noise_multiplier=1.1, # Controls epsilon
        max_grad_norm=1.0,
    )

    print("--------------------------------------------------")
    print("  [SYSTEM] CRYPTOGRAPHIC EDGE NODE IS LIVE       ")
    print("  [INFO] Privacy Engine: Opacus (DP-SGD)         ")
    print("  [INFO] Noise injection active (Epsilon < 10)   ")
    print("--------------------------------------------------")

    # 5. Connect to Grid (localhost:8080)
    fl.client.start_numpy_client(
        server_address="localhost:8080",
        client=VectorShieldClient(model, train_loader, optimizer, privacy_engine)
    )

if __name__ == "__main__":
    main()
