import os
import sys
import json
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from database.connection import engine
from sqlalchemy.orm import sessionmaker
from database.marco_zero_models import LibraryItem, LibraryItemStudy

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

LETTER_TEXT = """# NEWSWEEK LETTER #2
**117 East Third Street · Dayton, Ohio 45402**

Prezado leitor,

Se a lista na qual encontrei seu nome serve como indicação, esta não é a primeira — nem será a última — carta de assinatura que você receberá. Francamente, sua educação e sua renda o distinguem da população em geral e fazem de você um prospect altamente qualificado para tudo, desde revistas até fundos mútuos.

Sem dúvida, você já ouviu de tudo a respeito de promessas e brindes. Não tentarei superar nenhum deles.

Tampouco insultarei sua inteligência.

Se você assinar a Newsweek, não ficará rico rapidamente. Não deixará seus amigos e colegas de negócios boquiabertos com observações espirituosas e comentários sábios depois que seu primeiro exemplar da Newsweek chegar. (Sua conversa se beneficiará de uma compreensão melhor dos acontecimentos e das forças que moldam nossa época, mas isso é tudo. Sagacidade e sabedoria são dons que nenhuma revista pode conceder.) E, caso alcance maior sucesso profissional ou empresarial durante o período da sua assinatura, deverá agradecer à sua própria capacidade natural e à boa sorte por isso — não à Newsweek.

O que, então, a Newsweek pode fazer por você?

A resposta depende do tipo de pessoa que você é.

Se você não é curioso sobre o que acontece além do seu círculo imediato de preocupações diárias... se fica rapidamente entediado quando o assunto de uma conversa deixa de ser sua casa, seu carro, suas ambições... se pouco se importa com o que acontece em Washington ou em Wall Street, em Londres ou em Moscou... então esqueça a Newsweek. Ela não poderá fazer absolutamente nada por você.

Por outro lado, se você é o tipo de pessoa que gostaria de acompanhar os assuntos nacionais e internacionais, a ciência espacial e nuclear, as artes — mas não pode dedicar horas a isso... se está genuinamente interessado no que acontece com os outros membros da humanidade... se reconhece o quanto estão em jogo para você as decisões tomadas em Washington e Wall Street, em Londres e Moscou...

então a Newsweek pode muito bem ser o pequeno investimento mais inteligente que você poderá fazer nas próximas semanas.

Por apenas 11 centavos por semana, como assinante da Newsweek, seu interesse pelos assuntos nacionais e internacionais será atendido por mais de 200 repórteres de primeira linha, aqui e em todo o mundo.

Toda semana, você lerá os fatos mais significativos, selecionados pelos editores da Newsweek a partir dos despachos diários desses profissionais.

Você receberá os fatos. Sem parcialidade. Sem distorções.

Respeitamos seu direito de formar sua própria opinião.

Na movimentada arena política, nas próximas semanas, você lerá sobre:
- **JOHNSON** — Como os gastos do governo com os programas da Grande Sociedade afetarão a economia do país?
- **POLÍTICA EXTERNA** — Que acordo é possível no Vietnã? Qual será o papel dos budistas, do Exército e do Viet Cong?
- **AS QUESTÕES EM DEBATE** — Nossa posição em relação à China Vermelha. As crises internas nos direitos civis, na educação e na guerra contra a pobreza! Quais são as melhores soluções?

Você permanecerá atualizado sobre os acontecimentos no cenário mundial enquanto os dirigentes do Kremlin lidam com a agitação nos países-satélites e com a tentativa de Pequim de dominar os assuntos do mundo comunista... enquanto a Europa Ocidental desenvolve novos vínculos econômicos e compete cada vez mais nos mercados mundiais... e enquanto o caos e a instabilidade se espalham pela África e pelo Sudeste Asiático.

Você também acompanhará as últimas descobertas nos fascinantes campos da ciência espacial e nuclear.

Seja uma reportagem sobre uma missão espacial tripulada à Lua ou sobre a abertura de um novo capítulo na utilização pacífica da fissão atômica, você aprenderá os fatos essenciais — em linguagem clara e acessível — por meio da seção regular de Ciência e Espaço da Newsweek.

O fascinante mundo das artes será analisado e apresentado antecipadamente para você na Newsweek.

Seja qual for seu interesse — livros ou balé, pintura ou teatro, cinema ou música —, ou todos eles, você encontrará uma cobertura completa e equilibrada na Newsweek.

Assine agora e você lerá sobre:
Prêmios internacionais de cinema... exposições de arte controversas no Museu de Arte Moderna de Nova York ou nas grandes galerias da Europa... triunfantes turnês de concertos realizadas por virtuoses famosos... estreias glamorosas dentro e fora da Broadway... além de entrevistas reveladoras com personalidades marcantes — escritores, primeiras-damas da ópera, atores e músicos.

E você também receberá informações sobre os acontecimentos nos mundos dos Negócios e das Finanças.
(O que esperar agora da produção de aço e das vendas de automóveis? Como o mercado reagirá?)
... Educação e Religião (Mais ensino por meio de máquinas? Maior cooperação entre diferentes religiões?)
... Ciência e Medicina (Novas descobertas revolucionárias nas pesquisas sobre câncer e artrite?)
... Esportes e Rádio e Televisão (Padrões de qualidade mais elevados? Menos violência em ambos?)

EXPERIMENTE a Newsweek.

Experimente agora, por esta tarifa especial de introdução:
**27 semanas de Newsweek por apenas US$ 2,97.**
Isso representa apenas 11 centavos por semana — pouco mais de 1 centavo e meio por dia!

E experimente com esta garantia:
Se, depois de examinar alguns exemplares em sua própria casa, você não concordar que a Newsweek atende aos seus interesses por notícias e informações, receberá prontamente o reembolso referente aos exemplares que ainda não tiverem sido enviados.

Um formulário de pedido está incluído, juntamente com um envelope de devolução com postagem já paga.

Rubrique e devolva o formulário de pedido hoje mesmo.
Enviaremos a cobrança posteriormente, caso assim prefira.

Atenciosamente,
S. Arthur Dembner
Diretor de Circulação
SAD/sj"""

