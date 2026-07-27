from typing import Dict, Any, List

class MetricsCalculator:
    """
    Calculadora Científica de Métricas, KPIs e Matriz Neuroquímica do Orion.
    """

    @staticmethod
    def calculate_engagement_rate(likes: int, comments: int, shares: int, saves: int, followers: int) -> float:
        """Calcula a taxa de engajamento baseada no total de seguidores."""
        if not followers or followers <= 0:
            return 0.0
        total_interactions = (likes or 0) + (comments or 0) + (shares or 0) + (saves or 0)
        return round((total_interactions / followers) * 100, 2)

    @staticmethod
    def calculate_virality_score(views: int, saves: int, shares: int) -> float:
        """Calcula o índice de viralidade (0 a 100) priorizando compartilhamentos e salvamentos."""
        if not views or views <= 0:
            return 0.0
        weighted = ((shares or 0) * 3) + ((saves or 0) * 2)
        score = (weighted / views) * 1000
        return min(round(score, 2), 100.0)

    @staticmethod
    def calculate_neuro_matrix(copy_text: str) -> Dict[str, int]:
        """
        Analisa a cópia ou briefing e estima a distribuição Neuroquímica:
        - Dopamina (Ganho, Desejo, Novidade, Status)
        - Ocitocina (Comunidade, Pertencimento, Vulnerabilidade)
        - Serotonina (Segurança, Prova Social, Autoridade)
        """
        if not copy_text:
            return {"dopamine": 33, "oxytocin": 33, "serotonin": 34}

        text_lower = copy_text.lower()

        dopamine_keywords = ["dinheiro", "lucro", "segredo", "rápido", "transformação", "resultado", "monopólio", "escalar", "milhão"]
        oxytocin_keywords = ["juntos", "família", "comunidade", "nossa", "compartilhe", "história", "vulnerável", "amigos", "unidos"]
        serotonin_keywords = ["comprovado", "garantia", "ciência", "estudo", "seguro", "certificado", "líder", "oficial", "método"]

        d_count = sum(text_lower.count(k) for k in dopamine_keywords) + 1
        o_count = sum(text_lower.count(k) for k in oxytocin_keywords) + 1
        s_count = sum(text_lower.count(k) for k in serotonin_keywords) + 1

        total = d_count + o_count + s_count
        return {
            "dopamine": int((d_count / total) * 100),
            "oxytocin": int((o_count / total) * 100),
            "serotonin": int((s_count / total) * 100),
        }
