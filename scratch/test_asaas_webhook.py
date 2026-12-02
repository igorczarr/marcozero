import sys
sys.stdout.reconfigure(encoding='utf-8')
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

ASAAS_WEBHOOK_TOKEN = "whsec_8yX0izDet1cs-qggO1NzL-zXkvMuEXvJPGnniHrB9S0"

def run_test():
    print("🚀 Disparando Evento Teste do Asaas (PAYMENT_CONFIRMED)...")
    
    payload = {
        "event": "PAYMENT_CONFIRMED",
        "payment": {
            "customer": "cus_test9999",
            "value": 149.90,
            "billingType": "PIX"
        }
    }
    
    response = client.post(
        "/api/asaas-webhook", 
        json=payload,
        headers={"asaas-access-token": ASAAS_WEBHOOK_TOKEN}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    run_test()
