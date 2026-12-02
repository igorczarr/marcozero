"""
MARCO ZERO — Catálogo Mestre Canônico de 16 Macro-Nichos × 148 Subnichos e Resolvedor Semântico `"Outro"` (`taxonomy.py`).

Entrega central do Sprint S4:
1. Define os **16 Macro-Nichos** e **148 Subnichos** com regras regulatórias reais, ciclo de venda padrão,
   tag sazonal do calendário, faixas típicas de ticket, clichês do Oceano Vermelho e bônus/garantias usuais.
2. Popula de forma idempotente `prisma_taxonomy_nodes` e o Pré-Estudo base em `prisma_subniche_dossiers`.
3. Resolve de forma inteligente a opção `"Outro"` (`resolve_or_register_subniche`):
   - Se a descrição digitada pelo cliente tiver alta equivalência semântica (`cos_sim >= 0.86` ou alias canônico)
     com um subnicho já existente, reaproveita-o imediatamente sem duplicar nem gastar tokens extras.
   - Se for um subnicho genuinamente inédito, registra em `prisma_taxonomy_nodes` (`status='learned_custom'`)
     e cria seu `PrismaSubnicheDossier` dedicado, promovendo-o ao catálogo público (`canonical`) quando atingir
     `>= 2` estudos validados!
"""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

import database.models  # noqa: F401
from database.marco_zero_models import PrismaSubnicheDossier, PrismaTaxonomyNode
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

logger = logging.getLogger("prisma.taxonomy")


def slugify_tax(text: str) -> str:
    norm = unicodedata.normalize("NFKD", (text or "").strip().lower())
    asc = norm.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "_", asc).strip("_")
    return slug[:96] or "outro_personalizado"


def _norm_txt(text: str) -> str:
    norm = unicodedata.normalize("NFKD", (text or "").strip().lower())
    asc = norm.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9\s]+", " ", asc).strip()


# =========================================================================
# CATÁLOGO MESTRE: 16 MACRO-NICHOS × 148 SUBNICHOS CANÔNICOS
# =========================================================================