STUDY_TEXT = """## Debriefing Estratégico — Newsweek Letter #2
**AWAI Direct Mail Hall of Fame · Análise de Copywriting e Arquitetura Persuasiva**

### Tese Central da Carta
**Reduzir deliberadamente as próprias promessas (Achilles Heel Copy) e selecionar rigorosamente o público (Velvet Cord) para explodir a credibilidade e a conversão de uma oferta simples.**

Enquanto a *The Economist #7* vende pertencimento ao círculo do poder e da alta renda, a *Newsweek #2* constrói sua força desarmando o ceticismo do leitor: ela recusa fazer promessas mirabolantes, não promete enriquecimento nem genialidade instantânea, e afirma com franqueza que, se o leitor não for curioso sobre o mundo exterior, a revista não servirá para nada.

---

### 1. Diagnóstico da Peça: O que a Newsweek Realmente Vende?

| Camada | Construção da Newsweek |
| :--- | :--- |
| **Produto físico** | Revista semanal de notícias |
| **Entrega operacional** | Jornalismo produzido por mais de 200 repórteres de primeira linha |
| **Funcionalidade** | Seleção, curadoria e organização dos fatos mais significativos da semana |
| **Benefício funcional** | Manter-se informado sem dedicar horas diárias à pesquisa |
| **Benefício intelectual** | Compreender acontecimentos nacionais e internacionais com fatos sem viés |
| **Benefício social** | Conversas mais ricas e repertório afiado em reuniões e jantares |
| **Benefício identitário** | Ser uma pessoa culta, curiosa e intelectualmente engajada com o mundo |

A promessa não é enriquecer ou garantir sucesso profissional: é **ajudar pessoas genuinamente interessadas no mundo a permanecerem informadas com economia de tempo e dinheiro**.

---

### 2. A Arquitetura Persuasiva: Os 11 Movimentos da Peça

1. **Flattery Lead (Abertura de Reconhecimento):** Valida a educação e renda do leitor a partir da própria lista de envio.
2. **Acknowledgment (Reconhecimento da Saturação Comercial):** Admite que o leitor é bombardeado por cartas e promessas vazias.
3. **Achilles Heel Copy (Humildade Estratégica):** Declara explicitamente o que a Newsweek NÃO fará por ele (não traz riqueza rápida nem sagacidade mágica).
4. **Secret of the Velvet Cord (O Cordão de Veludo):** Convida quem não é curioso pelo mundo a descartar a carta ("esqueça a Newsweek").
5. **Core Promise (Promessa Central Realista):** O pequeno investimento mais inteligente para quem quer acompanhar o mundo sem perder horas.
6. **Authority by Capability (Autoridade Operacional):** Mais de 200 repórteres no mundo sintetizando fatos sem distorção.
7. **Proof by Specificity (Demonstração Concreta):** Lista detalhada de pautas (Vietnã, Guerra Fria, missão tripulada à Lua, cura do câncer, artes e Broadway).
8. **Breadth of Benefits:** Cobertura de múltiplos interesses sem exigir esforço excessivo do leitor.
9. **Simple Offer & Price Partitioning:** 27 semanas por US$ 2,97 (desdobrados em apenas 11¢ por semana / 1,5¢ por dia).
10. **Risk Reversal (Garantia de Reembolso Proporcional):** Devolução do valor dos exemplares restantes caso não atenda aos interesses.
11. **Frictionless CTA (Chamada Operacional de Baixo Atrito):** Rubrique o cartão, envelope pré-pago e opção de cobrança posterior ("bill me later").

---

### 3. As Duas Grandes Inovações Psicológicas

#### A. Achilles Heel Copy (Credibilidade por Concessão)
Quando uma oferta promete tudo, o leitor desconfia de tudo. Ao reconhecer espontaneamente as limitações e afirmar com todas as letras: *"Se você assinar a Newsweek, não ficará rico rapidamente... sagacidade e sabedoria são dons que nenhuma revista pode conceder"*, o redator remove o cinismo do leitor. As promessas que vêm a seguir tornam-se 100% críveis.

#### B. Secret of the Velvet Cord (O Cordão de Veludo)
Em vez de implorar para que todos comprem, o redator estica um cordão de veludo na entrada:
- **Desqualificação:** *"Se você não é curioso sobre o que acontece além do seu círculo imediato... esqueça a Newsweek. Ela não poderá fazer nada por você."*
- **Qualificação:** *"Por outro lado, se você é o tipo de pessoa que quer acompanhar ciência, artes e geopolítica, mas não tem horas para isso... então este é o investimento mais inteligente que você fará."*
O leitor se autoqualifica mentalmente: *"Esse sou eu!"*.

---

### 4. Newsweek #2 versus The Economist #7

| Elemento | The Economist #7 | Newsweek #2 |
| :--- | :--- | :--- |
| **Grande Ideia** | Ingressar no círculo restrito do poder | Atualizar-se com inteligência sem perder tempo |
| **Mecanismo Central** | Inner Circle + Exclusividade (Golden Thread) | Velvet Cord + Achilles Heel Copy |
| **Tom de Voz** | Sofisticado, institucional e aspiracional | Franco, íntimo e direto |
| **Autoridade** | Reputação externa (WSJ, NYT, Time) | Capacidade operacional (200 repórteres) |
| **Formato da Oferta** | 3 edições grátis + 30 pagas (Up-Front Deal) | 27 semanas por US$ 2,97 (Price Partitioning) |
| **Psicologia** | Aspiração de status e pertencimento | Coerência com a autoimagem do leitor curioso |

---

### 5. Framework de Implementação para Negócios Modernos

| Elemento Clássico | Aplicação Prática (Agências, Consultorias, SaaS e Infoprodutos) |
| :--- | :--- |
| **Flattery Lead** | Reconhecer o perfil maduro do prospect a partir de um critério real (ex: volume de faturamento ou tempo de mercado). |
| **Anti-Hype** | Desarmar o mercado: *"Não vamos prometer faturamento de 7 dígitos em 30 dias nem viralização mágica"*. |
| **Achilles Heel** | Limitar o escopo: explicar exatamente o que a solução não faz para blindar a confiança no que ela efetivamente resolve. |
| **Velvet Cord** | *"Se você busca apenas um 'hacker de crescimento' sem processos internos, nosso serviço não é para você."* |
| **Price Partitioning** | Apresentar o investimento dividido por dia ou por projeto (ex: *"Menos de R$ 9 por dia para ter uma equipe completa de inteligência"*). |
| **Low-Friction CTA** | Reduzir campos de formulário, oferecer início imediato com faturamento posterior e onboarding sem atrito. |

---

### Ficha de Arquivo — Copywriting Histórico
- **Peça:** Newsweek Letter #2 (AWAI Direct Mail Hall of Fame · Páginas 3–5)
- **Autor/Emissor:** S. Arthur Dembner / Newsweek
- **Público:** Profissionais e leitores cultos com alta demanda de tempo
- **Grande Ideia:** Acompanhar o mundo sem dedicar horas diárias à garimpagem de notícias
- **Mecanismos Mestres:** *Secret of the Velvet Cord* & *Achilles Heel Copy*
- **Nota Estratégica:** 9.0/10 (Referência absoluta em anti-hype e credibilidade por humildade)"""

