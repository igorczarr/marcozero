"""
Utilitário CLI para provisionar e sincronizar os 6 Payment Links Asaas (Pro, Studio, Partner).
Executa diretamente usando ASAAS_API_KEY do .env, sem precisar de login ou token JWT.

Uso:
  python scripts/provision_asaas_links.py
"""
import os
import sys
from dotenv import load_dotenv

# Carrega variáveis de ambiente (.env)
load_dotenv()

# Adiciona raiz do projeto ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.billing import asaas_client, config
from modules.billing.plans import PLANS_CATALOG, get_external_reference

def main():
    api_key = config.asaas_api_key()
    api_url = config.asaas_api_url()

    print("=================================================================")
    print("  MARCO ZERO - PROVISIONADOR DE CHECKOUT LINKS ASAAS v2.1")
    print("=================================================================")
    print(f"Ambiente Asaas: {api_url}")

    if not api_key:
        print("\n[ERRO] ASAAS_API_KEY não encontrada no seu arquivo .env!")
        print("Configure ASAAS_API_KEY no .env antes de executar este script.")
        sys.exit(1)

    print("\n1. Consultando Payment Links existentes na sua conta Asaas...")
    existing_by_ref = {}
    try:
        resp = asaas_client.list_payment_links(limit=100)
        items = resp.get("data") or []
        for item in items:
            ref = (item.get("externalReference") or "").strip().lower()
            if ref and not item.get("deleted"):
                existing_by_ref[ref] = item
        print(f"   -> {len(items)} links encontrados ({len(existing_by_ref)} com externalReference ativa).")
    except Exception as exc:
        print(f"\n[ERRO] Falha ao comunicar com a API do Asaas: {exc}")
        sys.exit(1)

    created = []
    reused = []
    env_lines = []

    print("\n2. Processando os 6 planos/ciclos canônicos (Pro, Studio e Partner)...")
    for plan in PLANS_CATALOG:
        pid = plan["id"]
        for cycle, asaas_cycle, value in [
            ("monthly", "MONTHLY", plan["monthly_brl"]),
            ("annual", "YEARLY", plan["annual_total_brl"]),
        ]:
            ext_ref = get_external_reference(pid, cycle)
            env_key = f"ASAAS_CHECKOUT_{pid.upper()}_{cycle.upper()}"
            cycle_label = "Anual" if cycle == "annual" else "Mensal"

            if ext_ref in existing_by_ref:
                link_obj = existing_by_ref[ext_ref]
                url = link_obj.get("url") or ""
                reused.append((plan["name"], cycle_label, ext_ref, url))
                print(f"   [REUTILIZADO] {plan['name']} ({cycle_label}) -> {url}")
            else:
                try:
                    link_obj = asaas_client.create_payment_link(
                        name=f"Marco Zero · {plan['name']} ({cycle_label})",
                        description=f"{plan['tagline']} Ciclo {cycle_label}. Referência: {ext_ref}.",
                        value=value,
                        subscription_cycle=asaas_cycle,
                        billing_type="UNDEFINED",  # Libera Pix Recorrente, Cartão e Boleto
                        external_reference=ext_ref,
                        due_date_limit_days=config.grace_days(),
                    )
                    url = link_obj.get("url") or ""
                    created.append((plan["name"], cycle_label, ext_ref, url))
                    print(f"   [CRIADO COM SUCESSO] {plan['name']} ({cycle_label}) -> {url}")
                except Exception as exc:
                    print(f"   [FALHA] Não foi possível criar link para {ext_ref}: {exc}")
                    url = ""

            env_lines.append(f"{env_key}={url}")

    print("\n=================================================================")
    print("  RESULTADO DO PROVISIONAMENTO")
    print("=================================================================")
    print(f"Links criados agora: {len(created)}")
    print(f"Links já existentes reutilizados: {len(reused)}")
    print("\nCopie e cole as linhas abaixo no seu arquivo .env:\n")
    print("-" * 65)
    for line in env_lines:
        print(line)
    print("-" * 65)
    print("\nApós colar no .env, reinicie seu servidor e os botões de checkout")
    print("estarão 100% ativos na Landing Page e na tela de Planos.")

if __name__ == "__main__":
    main()
