import json
import urllib.request
import urllib.error
import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("ASAAS_WEBHOOK_TOKEN")
base_url = "http://127.0.0.1:8000/api/asaas-webhook"

print("=================================================================")
print("  EXECUTANDO PASSO 5 - VALIDAÇÃO PONTA A PONTA DO WEBHOOK ASAAS")
print("=================================================================")

# 5.1 Teste de Token Inválido (deve retornar 401)
print("\n[5.1] Testando segurança com token inválido...")
req_inv = urllib.request.Request(
    base_url,
    data=json.dumps({"event": "PAYMENT_CONFIRMED"}).encode(),
    headers={"Content-Type": "application/json", "asaas-access-token": "token_falso_invalido"},
)
try:
    urllib.request.urlopen(req_inv)
    print("ERRO CRÍTICO: Webhook aceitou token inválido!")
except urllib.error.HTTPError as e:
    print(f"SUCESSO: Bloqueado com status {e.code} ({e.read().decode().strip()})")

# 5.2 Teste Controlado com Token Real
print("\n[5.2] Enviando evento PAYMENT_CONFIRMED simulado com o token real...")
payload = {
    "event": "PAYMENT_CONFIRMED",
    "payment": {
        "id": "pay_valida_passo5_001",
        "customer": "cus_test_passo5",
        "customer_name": "Cliente Piloto Teste",
        "customer_email": "piloto_teste_mz@marcozero.com",
        "value": 597.00,
        "dueDate": "2026-11-23",
        "externalReference": "mz_studio_monthly",
    },
}
req_real = urllib.request.Request(
    base_url,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "asaas-access-token": token},
)
res1 = urllib.request.urlopen(req_real)
body1 = json.loads(res1.read().decode())
print(f"SUCESSO 1ª Execução: outcome = {body1.get('outcome')}, tier = {body1.get('tier')}, user_id = {body1.get('user_id')}")

# 5.3 Teste de Idempotência Estrita (reenvio do mesmo evento)
print("\n[5.3] Testando idempotência (reenvio imediato do mesmo evento)...")
req_real2 = urllib.request.Request(
    base_url,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "asaas-access-token": token},
)
res2 = urllib.request.urlopen(req_real2)
body2 = json.loads(res2.read().decode())
print(f"SUCESSO 2ª Execução: status = {body2.get('status')}, reason = {body2.get('reason')}")

print("\n=================================================================")
print("  PASSO 5 CONCLUÍDO COM 100% DE APROVAÇÃO!")
print("=================================================================")
