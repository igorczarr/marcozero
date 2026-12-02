"""Sincroniza os Payment Links no Asaas com a tabela oficial v2.3 (Valores Anuais Corrigidos)."""
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from modules.billing import asaas_client, config
from modules.billing.plans import PLANS_CATALOG, get_external_reference


def main() -> None:
    existing_resp = asaas_client.list_payment_links(limit=100)
    existing_by_ref = {}
    for item in existing_resp.get("data") or []:
        ref = (item.get("externalReference") or "").strip().lower()
        if ref and not item.get("deleted"):
            existing_by_ref[ref] = item

    # Remove links mensais obsoletos de pacotes exclusivamente anuais (Consultoria e Partner)
    for obsolete_ref in ("mz_studio_monthly", "mz_partner_monthly"):
        if obsolete_ref in existing_by_ref:
            link = existing_by_ref[obsolete_ref]
            asaas_client.delete_payment_link(link["id"])
            print(f"[REMOVIDO] Link mensal obsoleto {obsolete_ref} (id={link['id']})")

    env_updates = {}
    for plan in PLANS_CATALOG:
        pid = plan["id"]
        cycles = (
            (("annual", "YEARLY", plan["annual_total_brl"]),)
            if plan.get("annual_only")
            else (
                ("monthly", "MONTHLY", plan["monthly_brl"]),
                ("annual", "YEARLY", plan["annual_total_brl"]),
            )
        )
        for cycle, asaas_cycle, value in cycles:
            ext_ref = get_external_reference(pid, cycle)
            env_key = f"ASAAS_CHECKOUT_{pid.upper()}_{cycle.upper()}"
            cycle_label = "Anual" if cycle == "annual" else "Mensal"
            desired_name = f"Marco Zero · {plan['name']} ({cycle_label})"
            desired_desc = f"{plan['tagline']} Ciclo {cycle_label}. Referencia: {ext_ref}."

            if ext_ref in existing_by_ref:
                link_obj = asaas_client.update_payment_link(
                    existing_by_ref[ext_ref]["id"],
                    name=desired_name,
                    description=desired_desc,
                    value=value,
                    subscription_cycle=asaas_cycle,
                    billing_type="UNDEFINED",
                    due_date_limit_days=config.grace_days(),
                )
                action = "ATUALIZADO"
            else:
                link_obj = asaas_client.create_payment_link(
                    name=desired_name,
                    description=desired_desc,
                    value=value,
                    subscription_cycle=asaas_cycle,
                    billing_type="UNDEFINED",
                    external_reference=ext_ref,
                    due_date_limit_days=config.grace_days(),
                )
                action = "CRIADO"

            url = link_obj.get("url") or ""
            env_updates[env_key] = url
            print(f"[{action}] {ext_ref} -> R$ {value:.2f} ({asaas_cycle}) | {url}")

    # Para planos annual_only, garante que STUDIO_MONTHLY / PARTNER_MONTHLY apontem para o link anual (segurança)
    if "ASAAS_CHECKOUT_STUDIO_ANNUAL" in env_updates:
        env_updates["ASAAS_CHECKOUT_STUDIO_MONTHLY"] = env_updates["ASAAS_CHECKOUT_STUDIO_ANNUAL"]
    if "ASAAS_CHECKOUT_PARTNER_ANNUAL" in env_updates:
        env_updates["ASAAS_CHECKOUT_PARTNER_MONTHLY"] = env_updates["ASAAS_CHECKOUT_PARTNER_ANNUAL"]

    env_path = Path(".env")
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    updated_keys = set()
    new_lines = []
    for line in lines:
        stripped = line.strip()
        matched_key = None
        for k in env_updates:
            if stripped.startswith(f"{k}="):
                matched_key = k
                break
        if matched_key:
            new_lines.append(f"{matched_key}={env_updates[matched_key]}")
            updated_keys.add(matched_key)
        else:
            new_lines.append(line)

    for k, v in env_updates.items():
        if k not in updated_keys:
            new_lines.append(f"{k}={v}")

    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    print("[OK] Arquivo .env atualizado com todos os links oficiais.")


if __name__ == "__main__":
    main()