CANONICAL_MACROS: Tuple[Dict[str, Any], ...] = (
    {
        "slug": "saude_medicina",
        "name": "Saúde & Medicina",
        "regulatory_body": "CFM / ANVISA (Resolução CFM nº 2.336/2023)",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "saude_bem_estar",
        "sophistication_stage": 4,
        "price_bands": ["Consulta R$ 400–R$ 1.200", "Protocolos/Cirurgias R$ 4.000–R$ 45.000"],
        "porter_summary": "Alta barreira regulatória de entrada, mas comoditização severa via planos de saúde e clínicas populares; poder migra para médicos com protocolo clínico autoral e pré-consulta educativa.",
        "red_ocean_promises": [
            "Atendimento humanizado e individualizado",
            "Tecnologia de ponta com equipe multidisciplinar",
            "Cuidando da sua saúde de forma integral",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Retorno incluso em 30 dias", "Canal direto de dúvidas pós-consulta", "Guia nutricional/pré-exame"],
            "ethical_guarantees": ["Transparência de conduta baseada em diretrizes médicas (CFM veda promessa de resultado garantido)"],
        },
        "subniches": (
            ("dermatologia_clinica_cosmiatria", "Dermatologia Clínica & Cosmiatria Médica", ["dermato", "pele", "melasma", "acne", "rejuvenescimento medico"]),
            ("tricologia_transplante_capilar", "Tricologia Médica & Transplante Capilar", ["queda de cabelo", "calvicie", "implante capilar", "fue"]),
            ("cirurgia_plastica", "Cirurgia Plástica Estética & Reparadora", ["plastica", "lipo", "rinoplastia", "mamoplastia", "abdominoplastia"]),
            ("nutrologia_emagrecimento_hormonal", "Nutrologia, Endocrinologia & Emagrecimento Médico", ["endocrino", "nutrologo", "metabolismo", "reposicao hormonal", "obesidade"]),
            ("ortopedia_medicina_esportiva_dor", "Ortopedia, Medicina Esportiva & Tratamento da Dor", ["ortopedista", "joelho", "coluna", "infiltracao", "medicina regenerativa"]),
            ("cardiologia_checkup_longevidade", "Cardiologia, Check-up Executivo & Longevidade", ["cardiologista", "hipertensao", "medicina preventiva", "envelhecimento saudavel"]),
            ("ginecologia_obstetricia_fertilidade", "Ginecologia, Obstetrícia & Reprodução Humana", ["ginecologista", "fiv", "endometriose", "menopausa", "parto"]),
            ("psiquiatria_neurologia_sono", "Psiquiatria, Neurologia & Medicina do Sono", ["psiquiatra", "neurologista", "insonia", "tdah adulto", "ansiedade medica"]),
            ("pediatria_desenvolvimento_infantil", "Pediatria, Hebiatria & Puericultura", ["pediatra", "introducao alimentar", "recem nascido", "alergia infantil"]),
            ("oftalmologia_cirurgia_refrativa", "Oftalmologia, Retina & Cirurgia Refrativa/Catarata", ["oftalmologista", "miopia", "catarata", "laser ocular"]),
            ("vascular_urologia_otorrino_gastro", "Angiologia/Vascular, Urologia, Otorrino & Gastro", ["varizes", "lipedema", "urologista", "otorrino", "gastroenterologista"]),
            ("geriatria_reumatologia_cuidados_paliativos", "Geriatria, Reumatologia, Dor Crônica & Cuidados Paliativos", ["geriatra", "reumatologista", "fibromialgia", "envelhecimento ativo"]),
            ("medicina_funcional_integrativa_estilo_vida", "Medicina do Estilo de Vida, Funcional & Integrativa Baseada em Evidências", ["medicina estilo de vida", "checkup metabolico", "inflamacao cronica"]),
        ),
    },
    {
        "slug": "odontologia",
        "name": "Odontologia",
        "regulatory_body": "CFO (Código de Ética Odontológica)",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "saude_bem_estar",
        "sophistication_stage": 4,
        "price_bands": ["Avaliação Digital R$ 250–R$ 600", "Reabilitação/Lentes/Implantes R$ 5.000–R$ 38.000"],
        "porter_summary": "Guerra sangrenta de franquias populares no topo de busca; pacientes de alto ticket têm pavor de desgaste dentário irreversível e sorriso artificial ('dente de teclado').",
        "red_ocean_promises": [
            "Transforme seu sorriso em poucas sessões",
            "Avaliação sem compromisso com scanner 3D",
            "Sorriso dos sonhos com condições facilitadas",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Simulação Mock-Up 3D reversível antes do preparo", "Kit de manutenção profilática", "Placa miorrelaxante de proteção"],
            "ethical_guarantees": ["Previsibilidade estética aprovada em teste físico (Mock-Up) antes de qualquer intervenção"],
        },
        "subniches": (
            ("odontologia_estetica_lentes_biomimetica", "Odontologia Estética, Lentes & Reabilitação Biomimética", ["lente de contato dental", "faceta resina", "porcelana", "desgaste dentario", "sorriso natural"]),
            ("implantodontia_protese_carga_imediata", "Implantodontia, Prótese Protocolo & Carga Imediata", ["implante dentario", "protese fixa", "protocolo sobre implante", "enxerto osseo"]),
            ("ortodontia_alinhadores_invisiveis", "Ortodontia Digital & Alinhadores Invisíveis", ["invisalign", "alinhador transparente", "aparelho ortodontico", "oclusao"]),
            ("harmonizacao_orofacial_odontologica", "Harmonização Orofacial (HOF) na Odontologia", ["hof", "toxina botulinica odonto", "preenchimento labial", "bioestimulador facial"]),
            ("odontopediatria_ortopedia_infantil", "Odontopediatria & Ortopedia Funcional dos Maxilares", ["dentista infantil", "odontopediatra", "freio lingual", "aparelho infantil"]),
            ("endodontia_periodontia_dtm_bruxismo", "Endodontia Microscópica, Periodontia & DTM/Bruxismo", ["canal sem dor", "retracao gengival", "gengivoplastia", "bruxismo", "dor atm"]),
            ("cirurgia_bucomaxilofacial", "Cirurgia Bucomaxilofacial & Ortognática", ["siso incluso", "cirurgia ortognatica", "bucomaxilo"]),
            ("clinica_odontologica_multidisciplinar", "Clínicas Odontológicas Multidisciplinares & Gestão Odonto", ["clinica odontologica", "consultorio dentario", "checkup odontologico"]),
        ),
    },
    {
        "slug": "psicologia_integrativa",
        "name": "Psicologia, Nutrição, Fisio & Saúde Integrativa",
        "regulatory_body": "CRP / CFN / COFFITO / CFFa",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "saude_bem_estar",
        "sophistication_stage": 3,
        "price_bands": ["Sessão Avulsa R$ 180–R$ 550", "Planos Trimestrais/Semestrais R$ 1.500–R$ 6.000"],
        "porter_summary": " Excesso de profissionais vendendo hora avulsa barata; vencem os que estruturam programas de acompanhamento por condição específica sem violar limites éticos.",
        "red_ocean_promises": [
            "Espaço seguro de escuta sem julgamentos",
            "Dieta sem terrorismo nutricional e sem passar fome",
            "Reabilitação completa para viver sem dor",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Diário prático de sintomas/hábitos", "Aplicativo de acompanhamento entre sessões", "Material de apoio familiar"],
            "ethical_guarantees": ["Reavaliação estruturada de evolução clínica a cada 30 dias"],
        },
        "subniches": (
            ("psicologia_clinica_ansiedade_burnout", "Psicologia Clínica (TCC, Ansiedade, Burnout & Relacionamentos)", ["psicologo", "terapia online", "tcc", "burnout", "crise de ansiedade"]),
            ("psicanalise_psicoterapia_profunda", "Psicanálise, Junguiana & Psicoterapia de Profundidade", ["psicanalista", "inconsciente", "analise pessoal", "autoconhecimento"]),
            ("neuropsicologia_avaliacao_tdah_tea", "Neuropsicologia, Avaliação de TDAH/TEA & Psicopedagogia", ["avaliacao neuropsicologica", "laudo tdah", "autismo", "psicopedagoga"]),
            ("nutricao_emagrecimento_saude_mulher", "Nutrição de Emagrecimento Feminino, SOP & Saúde Intestinal", ["nutricionista emagrecimento", "lipedema nutricao", "intestino", "menopausa nutricao"]),
            ("nutricao_esportiva_hipertrofia", "Nutrição Esportiva, Hipertrofia & Performance", ["nutricionista esportivo", "composicao corporal", "atletas"]),
            ("fisioterapia_ortopedica_coluna_joelho", "Fisioterapia Ortopédica, Quiropraxia & Osteopatia", ["fisioterapeuta", "hernia de disco", "quiropraxia", "osteopatia", "reabilitacao"]),
            ("fisioterapia_pelvica_pilates_clinico", "Fisioterapia Pélvica, Obstétrica & Pilates Clínico", ["fisio pelvica", "incontinencia", "gestante", "pilates terapeutico"]),
            ("fonoaudiologia_terapia_ocupacional", "Fonoaudiologia, Voz, Fala Infantil & Terapia Ocupacional", ["fonoaudiologa", "atraso de fala", "integracao sensorial", "seletividade alimentar"]),
            ("terapias_integrativas_acupuntura", "Acupuntura, Medicina Tradicional Chinesa, Ayurveda & Integrativas", ["acupuntura", "ayurveda", "fitoterapia", "medicina integrativa"]),
        ),
    },
    {
        "slug": "beleza_estetica",
        "name": "Beleza, Estética & Cosméticos",
        "regulatory_body": "ANVISA / Vigilância Sanitária",
        "default_sales_cycle": "sazonal",
        "calendar_tag": "beleza_estetica",
        "sophistication_stage": 4,
        "price_bands": ["Procedimento R$ 250–R$ 2.500", "Protocolos Faciais/Corporais R$ 1.800–R$ 12.000"],
        "porter_summary": "Promoções predatórias de pacotes em clínicas de esquina geram desconfiança; consumidoras premium buscam naturalidade ('quiet beauty'), biossegurança e manutenção recorrente.",
        "red_ocean_promises": [
            "Realce sua beleza natural com autoestima",
            "Promoção relâmpago de botox e limpeza de pele",
            "Os melhores equipamentos do mercado",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Análise dérmica digital", "Rotina home-care personalizada", "Sessão de retorno e ajuste"],
            "ethical_guarantees": ["Produtos originais lacrados com rastreio de lote ANVISA aberto na frente da cliente"],
        },
        "subniches": (
            ("clinica_estetica_facial_corporal_laser", "Clínicas de Estética Avançada, Laser & Bioestimuladores", ["estetica facial", "estetica corporal", "ultraformer", "lavieen", "flacidez"]),
            ("harmonizacao_biomedicina_farmacia_estetica", "Biomedicina & Farmácia Estética (Harmonização Facial/Glútea)", ["biomedica esteta", "preenchimento", "harmonizacao glutea", "fios pdo"]),
            ("salao_beleza_colorimetria_terapia_capilar", "Salões Premium, Mechas, Colorimetria & Terapia Capilar", ["cabeleireiro", "loiro saudavel", "visagismo feminino", "cronograma capilar"]),
            ("barbearia_visagismo_clube_assinatura", "Barbearias Modernas, Visagismo Masculino & Assinatura", ["barbearia", "barba", "corte masculino", "clube da barba"]),
            ("sobrancelhas_micropigmentacao_cilios", "Sobrancelhas, Micropigmentação Labial/Fios & Lash Design", ["nanoblading", "micropigmentacao", "extensao de cilios", "brow lamination"]),
            ("manicure_nail_design_podologia", "Nail Design, Unhas em Gel/Fibra & Podologia Clínica", ["alongamento de unhas", "esmalteria", "podologia", "unha encravada"]),
            ("spa_urbano_massoterapia_pos_operatorio", "Spas Urbanos, Drenagem Linfática & Fibrose Pós-Operatório", ["spa", "drenagem", "pos operatorio plastica", "massagem relaxante"]),
            ("marca_skincare_cosmeticos_perfumaria", "Marcas de Skincare, Dermocosméticos, Maquiagem & Perfumaria", ["skincare autoral", "cosmeticos naturais", "perfumaria nicho", "serum"]),
            ("protocolos_lipedema_remodelacao_corporal", "Estética Especializada em Lipedema, Celulite & Remodelação Corporal", ["tratamento estetico lipedema", "remodelacao corporal", "criolipolise"]),
            ("maquiagem_social_noivas_consultoria_imagem", "Maquiagem Profissional, Beleza de Noivas, Coloração Pessoal & Consultoria de Imagem", ["coloracao pessoal", "consultora de imagem e estilo", "maquiadora noivas"]),
        ),
    },
    {
        "slug": "fitness_esporte",
        "name": "Fitness, Esporte & Performance Física",
        "regulatory_body": "CREF / CONFEF",
        "default_sales_cycle": "recorrencia",
        "calendar_tag": "saude_bem_estar",
        "sophistication_stage": 4,
        "price_bands": ["Mensalidade/Consultoria R$ 150–R$ 900/mês", "Programas Premium R$ 1.500–R$ 5.000"],
        "porter_summary": "Alta taxa de desistência no 2º mês e competição com apps baratos e academias low-cost; retenção depende de pertencimento comunitário, progressão mensurável e treinos adaptados à rotina real.",
        "red_ocean_promises": [
            "Secar barriga em 21 dias sem sair de casa",
            "Treino personalizado para seus objetivos",
            "Vem pro time mudar seu shape",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Avaliação biomecânica por vídeo", "Guia de substituições práticas para viagens", "Comunidade de check-in semanal"],
            "ethical_guarantees": ["Garantia incondicional de adaptação de 7/14 dias ou ajuste integral de planilha"],
        },
        "subniches": (
            ("personal_trainer_consultoria_online", "Personal Trainer Presencial & Consultoria de Treino Online", ["personal trainer", "consultoria fitness", "treino hipertrofia", "emagrecimento treino"]),
            ("academias_studios_boutique_funcional", "Academias, Studios Boutique & Treinamento Funcional", ["studio funcional", "academia bairro", "small group training"]),
            ("crossfit_crosstraining_weightlifting", "Boxes de CrossFit, CrossTraining & LPO", ["crossfit", "wod", "condicionamento metabolico"]),
            ("assessoria_corrida_triathlon_ciclismo", "Assessoria de Corrida de Rua, Maratona, Triathlon & Ciclismo", ["corrida de rua", "meia maratona", "ironman", "planilha de corrida"]),
            ("artes_marciais_jiujitsu_muaythai", "Academias de Jiu-Jitsu, Muay Thai, Boxe & Defesa Pessoal", ["bjj", "jiu jitsu", "arte marcial", "boxe executivo"]),
            ("arenas_beachtennis_padel_tenis", "Arenas de Beach Tennis, Padel, Tênis & Aulas", ["beach tennis", "padel", "quadra de areia", "clinica de tenis"]),
            ("yoga_mobilidade_meditacao", "Studios de Yoga, Mobilidade Articular & Mindfulness", ["hatha yoga", "vinyasa", "alongamento", "meditacao"]),
            ("suplementos_artigos_esportivos", "Lojas de Suplementação Esportiva & Equipamentos", ["whey protein", "creatina", "loja de suplementos"]),
        ),
    },
    {
        "slug": "direito_juridico",
        "name": "Direito & Escritórios de Advocacia",
        "regulatory_body": "OAB (Provimento nº 205/2021 — Publicidade Jurídica Ética)",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "juridico",
        "sophistication_stage": 3,
        "price_bands": ["Consulta Jurídica R$ 350–R$ 1.500", "Honorários Contratuais / Êxito R$ 3.000–R$ 100.000+"],
        "porter_summary": "Vedação estrita à mercantilização e promessa de ganho de causa pela OAB; diferenciação exige conteúdo informativo sóbrio que traduza 'juridiquês' em proteção patrimonial/direitos claros.",
        "red_ocean_promises": [
            "Escritório especializado na defesa dos seus direitos",
            "Excelência, tradição e compromisso com a justiça",
            "Fale agora com um advogado especialista",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Checklist documental pré-consulta", "Parecer escrito de viabilidade e riscos", "Relatório mensal automatizado de andamento processual"],
            "ethical_guarantees": ["Transparência contratual integral de fases, custos e riscos (vedada promessa de êxito pela OAB)"],
        },
        "subniches": (
            ("direito_previdenciario_inss", "Direito Previdenciário, Planejamento de Aposentadoria & BPC/INSS", ["advogado previdenciario", "aposentadoria especial", "inss negado", "revisao da vida toda"]),
            ("direito_trabalhista_reclamante_patronal", "Direito Trabalhista (Empregados Executivos ou Compliance Patronal)", ["advogado trabalhista", "rescisao indireta", "burnout trabalho", "defesa trabalhista empresa"]),
            ("direito_familia_sucessoes_inventario", "Direito de Família, Divórcio, Guarda, Pensão & Inventários", ["advogado familiarista", "divorcio consensual", "partilha de bens", "inventario extrajudicial"]),
            ("direito_tributario_recuperacao_fiscal", "Direito Tributário, Execução Fiscal & Recuperação de Créditos", ["advogado tributarista", "transacao tributaria", "passivo fiscal", "teses tributarias"]),
            ("direito_empresarial_societario_holding", "Direito Empresarial, Societário, Contratos & Holding Familiar", ["holding patrimonial", "acordo de socios", "planejamento sucessorio", "contratos b2b"]),
            ("direito_imobiliario_condominial_leiloes", "Direito Imobiliário, Distratos, Usucapião, Condomínios & Leilões", ["advogado imobiliario", "distrato imovel", "regularizacao imovel", "assessoria leilao"]),
            ("direito_medico_planos_saude", "Direito Médico, Defesa Profissional & Liminares contra Planos de Saúde", ["negativa plano de saude", "home care liminar", "defesa medica crm", "reajuste abusivo"]),
            ("direito_consumidor_bancario_aereo", "Direito Bancário, Superendividamento, Golpes PIX & Direito Aéreo", ["juros abusivos", "fraude bancaria", "golpe pix", "voo cancelado"]),
            ("direito_digital_lgpd_marcas_patentes", "Direito Digital, LGPD, Propriedade Intelectual & Registro de Marca", ["registro de marca inpi", "adequacao lgpd", "crimes ciberneticos", "conta invadida"]),
            ("direito_penal_compliance_criminal", "Direito Penal, Penal Econômico & Tribunal do Júri", ["advogado criminalista", "penal empresarial", "habeas corpus"]),
            ("direito_agrario_ambiental_minerario", "Direito do Agronegócio, Ambiental, Fundiário & Crédito Rural", ["advogado agronegocio", "credito rural", "embargo ambiental", "georreferenciamento"]),
            ("direito_internacional_imigracao_cidadania", "Direito Internacional, Imigração, Vistos (EUA/Europa) & Dupla Cidadania", ["cidadania italiana portuguesa", "visto eb2 niw", "advogado imigracao"]),
        ),
    },
    {
        "slug": "financas_patrimonio",
        "name": "Finanças, Contabilidade, Seguros & Patrimônio",
        "regulatory_body": "CVM / BACEN / CFC / SUSEP",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "financas_patrimonio",
        "sophistication_stage": 4,
        "price_bands": ["Mensalidade Contábil/BPO R$ 500–R$ 5.000/mês", "Consultoria/Planejamento R$ 2.500–R$ 25.000"],
        "porter_summary": "Contabilidades online ultra-baratas comoditizaram emissão de guia; empresas em crescimento pagam prêmio alto por redução lícita de impostos, BPO financeiro confiável e proteção patrimonial.",
        "red_ocean_promises": [
            "Deixe a burocracia com a gente e foque no seu negócio",
            "Contabilidade digital rápida e sem papelada",
            "As melhores taxas de rentabilidade para sua carteira",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Raio-X tributário dos últimos 5 anos", "Dashboard mensal de margem e caixa", "Calendário preventivo de obrigações"],
            "ethical_guarantees": ["Apólice de seguro de responsabilidade civil profissional (E&O) cobrindo a escrituração"],
        },
        "subniches": (
            ("contabilidade_consultiva_bpo_financeiro", "Contabilidade Consultiva, BPO Financeiro & Gestão de Caixa PME", ["escritorio contabil", "bpo financeiro", "terceirizacao financeira", "dre gerencial"]),
            ("contabilidade_medicos_saude", "Contabilidade Especializada para Médicos, Clínicas & Saúde", ["contabilidade medica", "equiparacao hospitalar", "livro caixa medico", "pj medico"]),
            ("contabilidade_infoprodutores_digitais", "Contabilidade para Infoprodutores, Criadores, Devs & SaaS", ["contabilidade digital", "imposto hotmart kiwify", "exportacao servico dev"]),
            ("planejamento_tributario_reforma", "Consultoria Tributária, Lucro Real & Reforma Tributária", ["mudanca regime tributario", "elisao fiscal", "recuperacao pis cofins"]),
            ("assessoria_investimentos_wealth", "Assessoria de Investimentos Independente (FEE-Based), Wealth & Family Office", ["consultor cvm", "alocacao patrimonial", "renda passiva", "family office"]),
            ("planejamento_financeiro_pessoal", "Planejamento Financeiro Pessoal, Familiar & Organização de Dívidas", ["planejador financeiro", "orcamento familiar", "sair das dividas", "reserva de emergencia"]),
            ("corretora_seguros_vida_saude_empresarial", "Corretoras de Seguro de Vida, Sucessão, Saúde Empresarial & Frota", ["seguro de vida resgatavel", "plano de saude pme", "seguro patrimonial"]),
            ("consorcios_credito_alavancagem", "Consórcios Estratégicos, Crédito Imobiliário/PJ & Alavancagem Patrimonial", ["carta contemplada", "consorcio imobiliario", "capital de giro pj"]),
            ("cambio_offshore_investimento_exterior", "Investimentos no Exterior, Contas Globais, Offshore & Cripto Regulado", ["dolarizar patrimonio", "offshore", "etf internacional"]),
        ),
    },
    {
        "slug": "b2b_gestao_marketing",
        "name": "Consultoria B2B, Agências, Marketing & Vendas",
        "regulatory_body": "CONAR / LGPD",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "b2b_consultoria",
        "sophistication_stage": 5,
        "price_bands": ["Fee Mensal R$ 2.500–R$ 18.000/mês", "Projetos Estratégicos R$ 8.000–R$ 80.000"],
        "porter_summary": "Mercado em Estágio 5 de Sofisticação: empresários estão profundamente céticos e traumatizados com agências juniores que entregam métricas de vaidade ('curtida e lead curioso'). Só vende quem prova impacto em receita/margem e mostra método proprietário auditável.",
        "red_ocean_promises": [
            "Escalamos suas vendas em 30 dias com tráfego pago",
            "Marketing 360 focado em resultados reais",
            "Mais leads qualificados no seu WhatsApp todos os dias",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Auditoria oculta do atendimento comercial (Cliente Oculto)", "Playbook de scripts de fechamento WhatsApp/CRM", "Setup de rastreamento de atribuição"],
            "ethical_guarantees": ["Cláusula de saída sem multa nos primeiros 30/60 dias caso entregáveis e SLAs não sejam cumpridos"],
        },
        "subniches": (
            ("agencia_trafego_performance_growth", "Agências de Tráfego Pago, Performance, Google/Meta Ads & Growth", ["gestor de trafego", "agencia performance", "geracao de demanda", "roas"]),
            ("consultoria_branding_posicionamento_copy", "Consultoria de Branding, Posicionamento Alto Ticket & Copywriting", ["estrategista de marca", "posicionamento digital", "copywriter", "social media estrategico"]),
            ("assessoria_comercial_inside_sales_crm", "Assessoria Comercial B2B, Inside Sales, Pré-Vendas (SDR) & CRM", ["estruturacao comercial", "maquina de vendas", "implantacao crm", "treinamento closer"]),
            ("consultoria_gestao_processos_financas_pme", "Consultoria de Gestão Empresarial, Processos, Governança & Lucratividade", ["gestao pme", "mapeamento processos", "reestruturacao empresarial", "conselho consultivo"]),
            ("consultoria_rh_recrutamento_lideranca", "Consultoria de RH, Hunting Executivo, Cultura & Treinamento de Líderes", ["recrutamento e selecao", "headhunter", "clima organizacional", "nr1 riscos psicossociais"]),
            ("assessoria_imprensa_pr_reputacao", "Assessoria de Imprensa, Relações Públicas (PR) & Autoridade Executiva", ["assessoria imprensa", "emplacar na midia", "ghostwriting linkedin", "reputacao corporativa"]),
            ("consultoria_franquias_expansao_varejo", "Formatação e Expansão de Franquias ( Franchising ) & Varejo", ["formatar franquia", "abf", "expansao rede", "trade marketing"]),
            ("logistica_importacao_comercio_exterior", "Consultoria de Importação Empresarial (China/EUA), Comex & Supply Chain", ["importacao empresarial", "despacho aduaneiro", "importar da china com cnpj"]),
            ("sst_engenharia_ambiental_esg_iso", "Segurança do Trabalho (SST), Engenharia Ambiental, Licenciamento & ISO/ESG", ["pgr pcmso", "laudo sst", "licenciamento ambiental", "consultoria iso 9001"]),
            ("agencia_lancamentos_coproducao_infoprodutos", "Agências de Lançamento, Coprodução Digital & Gestão de Infoprodutores", ["coprodutor digital", "agencia de lancamento", "estrategista digital"]),
            ("consultoria_licitacoes_vendas_governo_b2g", "Consultoria em Licitações Públicas, Pregão Eletrônico & Vendas ao Governo (B2G)", ["licitacoes publicas", "pregao eletronico", "vender para o governo"]),
        ),
    },
    {
        "slug": "educacao_mentoria",
        "name": "Educação Digital, Infoprodutos, Mentorias & Carreira",
        "regulatory_body": "CDC (Art. 49 — 7 dias) / CONAR / MEC (quando aplicável)",
        "default_sales_cycle": "lancamento_classico",
        "calendar_tag": "educacao_infoproduto",
        "sophistication_stage": 5,
        "price_bands": ["Cursos Perpétuos R$ 197–R$ 1.997", "Mentorias/Masterminds R$ 3.000–R$ 50.000"],
        "porter_summary": "Fadiga aguda de 'gurus de palco' e cursos longos que ninguém assiste; o comprador atual exige implementação acompanhada, templates prontos (done-with-you), tempo curto até a 1ª vitória e provas de alunos comuns.",
        "red_ocean_promises": [
            "O passo a passo completo do zero ao avançado",
            "Método validado por milhares de alunos",
            "Destrave sua mentalidade e conquiste liberdade geográfica",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Revisão individual do 1º projeto/plano", "Banco de templates copiáveis", "Imersão prática de implementação em 1 fim de semana"],
            "ethical_guarantees": ["Garantia dupla: 7 dias incondicional (CDC) + garantia condicional de acompanhamento se aplicar o método"],
        },
        "subniches": (
            ("mentoria_negocios_escala_especialistas", "Mentorias de Negócios, High-Ticket & Escala para Especialistas", ["mentoria empresarial", "mastermind", "escalar servicos", "mentoria high ticket"]),
            ("infoprodutos_marketing_vendas_ia", "Infoprodutos de Marketing Digital, Vendas, Funis & IA Prática", ["curso marketing digital", "automacao ia", "vender no perpetuo", "social selling"]),
            ("ensino_idiomas_ingles_espanhol", "Ensino de Idiomas (Inglês para Executivos/Carreira, Espanhol & Conversação)", ["ingles para adultos", "ingles corporativo", "destravar conversacao ingles", "intercambio"]),
            ("preparatorio_concursos_oab_residencia", "Preparatórios para Concursos Públicos, OAB, Residência Médica & Vestibular", ["mentoria concurso", "estudo reverso", "prova residencia medica", "segunda fase oab"]),
            ("transicao_carreira_recolocacao_linkedin", "Recolocação Executiva, Transição de Carreira, Currículo & Carreira Internacional", ["recolocacao profissional", "vagas remotas dolar", "mentoria carreira", "entrevista emprego"]),
            ("formacao_tecnologia_dados_ux_produto", "Formação em Programação, Engenharia de Dados, IA, Cibersegurança & Produto", ["bootcamp dev", "ciencia de dados", "product manager", "ux design"]),
            ("oratoria_comunicacao_lideranca_produtividade", "Oratória, Comunicação Executiva, Posicionamento de Imagem & Produtividade", ["medo de falar em publico", "curso oratoria", "comunicacao assertiva", "gestao do tempo"]),
            ("educacao_escolar_reforco_parentalidade", "Escolas Particulares, Educação Infantil, Parentalidade & Reforço Escolar", ["educacao positiva", "sono infantil", "escola bilingue", "alfabetizacao"]),
            ("pos_graduacao_mba_edtech_profissionalizante", "Pós-Graduações, MBAs Executivos & Cursos Técnicos Profissionalizantes", ["pos graduacao", "mba executivo", "certificacao profissional"]),
            ("cursos_artes_musica_gastronomia_hobbies", "Infoprodutos de Música, Fotografia, Culinária, Artesanato & escrita", ["aula de violao", "curso confeitaria online", "curso fotografia", "escrita criativa"]),
        ),
    },
    {
        "slug": "tecnologia_saas",
        "name": "Tecnologia, SaaS, IA & Software B2B",
        "regulatory_body": "LGPD / Marco Civil da Internet",
        "default_sales_cycle": "recorrencia",
        "calendar_tag": "b2b_consultoria",
        "sophistication_stage": 4,
        "price_bands": ["Assinatura SaaS R$ 97–R$ 2.500/mês", "Enterprise / Setup IA R$ 5.000–R$ 120.000"],
        "porter_summary": "Fadiga de ferramentas complexas que viram 'shelfware' (ninguém na equipe usa); ganha quem vende onboarding assistido em 48h, migração sem dor dos dados antigos e ROI mensurável em horas/caixa poupados.",
        "red_ocean_promises": [
            "Plataforma tudo-em-um potencializada por Inteligência Artificial",
            "Automatize 100% do seu atendimento em minutos",
            "O sistema mais completo e intuitivo do mercado",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Migração gratuita da planilha/sistema legado", "Treinamento gravado + ao vivo para a equipe", "Templates de fluxos pré-configurados por setor"],
            "ethical_guarantees": ["Teste guiado com dados reais + migração assistida sem fidelidade nos primeiros 30 dias"],
        },
        "subniches": (
            ("saas_vertical_clinicas_escritorios_varejo", "SaaS Vertical (Sistemas de Gestão/ERP para Clínicas, Jurídico, Obras ou Varejo)", ["software clinica", "erp pme", "sistema gestao odontologico", "software juridico"]),
            ("saas_crm_whatsapp_atendimento_marketing", "SaaS de CRM, Atendimento WhatsApp Omnichannel, Chatbots & Automação", ["api oficial whatsapp", "multi atendimento", "chatbot ia", "plataforma crm"]),
            ("agencia_ia_agentes_automacao_nocode", "Consultorias e Agências de IA, Agentes Autônomos, n8n/Make & Automação", ["agentes de ia", "automacao processos ia", "rag empresarial", "integracao api"]),
            ("software_house_desenvolvimento_apps", "Software Houses, Fábricas de Software, Apps Mobile & MVP sob Medida", ["desenvolvimento aplicativo", "squad terceirizada", "sistema sob medida"]),
            ("ciberseguranca_cloud_devops_msp", "Cibersegurança, Cloud Computing (AWS/Azure), Backup & Suporte TI (MSP)", ["seguranca da informacao", "suporte ti empresas", "pentest", "migracao nuvem"]),
            ("bi_dados_analytics_corporativo", "Consultoria de BI (Power BI), Engenharia de Dados & Inteligência Analítica", ["dashboards power bi", "data warehouse", "consultoria dados"]),
            ("fintech_meios_pagamento_erp_financeiro", "Fintechs B2B, Meios de Pagamento, Split, Cobrança Recorrente & Conciliação", ["gateway pagamento", "cobranca recorrente", "antecipacao recebiveis"]),
        ),
    },
    {
        "slug": "imobiliario_arquitetura",
        "name": "Imobiliário, Arquitetura, Engenharia & Energia Solar",
        "regulatory_body": "CRECI / CAU / CREA",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "arquitetura_imobiliario",
        "sophistication_stage": 4,
        "price_bands": ["Projetos R$ 5.000–R$ 60.000", "Obras/Sistemas/Imóveis R$ 25.000–R$ 5.000.000+"],
        "porter_summary": "O maior pavor do cliente é obra que estoura o orçamento em 50%, atrasa meses e gera dor de cabeça com mão de obra, ou comprar imóvel mal localizado que desvaloriza; vence quem vende previsibilidade financeira e curadoria técnica.",
        "red_ocean_promises": [
            "Realizando o sonho da casa própria com atendimento exclusivo",
            "Projetos sofisticados que unem estética e funcionalidade",
            "Reduza sua conta de luz em até 95% com energia solar",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Estudo preliminar de viabilidade financeira/orçamento de obra", "Dossiê comparativo de valorização do m² na região", "Cronograma físico-financeiro auditável"],
            "ethical_guarantees": ["Orçamento executivo detalhado com margem máxima de desvio contratual e ART/RRT registrada"],
        },
        "subniches": (
            ("imobiliaria_corretor_alto_padrao", "Corretagem & Imobiliárias de Alto Padrão, Condomínios & Casas de Luxo", ["imoveis alto padrao", "corretor de luxo", "cobertura", "casa em condominio"]),
            ("lancamentos_incorporadoras_loteamentos", "Incorporadoras, Lançamentos na Planta, Loteamentos & Médio Padrão", ["imovel na planta", "loteamento fechado", "incorporadora", "minha casa minha vida"]),
            ("imoveis_investimento_airbnb_leilao", "Imóveis para Renda (Studios/Airbnb), Patrimônio & Leilões Imobiliários", ["investir em studios", "renda com airbnb", "arrematacao leilao caixa"]),
            ("arquitetura_residencial_interiores", "Arquitetura Residencial, Design de Interiores & Reforma de Apartamentos", ["arquiteto interiores", "reforma apartamento", "projeto arquitetonico"]),
            ("arquitetura_comercial_clinicas_corporativa", "Arquitetura Comercial, Clínicas (Vigilância Sanitária), Lojas & Escritórios", ["arquitetura hospitalar clinicas", "projeto loja", "arquitetura corporativa"]),
            ("engenharia_civil_construcao_turnkey", "Engenharia Civil, Construção Financiada, Obras Turnkey & Gerenciamento", ["construcao financiada caixa", "obra chave na mao", "acompanhamento de obra", "laudo engenharia"]),
            ("energia_solar_automacao_climatizacao", "Energia Solar Fotovoltaica, Automação Residencial & Climatização VRF", ["placa solar", "energia fotovoltaica", "casa inteligente", "ar condicionado dutado"]),
            ("marcenaria_planejados_marmoraria_esquadrias", "Móveis Planejados de Alto Padrão, Marcenaria, Marmoraria & Esquadrias", ["moveis sob medida", "cozinha planejada", "pedras sinterizadas", "esquadrias pvc aluminio"]),
        ),
    },
    {
        "slug": "varejo_ecommerce",
        "name": "Varejo, Moda, Joias & E-commerce",
        "regulatory_body": "CDC (Troca/Arrependimento) / INMETRO",
        "default_sales_cycle": "sazonal",
        "calendar_tag": "varejo_ecommerce",
        "sophistication_stage": 4,
        "price_bands": ["Ticket Médio R$ 120–R$ 1.800", "Joias/Móveis/Tech R$ 1.500–R$ 25.000"],
        "porter_summary": "Competição brutal de preço com gigantes asiáticos e marketplaces; marcas próprias sobrevivem e lucram por curadoria de estilo/identidade, caimento impecável, prova em corpos reais, envio ágil e recompra via CRM/WhatsApp VIP.",
        "red_ocean_promises": [
            "Qualidade premium com o melhor preço e entrega para todo o Brasil",
            "Nova coleção feita pensando em você",
            "Frete grátis acima de X reais",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Consultoria rápida de tamanho/combinação no WhatsApp", "Primeira troca com logística reversa grátis", "Mimo colecionável / embalagem presenteável"],
            "ethical_guarantees": ["1ª troca grátis sem burocracia em até 30 dias + medidas reais da peça em vídeo"],
        },
        "subniches": (
            ("moda_feminina_autoral_festa_alfaiataria", "Moda Feminina Autoral, Alfaiataria, Boutique & Moda Festa", ["loja feminina", "alfaiataria feminina", "vestido de festa", "look executivo"]),
            ("moda_masculina_executiva_streetwear", "Moda Masculina, Camisaria, Streetwear & Calçados Masculinos", ["camiseta minimalista", "moda masculina", "alfaiataria masculina"]),
            ("moda_fitness_praia_lingerie_plus", "Moda Fitness, Beachwear (Biquínis), Lingerie & Moda Plus Size", ["roupa de academia", "biquini", "moda intima", "moda plus size"]),
            ("moda_infantil_enxoval_brinquedos", "Moda Infantil, Enxoval de Bebê, Puericultura & Brinquedos Educativos", ["roupa infantil", "enxoval bebe", "brinquedo montessori"]),
            ("joalheria_semijoias_oticas_relogios", "Joalheria em Ouro/Prata, Semijoias, Óticas (Grau/Sol) & Relógios", ["semijoias hipoalergenicas", "aliancas ouro", "otica oculos multifocal"]),
            ("calcados_bolsas_couro", "Calçados Femininos/Conforto, Bolsas Autorais & Artefatos em Couro", ["sapato couro", "bolsa feminina", "tenis casual"]),
            ("casa_decoracao_mesa_posta_enxoval", "Casa, Decoração, Mesa Posta, Aromas, Cama/Mesa/Banho &Móveis Soltos", ["velas aromaticas", "roupa de cama", "decoracao sala", "mesa posta"]),
            ("eletronicos_informatica_acessorios", "Varejo de Smartphones, Informática, Áudio, Games & Assistência Apple/Tech", ["loja iphone", "assistencia tecnica celular", "setup gamer"]),
            ("papelaria_livraria_presentes_artesanal", "Papelaria Criativa, Livrarias, Presentes Personalizados & Floriculturas", ["planner", "cesta de presentes", "floricultura", "papelaria fina"]),
            ("sellers_marketplaces_ecommerce_multicanal", "Operações de E-commerce D2C & Sellers Profissionais (Mercado Livre/Amazon)", ["full mercado livre", "loja shopify nuvemshop", "marca d2c"]),
        ),
    },
    {
        "slug": "gastronomia_turismo",
        "name": "Gastronomia, Alimentação, Hotéis & Turismo",
        "regulatory_body": "ANVISA (RDC 216) / CADASTUR",
        "default_sales_cycle": "sazonal",
        "calendar_tag": "gastronomia_hospitalidade",
        "sophistication_stage": 3,
        "price_bands": ["Ticket R$ 45–R$ 350/pessoa", "Eventos/Hospedagem/Viagens R$ 1.200–R$ 35.000"],
        "porter_summary": "Taxas altas de apps de entrega corroem margem; negócios lucrativos dominam desejo visual sensorial ('food porn' autêntico), recorrência direta em canal próprio, datas comemorativas e rituais presenciais instagramáveis.",
        "red_ocean_promises": [
            "Ingredientes selecionados e sabor incomparável feito com amor",
            "O melhor hambúrguer/sushi da cidade",
            "Venha viver momentos inesquecíveis",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Entrada/sobremesa cortesia para reservas antecipadas ou aniversariantes", "Programa de fidelidade no canal próprio (sem taxa de app)", "Roteiro concierge local"],
            "ethical_guarantees": ["Padrão de temperatura/embalagem lacrada com reposição imediata em caso de avaria no delivery"],
        },
        "subniches": (
            ("restaurantes_bistros_steakhouse_japones", "Restaurantes Autorais, Steakhouse, Japonês, Italiano & Gastronomia", ["restaurante jantar", "rodizio japones", "parrilla", "menu degustacao"]),
            ("delivery_hamburgueria_pizzaria_darkkitchen", "Hamburguerias Artesanais, Pizzarias Napoletanas & Dark Kitchens", ["smash burger", "pizza fermentacao natural", "delivery proprio"]),
            ("confeitaria_doceria_bolos_panificacao", "Confeitaria Fina, Bolos Festivos, Brigaderia, Chocolates & Padarias Artesanais", ["confeitaria", "padaria levain", "ovos de pascoa", "mesa de doces"]),
            ("cafeteria_gelateria_acai_saudavel", "Cafeterias Especiais, Gelaterias, Açaí & Alimentação Saudável/Sem Glúten", ["cafe especial", "brunch", "comida fit congelada", "sem gluten lactose"]),
            ("bares_adegas_cervejarias_coquetelaria", "Bares, Gastropubs, Adegas de Vinho, Cervejarias & Coquetelaria", ["clube do vinho", "cerveja artesanal", "happy hour", "drinks autorais"]),
            ("buffet_catering_eventos_marmitas", "Buffets Sociais/Corporativos, Coffee Break, Chef em Casa & Marmitas", ["catering corporativo", "personal chef", "kit marmita semanal"]),
            ("hoteis_pousadas_chales_temporada", "Pousadas de Charme, Chalés Românticos, Hotéis Boutique & Resorts", ["chale com hidro", "pousada serra praia", "reserva direta hotel"]),
            ("agencia_viagens_roteiros_intercambio", "Agências de Viagens Sob Medida, Lua de Mel, Expedições & Intercâmbio", ["roteiro personalizado europa", "agencia viagens luxo", "pacote lua de mel"]),
        ),
    },
    {
        "slug": "eventos_criativos",
        "name": "Eventos, Casamentos, Fotografia & Audiovisual",
        "regulatory_body": "ECAD / Lei de Direitos Autorais (Lei 9.610/98)",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "b2b_consultoria",
        "sophistication_stage": 4,
        "price_bands": ["Ensaios/Serviços R$ 900–R$ 6.000", "Casamentos/Produções/Eventos R$ 8.000–R$ 150.000+"],
        "porter_summary": "Eventos únicos não admitem segunda chance (erro zero no dia D); clientes pagam mais caro por tranquilidade operacional, direção criativa segura e portfólio consistente.",
        "red_ocean_promises": [
            "Eternizando seus momentos mais especiais com sensibilidade",
            "Transformamos seu sonho em realidade",
            "Design criativo e vídeos de alta qualidade",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Prévia de fotos/cortes editados em 24h", "Guia de direção de poses/figurino para quem trava na câmera", "Backup triplo em nuvem no mesmo dia"],
            "ethical_guarantees": ["Prazo contratual rígido de entrega com multa a favor do cliente em caso de atraso + equipe reserva de contingência"],
        },
        "subniches": (
            ("casamentos_assessoria_decoracao_espacos", "Assessoria/Cerimonial, Decoração Floral & Espaços para Casamentos", ["assessoria casamento", "noivas", "destination wedding", "decoracao festa"]),
            ("eventos_corporativos_congressos_palestrantes", "Eventos Corporativos, Feiras, Imersões Presenciais & Palestrantes", ["palestrante vendas lideranca", "producao eventos corporativos", "imersao presencial"]),
            ("fotografia_retrato_corporativo_familia_casamento", "Fotografia de Posicionamento/Retrato Corporativo, Casamento & Família", ["ensaio corporativo", "fotografo casamento", "ensaio gestante familia"]),
            ("produtora_video_podcast_filmmaker", "Produtoras de Vídeo, Estúdios de Podcast, Cortes & Filmmakers", ["estudio podcast", "video institucional", "gravacao reels", "filmmaker"]),
            ("design_identidade_visual_web_landing", "Estúdios de Identidade Visual, Branding Gráfico, Web Design & Landing Pages", ["identidade visual", "web designer framer webflow", "landing page alta conversao"]),
            ("musica_bandas_djs_entretenimento", "Bandas, DJs, Coral/Orquestra para Eventos & Produção Musical", ["dj casamento", "banda evento corporativo", "producao musical"]),
        ),
    },
    {
        "slug": "pet_veterinaria",
        "name": "Pet, Medicina Veterinária & Mundo Animal",
        "regulatory_body": "CFMV / MAPA",
        "default_sales_cycle": "recorrencia",
        "calendar_tag": "varejo_ecommerce",
        "sophistication_stage": 3,
        "price_bands": ["Consulta/Serviço R$ 120–R$ 600", "Cirurgias/Planos/Creche R$ 600–R$ 8.000"],
        "porter_summary": "Pets são tratados como filhos ('pet humanization'); tutores têm pavor de maus-tratos no banho/tosa ou erro anestésico/diagnóstico tardio. Transparência por câmera/vídeo e medicina preventiva vencem o preço baixo.",
        "red_ocean_promises": [
            "Amor e carinho pelo seu melhor amigo de quatro patas",
            "Pet shop completo com banho, tosa e rações",
            "Atendimento veterinário com dedicação",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Boletim em vídeo no WhatsApp durante o banho/internação/creche", "Check-up preventivo sênior/filhote", "Carteira digital de vacinação com lembretes"],
            "ethical_guarantees": ["Ambiente monitorado com manejo livre de estresse (Cat/Dog Friendly) e anestesia inalatória monitorada"],
        },
        "subniches": (
            ("clinica_hospital_veterinario_especialidades", "Clínicas e Hospitais Veterinários 24h & Especialidades (Dermato, Odonto, Onco, Felinos)", ["veterinario 24h", "clinica exclusiva gatos", "dermatologia veterinaria", "cirurgia veterinaria"]),
            ("petshop_banho_tosa_estetica_animal", "Pet Shops Boutique, Banho & Tosa Estético Livre de Estresse", ["banho e tosa", "tosa na tesoura", "clube de banho pet"]),
            ("daycare_creche_hotel_pet", "Creche Canina (Daycare), enriquecimento Ambiental & Hotel Pet", ["creche para caes", "hotelzinho pet", "socializacao canina"]),
            ("adestramento_comportamento_animal", "Adestramento Positivo, Comportamentalista Canino/Felino & Ansiedade de Separação", ["adestrador caes", "cachorro destruindo tudo", "reatividade canina"]),
            ("alimentacao_natural_produtos_planos_pet", "Alimentação Natural Pet (AN), Confeitaria Pet, Acessórios & Planos de Saúde Pet", ["comida natural cachorro", "petiscos naturais", "plano saude pet"]),
        ),
    },
    {
        "slug": "automotivo_agro_servicos",
        "name": "Automotivo, Serviços Locais, Indústria & Agronegócio",
        "regulatory_body": "MAPA / CREA / Normas Técnicas ABNT",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "b2b_consultoria",
        "sophistication_stage": 3,
        "price_bands": ["Serviços Locais R$ 250–R$ 4.500", "Automotivo/Agro/Indústria R$ 5.000–R$ 500.000+"],
        "porter_summary": "Setores historicamente marcados por assimetria de informação e medo de 'ser passado para trás' (oficinas, concessionárias, serviços técnicos); mostrar diagnóstico filmado em vídeo e laudo honesto cria monopólio local imediato.",
        "red_ocean_promises": [
            "Serviço de confiança com orçamento sem compromisso",
            "Tradição, qualidade e os melhores preços da região",
            "Soluções completas para o campo e a indústria",
        ],
        "bonuses_guarantees": {
            "common_bonuses": ["Diagnóstico em vídeo enviado no WhatsApp antes de aprovar peça/serviço", "Leva-e-traz agendado", "Lembrete programado de revisão preventiva"],
            "ethical_guarantees": ["Garantia escrita de serviço/peça + devolução das peças substituídas e nota fiscal discriminada"],
        },
        "subniches": (
            ("estetica_automotiva_ppf_detalhamento", "Estética Automotiva Premium, Vitrificação, PPF, Insulfilm & Envelopamento", ["ppf automotivo", "vitrificacao pintura", "polimento tecnico", "pelicula solar"]),
            ("concessionarias_seminovos_blindagem", "Lojas de Seminovos Premium, Consultoria de Compra (Car Hunter) & Blindagem", ["seminovos periciados", "car hunter", "laudo cautelar", "blindadora"]),
            ("oficina_mecanica_cambio_pneus", "Oficinas Mecânicas Especializadas (Importados, Câmbio, Diesel) & Centros Automotivos", ["oficina especializada bmw audi", "reparo cambio automatico", "revisao automotiva"]),
            ("limpeza_estofados_lavanderia_dedetizacao", "Higienização de Estofados, Lavanderias, Controle de Pragas & Manutenção Residencial", ["limpeza de sofa", "impermeabilizacao", "dedetizadora", "marido de aluguel"]),
            ("seguranca_eletronica_condominios_facilities", "Segurança Eletrônica, Portaria Remota, Administração de Condomínios & Terceirização", ["portaria virtual", "sindico profissional", "administradora condominios", "limpeza terceirizada"]),
            ("agronegocio_consultoria_insumos_agtech", "Agronegócio: Consultoria Agronômica, Pecuária de Precisão, Insumos, Drones & AgTech", ["consultoria agronomica", "fertilidade do solo", "nutricao bovina", "pulverizacao drone"]),
            ("industria_embalagens_grafica_atacado", "Indústria B2B, Embalagens Personalizadas, Gráficas, Têxtil Private Label & Distribuidoras", ["embalagens personalizadas", "private label cosméticos roupas", "distribuidora atacado"]),
            ("mobilidade_eletrica_carregadores_energia", "Mobilidade Elétrica, Recarga Veicular, Geradores & Eficiência Energética", ["carregador carro eletrico", "mercado livre de energia", "eficiencia energetica"]),
            ("arquitetura_paisagismo_piscinas_areas_externas", "Paisagismo Residencial/Comercial, Piscinas, Áreas Gourmet & Lazer", ["projeto paisagismo", "construcao piscina", "area gourmet"]),
            ("ecommerce_suplementos_nutraceuticos_capsulas", "Marcas D2C de Nutracêuticos, Vitaminas, Suplementos & Longevidade", ["nutraceuticos", "marca propria suplementos", "vitaminas manipuladas"]),
            ("farmacia_manipulacao_magistral_drogarias", "Farmácias de Manipulação Magistral & Redes de Drogarias Independentes", ["farmacia manipulacao", "formulas manipuladas", "drogaria bairro"]),
            ("espacos_eventos_infantis_recreacao", "Casas de Festas Infantis, Recreação, Parques Indoor & Entretenimento Familiar", ["buffet infantil", "festa de aniversario infantil", "recreacao eventos"]),
            ("auditoria_pericia_contabil_recuperacao_judicial", "Auditoria Independente, Perícia Contábil/Judicial & Recuperação Empresarial", ["perito contabil", "auditoria externa", "recuperacao judicial"]),
            ("mentorias_relacionamento_espiritualidade_vida", "Mentorias de Relacionamento, Inteligência Emocional, Vocação & Espiritualidade", ["terapia de casal mentoria", "inteligencia emocional", "proposito de vida"]),
        ),
    },
)


