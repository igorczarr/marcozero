import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy import text

def main():
    print("Iniciando atualização de Módulo 3 Expandido — Verbal Advantage Letter #37...")
    
    with open("scratch/verbal_advantage_m3_user_prompt.txt", "r", encoding="utf-8") as f:
        prompt_raw = f.read()

    # Limpeza de tags
    clean_text = prompt_raw
    if "<USER_REQUEST>" in clean_text:
        clean_text = clean_text.split("<USER_REQUEST>")[1]
    if "</USER_REQUEST>" in clean_text:
        clean_text = clean_text.split("</USER_REQUEST>")[0]

    clean_text = clean_text.strip()
    if clean_text.startswith("Adicione isto:"):
        clean_text = clean_text[len("Adicione isto:"):].strip()

    print(f"Texto do Módulo 3 Expandido: {len(clean_text)} caracteres")

    # Localizadores de seção
    def find_sec(s):
        pos = clean_text.find(s)
        if pos == -1:
            raise ValueError(f"Não foi possível encontrar a seção '{s}'")
        return pos

    s26 = find_sec("# 26. Mecanismo de oferta")
    s27 = find_sec("# 27. Arquitetura de uma oferta atual")
    s28 = find_sec("# 28. Cinco variações de gancho")
    s29 = find_sec("# 29. Dez linhas argumentativas")
    s30 = find_sec("# 30. Linha editorial")
    s31 = find_sec("# 31. Calendário editorial")
    s32 = find_sec("# 32. Arquitetura da oferta original")
    s33 = find_sec("# 33. Garantia e redução de risco")
    s34 = find_sec("# 34. Oferta composta")
    s35 = find_sec("# 35. Template de anúncio longo")
    s38 = find_sec("# 38. Template de carrossel com 12 páginas")
    s39 = find_sec("# 39. Exemplo preenchido para um estúdio de branding")
    s40 = find_sec("# 40. Exemplo preenchido para uma consultoria de comunicação profissional")
    s41 = find_sec("# 41. Matriz de objeções e respostas")
    s42 = find_sec("# 42. Sequência de relacionamento após a solicitação de material")
    s44 = find_sec("# 44. Plano de teste e mensuração")
    s45 = find_sec("# 45. Adaptação por modelo de negócio")
    s47 = find_sec("# 47. Checklist de implementação completa")
    s48 = find_sec("# 48. Síntese operacional")
    s49 = find_sec("# 49. Referência e limites documentais")

    # Derivados
    ganchos_body = clean_text[s28:s29].strip()

    s39_9 = clean_text.find("## 39.9. Carrossel preenchido")
    carrossel_body = (
        clean_text[s38:s39].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B (Carrossel 10 Lâminas)\n\n" +
        clean_text[s39_9:s40].strip()
    )

    s39_7 = clean_text.find("## 39.7. Anúncio preenchido")
    anuncio_body = (
        clean_text[s35:s38].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Estúdio de Branding B2B\n\n" +
        clean_text[s39_7:s39_9].strip() +
        "\n\n---\n\n### Exemplo Prático Aplicado: Consultoria de Comunicação Profissional\n\n" +
        clean_text[s40:s41].strip()
    )

    oferta_body = (
        clean_text[s26:s28].strip() +
        "\n\n---\n\n" +
        clean_text[s32:s35].strip() +
        "\n\n---\n\n" +
        clean_text[s41:s42].strip()
    )

    editorial_body = (
        clean_text[s29:s32].strip() +
        "\n\n---\n\n### Sequência de Relacionamento, Acompanhamento Comercial e Mensuração\n\n" +
        clean_text[s42:s45].strip() +
        "\n\n---\n\n" +
        clean_text[s47:s49].strip()
    )

    print(f"Ganchos (ID 3700): {len(ganchos_body)} chars")
    print(f"Carrosséis (ID 3701): {len(carrossel_body)} chars")
    print(f"Anúncios (ID 3702): {len(anuncio_body)} chars")
    print(f"Oferta (ID 3703): {len(oferta_body)} chars")
    print(f"Linha Editorial (ID 3704): {len(editorial_body)} chars")

    now_utc = datetime.now(timezone.utc).isoformat()

    # 1. Update DB
    with engine.connect() as conn:
        with conn.begin():
            # Update library_item_studies 3419
            # Fetch current metadata_json
            st_meta_row = conn.execute(text("SELECT metadata_json FROM library_item_studies WHERE library_item_id = 3419")).fetchone()
            st_meta = st_meta_row[0] if st_meta_row and st_meta_row[0] else {}
            if isinstance(st_meta, str):
                st_meta = json.loads(st_meta)
            st_meta["module_3_sections"] = 31
            st_meta["module_3_total_words"] = 11880
            st_meta["practical_implementation_version"] = "extended_engineering_v2"
            st_meta["updated_at"] = now_utc

            conn.execute(
                text("""
                    UPDATE library_item_studies
                    SET practical_implementation = :practical_implementation,
                        metadata_json = :metadata_json,
                        updated_at = NOW()
                    WHERE library_item_id = 3419
                """),
                {
                    "practical_implementation": clean_text,
                    "metadata_json": json.dumps(st_meta, ensure_ascii=False)
                }
            )
            print("Atualizado library_item_studies para library_item_id = 3419")

            # Update derivatives
            derivatives_data = [
                (3700, ganchos_body),
                (3701, carrossel_body),
                (3702, anuncio_body),
                (3703, oferta_body),
                (3704, editorial_body),
            ]

            for d_id, d_body in derivatives_data:
                conn.execute(
                    text("""
                        UPDATE library_items
                        SET body_text = :body_text,
                            updated_at = NOW()
                        WHERE id = :id
                    """),
                    {
                        "id": d_id,
                        "body_text": d_body
                    }
                )
                print(f"Atualizado derivado ID {d_id} no banco de dados ({len(d_body)} chars)")

    # 2. Update JSON Catalogs
    cat_paths = [
        "output/swipefile_catalog.json",
        "frontend/public/data/swipefile_catalog.json"
    ]

    for cat_path in cat_paths:
        with open(cat_path, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        # Update item 3419
        item_3419 = next((x for x in catalog if x.get("id") == 3419), None)
        if item_3419:
            item_3419["practical_implementation"] = clean_text
            if "study_metadata" in item_3419 and isinstance(item_3419["study_metadata"], dict):
                item_3419["study_metadata"]["module_3_sections"] = 31
                item_3419["study_metadata"]["module_3_total_words"] = 11880
                item_3419["study_metadata"]["practical_implementation_version"] = "extended_engineering_v2"
            print(f"Atualizado item 3419 em {cat_path}")
        else:
            print(f"[AVISO] Item 3419 não encontrado em {cat_path}")

        # Update derivatives in catalog
        d_dict = {
            3700: ganchos_body,
            3701: carrossel_body,
            3702: anuncio_body,
            3703: oferta_body,
            3704: editorial_body,
        }

        for item in catalog:
            i_id = item.get("id")
            if i_id in d_dict:
                item["body_text"] = d_dict[i_id]
                item["full_text"] = d_dict[i_id]
                print(f"Atualizado derivado {i_id} em {cat_path} ({len(d_dict[i_id])} chars)")

        with open(cat_path, "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, indent=2)
        print(f"Salvo {cat_path} com sucesso.")

    print("\nAtualização e sincronização concluídas com sucesso!")

if __name__ == "__main__":
    main()