PRACTICAL_IMPL = """### Framework Operacional — Anti-Hype & Velvet Cord (Newsweek #2)

1. **Reconhecimento Fundamentado (Flattery Lead):**
   - Elogie o prospect com base em dados concretos de perfil (cargo, segmento, porte), nunca com adulação vazia.
2. **Reconhecimento da Saturação (Anti-Hype):**
   - Admita que ele já ouviu promessas exageradas e que você não insultará a inteligência dele tentando superá-las.
3. **Humildade Estratégica (Achilles Heel):**
   - Diga o que seu produto/serviço NÃO faz. Negar resultados fantasiosos valida a promessa central.
4. **O Cordão de Veludo (Velvet Cord):**
   - Divida a sala: desqualifique com firmeza quem não tem o perfil adequado; faça o cliente ideal se autoidentificar com orgulho.
5. **Especificidade e Prova Operacional:**
   - Mostre os bastidores técnicos (número de especialistas, processos de curadoria, rotinas de validação).
6. **Desdobramento de Preço (Price Partitioning):**
   - Comunique o investimento em frações diárias comparáveis a despesas triviais."""

def main():
    db = SessionLocal()
    try:
        item = db.query(LibraryItem).filter(LibraryItem.id == 3406).first()
        if not item:
            print("[ERRO] Item 3406 não encontrado")
            return

        print(f"Atualizando item {item.id}: {item.title}")
        item.body_text = LETTER_TEXT.strip()
        item.original_author = "S. Arthur Dembner / Newsweek"
        item.updated_at = datetime.now(timezone.utc)

        meta = dict(item.metadata_json or {})
        meta["commented_study"] = STUDY_TEXT.strip()
        meta["practical_implementation"] = PRACTICAL_IMPL.strip()
        meta["author"] = "S. Arthur Dembner / Newsweek"
        meta["source_letter_title"] = "NEWSWEEK LETTER #2"
        item.metadata_json = meta

        study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item.id).first()
        if not study:
            study = LibraryItemStudy(
                library_item_id=item.id,
                title="Debriefing Estratégico — Newsweek Letter #2",
                study_text=STUDY_TEXT.strip(),
                practical_implementation=PRACTICAL_IMPL.strip(),
                actionable_steps=[
                    "Utilizar Achilles Heel Copy para desarmar desconfiança negando promessas exageradas do nicho",
                    "Aplicar o Secret of the Velvet Cord dividindo a audiência entre inadequados e qualificados",
                    "Apresentar a autoridade por capacidade operacional e volume de apuração de bastidores",
                    "Traduzir o valor da oferta em frações diárias e semanais (Price Partitioning)",
                    "Facilitar o fechamento com CTA de baixíssima fricção e opção de cobrança posterior"
                ],
                key_takeaways=[
                    "Reduzir deliberadamente a promessa aumenta a credibilidade e a conversão",
                    "O Cordão de Veludo faz o cliente ideal se autoidentificar com orgulho intelectual",
                    "Respeitar a inteligência do comprador é uma arma de vendas diferenciada",
                    "Especificidade de pautas futuras torna o produto tangível antes da compra"
                ],
                framework_breakdown={
                    "hook": "Flattery Lead fundamentado + Acknowledgment da saturação de promessas de mercado",
                    "bridge": "Achilles Heel Copy (o que a revista NÃO faz) + Velvet Cord (se não for curioso, esqueça)",
                    "body": "Promessa central realista + 200 repórteres + Visualização de pautas específicas (geopolítica, ciência, artes)",
                    "close": "Oferta de 27 semanas por US$ 2,97 (11¢/semana) + Garantia proporcional + Cartão pré-pago"
                },
                target_niches=["Serviços Profissionais", "Agências & Consultorias", "SaaS B2B", "Newsletters & Assinaturas", "Educação Prática"],
                metadata_json={}
            )
            db.add(study)
        else:
            study.title = "Debriefing Estratégico — Newsweek Letter #2"
            study.study_text = STUDY_TEXT.strip()
            study.practical_implementation = PRACTICAL_IMPL.strip()
            study.actionable_steps = [
                "Utilizar Achilles Heel Copy para desarmar desconfiança negando promessas exageradas do nicho",
                "Aplicar o Secret of the Velvet Cord dividindo a audiência entre inadequados e qualificados",
                "Apresentar a autoridade por capacidade operacional e volume de apuração de bastidores",
                "Traduzir o valor da oferta em frações diárias e semanais (Price Partitioning)",
                "Facilitar o fechamento com CTA de baixíssima fricção e opção de cobrança posterior"
            ]
            study.key_takeaways = [
                "Reduzir deliberadamente a promessa aumenta a credibilidade e a conversão",
                "O Cordão de Veludo faz o cliente ideal se autoidentificar com orgulho intelectual",
                "Respeitar a inteligência do comprador é uma arma de vendas diferenciada",
                "Especificidade de pautas futuras torna o produto tangível antes da compra"
            ]
            study.framework_breakdown = {
                "hook": "Flattery Lead fundamentado + Acknowledgment da saturação de promessas de mercado",
                "bridge": "Achilles Heel Copy (o que a revista NÃO faz) + Velvet Cord (se não for curioso, esqueça)",
                "body": "Promessa central realista + 200 repórteres + Visualização de pautas específicas (geopolítica, ciência, artes)",
                "close": "Oferta de 27 semanas por US$ 2,97 (11¢/semana) + Garantia proporcional + Cartão pré-pago"
            }
            study.target_niches = ["Serviços Profissionais", "Agências & Consultorias", "SaaS B2B", "Newsletters & Assinaturas", "Educação Prática"]
            study.updated_at = datetime.now(timezone.utc)

        db.commit()
        print("Banco de dados atualizado com sucesso!")

        # Atualizar catálogos JSON
        for cpath in ['output/swipefile_catalog.json', 'frontend/public/data/swipefile_catalog.json']:
            if os.path.exists(cpath):
                with open(cpath, 'r', encoding='utf-8') as f:
                    cat = json.load(f)
                
                updated_count = 0
                for c_item in cat:
                    if c_item.get('source_file') == '4.2. Newsweek_PTBR (1).pdf' or 'Newsweek' in c_item.get('title', ''):
                        if c_item.get('category') == 'Hall da Fama' or c_item.get('item_type') == 'letter':
                            c_item['full_text'] = LETTER_TEXT.strip()
                            c_item['commented_study'] = STUDY_TEXT.strip()
                            c_item['practical_implementation'] = PRACTICAL_IMPL.strip()
                            c_item['author'] = "S. Arthur Dembner / Newsweek"
                            updated_count += 1
                
                with open(cpath, 'w', encoding='utf-8') as f:
                    json.dump(cat, f, ensure_ascii=False, indent=2)
                print(f"Arquivo {cpath} atualizado! ({updated_count} registro modificado)")

    finally:
        db.close()

if __name__ == '__main__':
    main()