def _default_ceps_for_subniche(sub_name: str, macro_name: str) -> List[Dict[str, Any]]:
    return [
        {
            "code": "CEP-01",
            "cep": f"Quando surge urgência real ou sintoma agudo que exige especialista em {sub_name}",
            "trigger": "Dor/problema visível que soluções caseiras ou genéricas não resolveram",
            "weight": 0.92,
        },
        {
            "code": "CEP-02",
            "cep": f"Depois de uma experiência frustrada com atendimento raso ou promessa exagerada em {macro_name}",
            "trigger": "Quebra de confiança com concorrente padronizado / barato",
            "weight": 0.88,
        },
        {
            "code": "CEP-03",
            "cep": f"Ao pesquisar critérios seguros e referências confiáveis antes de investir em {sub_name}",
            "trigger": "Comparação racional de risco × método × reputação comprovada",
            "weight": 0.84,
        },
        {
            "code": "CEP-04",
            "cep": f"Quando um conhecido ou par comenta resultado positivo ou alerta sobre erros em {sub_name}",
            "trigger": "Gatilho social de prova ou medo de errar na escolha",
            "weight": 0.78,
        },
    ]


def _default_absa_prior() -> Dict[str, Dict[str, float]]:
    return {
        "preco": {"negative_rate": 0.42, "positive_rate": 0.25, "mentions": 0},
        "suporte": {"negative_rate": 0.58, "positive_rate": 0.22, "mentions": 0},
        "resultado": {"negative_rate": 0.46, "positive_rate": 0.38, "mentions": 0},
        "prazo": {"negative_rate": 0.44, "positive_rate": 0.30, "mentions": 0},
        "bonus_entregaveis": {"negative_rate": 0.35, "positive_rate": 0.40, "mentions": 0},
        "confianca": {"negative_rate": 0.52, "positive_rate": 0.34, "mentions": 0},
    }


_TAXONOMY_SEEDED_ENGINES: set[int] = set()


def seed_canonical_taxonomy_and_priors(db: Session, *, force: bool = False) -> Dict[str, int]:
    """
    Popula idempotentemente os 16 Macro-Nichos e os 148 Subnichos canônicos + seus
    Pré-Estudos base (`PrismaSubnicheDossier`) no banco de dados.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)
        eng_id = id(db.bind)
        if eng_id in _TAXONOMY_SEEDED_ENGINES and not force:
            existing_cnt = db.query(PrismaTaxonomyNode).count()
            if existing_cnt >= 150:
                return {"macros": 16, "subniches": existing_cnt - 16}

    existing_nodes = {n.slug: n for n in db.query(PrismaTaxonomyNode).all()}
    existing_dossiers = {d.subniche_slug: d for d in db.query(PrismaSubnicheDossier).all()}

    macro_count = 0
    sub_count = 0

    for m in CANONICAL_MACROS:
        m_slug = m["slug"]
        macro_count += 1
        if m_slug not in existing_nodes:
            m_node = PrismaTaxonomyNode(
                slug=m_slug,
                level="macro",
                parent_slug=None,
                name=m["name"],
                aliases=[m_slug.replace("_", " ")],
                regulatory_body=m["regulatory_body"],
                default_sales_cycle=m["default_sales_cycle"],
                calendar_tag=m["calendar_tag"],
                status="canonical",
                metadata_json={
                    "porter_summary": m["porter_summary"],
                    "price_bands": m["price_bands"],
                },
            )
            db.add(m_node)
            existing_nodes[m_slug] = m_node

        for sub_slug, sub_name, sub_aliases in m["subniches"]:
            sub_count += 1
            if sub_slug not in existing_nodes:
                s_node = PrismaTaxonomyNode(
                    slug=sub_slug,
                    level="subniche",
                    parent_slug=m_slug,
                    name=sub_name,
                    aliases=list(sub_aliases),
                    regulatory_body=m["regulatory_body"],
                    default_sales_cycle=m["default_sales_cycle"],
                    calendar_tag=m["calendar_tag"],
                    status="canonical",
                    metadata_json={"macro_name": m["name"]},
                )
                db.add(s_node)
                existing_nodes[sub_slug] = s_node

            if sub_slug not in existing_dossiers:
                dos = PrismaSubnicheDossier(
                    subniche_slug=sub_slug,
                    macro_slug=m_slug,
                    subniche_name=sub_name,
                    status="seeded_prior",
                    macro_context={
                        "macro_name": m["name"],
                        "regulatory_body": m["regulatory_body"],
                        "default_sales_cycle": m["default_sales_cycle"],
                        "calendar_tag": m["calendar_tag"],
                        "porter_five_forces": m["porter_summary"],
                    },
                    red_ocean_promises=list(m["red_ocean_promises"]),
                    typical_price_bands=list(m["price_bands"]),
                    common_bonuses_guarantees=dict(m["bonuses_guarantees"]),
                    baseline_swot={
                        "strengths_valued": ["Clareza diagnóstica antes da venda", "Prova documentada de processo", "Acompanhamento pós-contratação"],
                        "weaknesses_common": ["Comunicação genérica igual aos concorrentes", "Atendimento comercial lento ou robótico", "Falta de mecanismo nomeado"],
                        "opportunities": [f"Ocupar o vácuo de educação transparente e critério técnico em {sub_name}"],
                        "threats": ["Guerra de preços no topo raso do mercado", f"Restrições e fiscalização de {m['regulatory_body']}"],
                    },
                    baseline_errc={
                        "eliminar": list(m["red_ocean_promises"][:2]),
                        "reduzir": ["Fricção de agendamento/triagem sem contexto", "Jargão técnico incompreensível para o decisor"],
                        "elevar": ["Demonstração visual/lógica do método antes do preço", "Transparência sobre para quem a oferta NÃO serve"],
                        "criar": [f"Diagnóstico estruturado proprietário para {sub_name}"],
                    },
                    schwartz_sophistication_stage=int(m["sophistication_stage"]),
                    canonical_ceps=_default_ceps_for_subniche(sub_name, m["name"]),
                    absa_pain_matrix=_default_absa_prior(),
                    reference_competitors=[],
                    studies_contributed_count=0,
                )
                db.add(dos)
                existing_dossiers[sub_slug] = dos

    db.commit()
    if db.bind is not None:
        _TAXONOMY_SEEDED_ENGINES.add(id(db.bind))
    return {"macros": macro_count, "subniches": sub_count}


def get_public_taxonomy_tree(db: Session, *, include_learned_for_tenant_sub: Optional[str] = None) -> Dict[str, Any]:
    """
    Retorna a árvore completa de 16 Macro-Nichos + todos os Subnichos `canonical`
    (incluindo subnichos aprendidos que já foram promovidos) + opção universal `"outro"`.
    """
    seed_canonical_taxonomy_and_priors(db)

    nodes = db.query(PrismaTaxonomyNode).order_by(PrismaTaxonomyNode.id.asc()).all()
    macros = [n for n in nodes if n.level == "macro"]
    subs = [
        n for n in nodes
        if n.level == "subniche"
        and (n.status == "canonical" or (include_learned_for_tenant_sub and n.slug == include_learned_for_tenant_sub))
    ]

    subs_by_macro: Dict[str, List[Dict[str, Any]]] = {}
    for s in subs:
        p_slug = s.parent_slug or "b2b_gestao_marketing"
        subs_by_macro.setdefault(p_slug, []).append({
            "slug": s.slug,
            "name": s.name,
            "aliases": s.aliases or [],
            "status": s.status,
            "studies_count": int(s.studies_count or 0),
            "default_sales_cycle": s.default_sales_cycle,
        })

    macro_list: List[Dict[str, Any]] = []
    total_subs = 0
    for m in macros:
        m_subs = subs_by_macro.get(m.slug, [])
        total_subs += len(m_subs)
        macro_list.append({
            "slug": m.slug,
            "name": m.name,
            "regulatory_body": m.regulatory_body,
            "default_sales_cycle": m.default_sales_cycle,
            "calendar_tag": m.calendar_tag,
            "subniches": m_subs + [
                {
                    "slug": "outro",
                    "name": "Outro subnicho nesta área (especificar)",
                    "aliases": [],
                    "status": "custom_trigger",
                    "studies_count": 0,
                    "default_sales_cycle": m.default_sales_cycle,
                }
            ],
        })

    macro_list.append({
        "slug": "outro",
        "name": "Outro Mercado / Setor Inédito (Especificar)",
        "regulatory_body": "LGPD / CDC / CONAR",
        "default_sales_cycle": "consultivo",
        "calendar_tag": "b2b_consultoria",
        "subniches": [
            {
                "slug": "outro",
                "name": "Especificar meu nicho e subnicho",
                "aliases": [],
                "status": "custom_trigger",
                "studies_count": 0,
                "default_sales_cycle": "consultivo",
            }
        ],
    })

    return {
        "macro_count": len(macros),
        "canonical_subniche_count": total_subs,
        "macros": macro_list,
    }


def resolve_or_register_subniche(
    db: Session,
    *,
    macro_slug: Optional[str] = None,
    subniche_slug: Optional[str] = None,
    custom_label: Optional[str] = None,
    fallback_niche_text: Optional[str] = None,
    similarity_threshold: float = 0.86,
) -> Dict[str, Any]:
    """
    Resolve a escolha do cliente para `(macro_slug, subniche_slug)` canônico ou customizado:
    1. Se `subniche_slug` é válido e `!= 'outro'`, retorna diretamente o nó e seu Pré-Estudo.
    2. Se `subniche_slug == 'outro'` (ou veio texto livre legado em `fallback_niche_text`):
       - Verifica match exato de alias ou similaridade cosseno char/word n-gram (`>= similarity_threshold`)
         contra todos os subnichos existentes (`canonical` + `learned_custom`).
       - Se encontrar equivalente (`>= 0.86`), reaproveita o subnicho existente e adiciona o texto aos `aliases`!
       - Se for inédito (`< 0.86`), registra novo `PrismaTaxonomyNode(status='learned_custom')` + `PrismaSubnicheDossier`!
    """
    seed_canonical_taxonomy_and_priors(db)

    clean_macro = (macro_slug or "").strip().lower()
    clean_sub = (subniche_slug or "").strip().lower()
    raw_custom = (custom_label or fallback_niche_text or "").strip()

    # Caso 1: Subnicho explícito já conhecido
    if clean_sub and clean_sub != "outro":
        node = db.query(PrismaTaxonomyNode).filter(
            PrismaTaxonomyNode.slug == clean_sub,
            PrismaTaxonomyNode.level == "subniche",
        ).first()
        if node:
            return {
                "macro_slug": node.parent_slug or clean_macro or "b2b_gestao_marketing",
                "subniche_slug": node.slug,
                "subniche_name": node.name,
                "resolution_mode": "direct_canonical",
                "similarity": 1.0,
                "is_custom": node.status != "canonical",
            }

    # Caso 2: Fluxo "Outro" ou texto livre legado
    if not raw_custom:
        # Fallback seguro caso nenhum rótulo tenha sido digitado
        default_sub = "consultoria_branding_posicionamento_copy"
        if clean_macro and clean_macro != "outro":
            first_in_macro = (
                db.query(PrismaTaxonomyNode)
                .filter(PrismaTaxonomyNode.level == "subniche", PrismaTaxonomyNode.parent_slug == clean_macro)
                .first()
            )
            if first_in_macro:
                default_sub = first_in_macro.slug
        node = db.query(PrismaTaxonomyNode).filter(PrismaTaxonomyNode.slug == default_sub).first()
        return {
            "macro_slug": node.parent_slug if node else "b2b_gestao_marketing",
            "subniche_slug": default_sub,
            "subniche_name": node.name if node else "Consultoria & Serviços Especializados",
            "resolution_mode": "default_fallback",
            "similarity": 0.0,
            "is_custom": False,
        }

    norm_query = _norm_txt(raw_custom)
    all_subs = db.query(PrismaTaxonomyNode).filter(PrismaTaxonomyNode.level == "subniche").all()

    # 2a. Checagem rápida de alias exato / contido direto
    for s_node in all_subs:
        if clean_macro and clean_macro != "outro" and s_node.parent_slug != clean_macro:
            continue
        cand_norms = [_norm_txt(s_node.name)] + [_norm_txt(a) for a in (s_node.aliases or [])]
        if norm_query in cand_norms:
            return {
                "macro_slug": s_node.parent_slug or clean_macro or "b2b_gestao_marketing",
                "subniche_slug": s_node.slug,
                "subniche_name": s_node.name,
                "resolution_mode": "semantic_alias_reused",
                "similarity": 1.0,
                "is_custom": s_node.status != "canonical",
            }

    # 2b. Similaridade vetorial híbrida (char_wb 3..5-grams + word 1..2-grams) para capturar variações ortográficas e sinônimos próximos
    candidates = [
        s for s in all_subs
        if (not clean_macro or clean_macro == "outro" or s.parent_slug == clean_macro)
    ] or all_subs

    corpus_docs = [
        _norm_txt(f"{c.name} {' '.join(c.aliases or [])} {c.name}")
        for c in candidates
    ]
    vec_char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    mat_char = vec_char.fit_transform(corpus_docs + [norm_query])
    sims_char = cosine_similarity(mat_char[-1:], mat_char[:-1])[0]

    vec_word = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    mat_word = vec_word.fit_transform(corpus_docs + [norm_query])
    sims_word = cosine_similarity(mat_word[-1:], mat_word[:-1])[0]

    # Combina similaridade lexical e morfológica (permite pegar "implante dentario carga imediata" <-> "Implantodontia, Prótese Protocolo & Carga Imediata")
    combined_sims = [0.55 * float(sc) + 0.45 * float(sw) for sc, sw in zip(sims_char, sims_word)]
    # Também mede cobertura de tokens da query dentro do candidato (quando o usuário digita versão curta exata de um subnicho composto)
    q_toks = {t for t in norm_query.split() if len(t) >= 4}
    for idx, doc_str in enumerate(corpus_docs):
        if q_toks:
            doc_toks = set(doc_str.split())
            overlap_recall = len(q_toks & doc_toks) / len(q_toks)
            if overlap_recall >= 0.75 and len(q_toks) >= 2:
                combined_sims[idx] = max(combined_sims[idx], 0.88 + 0.10 * overlap_recall)

    best_idx = max(range(len(candidates)), key=lambda i: combined_sims[i])
    best_sim = round(float(combined_sims[best_idx]), 4)
    best_node = candidates[best_idx]

    if best_sim >= similarity_threshold:
        cur_aliases = list(best_node.aliases or [])
        if raw_custom.lower() not in {a.lower() for a in cur_aliases}:
            best_node.aliases = (cur_aliases + [raw_custom[:120]])[:25]
            db.commit()
        return {
            "macro_slug": best_node.parent_slug or clean_macro or "b2b_gestao_marketing",
            "subniche_slug": best_node.slug,
            "subniche_name": best_node.name,
            "resolution_mode": "semantic_alias_reused",
            "similarity": best_sim,
            "is_custom": best_node.status != "canonical",
        }

    # 2c. Subnicho genuinamente inédito -> cria nó `learned_custom` + `PrismaSubnicheDossier` dedicado!
    inferred_macro = (
        clean_macro
        if (clean_macro and clean_macro != "outro")
        else (best_node.parent_slug if best_sim >= 0.25 else "b2b_gestao_marketing")
    )
    macro_node = db.query(PrismaTaxonomyNode).filter(
        PrismaTaxonomyNode.slug == inferred_macro,
        PrismaTaxonomyNode.level == "macro",
    ).first()
    macro_meta = next((m for m in CANONICAL_MACROS if m["slug"] == inferred_macro), CANONICAL_MACROS[7])

    new_slug = f"custom_{slugify_tax(raw_custom)[:85]}"
    existing_custom = db.query(PrismaTaxonomyNode).filter(PrismaTaxonomyNode.slug == new_slug).first()
    if not existing_custom:
        new_node = PrismaTaxonomyNode(
            slug=new_slug,
            level="subniche",
            parent_slug=inferred_macro,
            name=raw_custom[:210],
            aliases=[norm_query[:120]],
            regulatory_body=macro_node.regulatory_body if macro_node else macro_meta["regulatory_body"],
            default_sales_cycle=macro_node.default_sales_cycle if macro_node else macro_meta["default_sales_cycle"],
            calendar_tag=macro_node.calendar_tag if macro_node else macro_meta["calendar_tag"],
            status="learned_custom",
            studies_count=0,
            metadata_json={"origin": "user_outro_field", "closest_canonical": best_node.slug, "closest_sim": best_sim},
        )
        db.add(new_node)

        new_dossier = PrismaSubnicheDossier(
            subniche_slug=new_slug,
            macro_slug=inferred_macro,
            subniche_name=raw_custom[:210],
            status="learned_custom",
            macro_context={
                "macro_name": macro_node.name if macro_node else macro_meta["name"],
                "regulatory_body": macro_meta["regulatory_body"],
                "default_sales_cycle": macro_meta["default_sales_cycle"],
                "calendar_tag": macro_meta["calendar_tag"],
                "porter_five_forces": macro_meta["porter_summary"],
            },
            red_ocean_promises=list(macro_meta["red_ocean_promises"]),
            typical_price_bands=list(macro_meta["price_bands"]),
            common_bonuses_guarantees=dict(macro_meta["bonuses_guarantees"]),
            baseline_swot={
                "strengths_valued": ["Especialização clara no subnicho", "Diagnóstico técnico transparente"],
                "weaknesses_common": ["Promessas genéricas herdadas do mercado amplo"],
                "opportunities": [f"Ser a primeira referência estruturada e educativa em {raw_custom[:120]}"],
                "threats": ["Comparação superficial com generalistas mais baratos"],
            },
            baseline_errc={
                "eliminar": list(macro_meta["red_ocean_promises"][:2]),
                "reduzir": ["Atrito de entendimento sobre como funciona a entrega"],
                "elevar": ["Evidência pública e clareza de critério"],
                "criar": [f"Método proprietário específico para {raw_custom[:120]}"],
            },
            schwartz_sophistication_stage=int(macro_meta["sophistication_stage"]),
            canonical_ceps=_default_ceps_for_subniche(raw_custom[:100], macro_meta["name"]),
            absa_pain_matrix=_default_absa_prior(),
            reference_competitors=[],
            studies_contributed_count=0,
        )
        db.add(new_dossier)
        db.commit()

    return {
        "macro_slug": inferred_macro,
        "subniche_slug": new_slug,
        "subniche_name": raw_custom[:210],
        "resolution_mode": "new_custom_registered",
        "similarity": best_sim,
        "is_custom": True,
    }
