import sys
import os
import time
import json
from datetime import datetime, timezone
from dotenv import load_dotenv
import yt_dlp

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Ensure we can import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import Tenant, SwipeSource, SwipeAsset, SocialInsight
from modules.workers.worker_transcripts import TranscriptExtractorWorker

load_dotenv()

class YouTubeDeepMiner:
    """
    O GRANDE CENSO (Fase 4).
    Varre nichos específicos no YouTube, extrai os vídeos mais relevantes,
    baixa as transcrições (Scripts) e minera os Top Comentários (Dores/Desejos).
    """
    def __init__(self):
        self.db = SessionLocal()
        self.transcript_extractor = TranscriptExtractorWorker()
        # Tenant fixo para testes/crescimento
        self.tenant = self.db.query(Tenant).first()
        if not self.tenant:
            self.tenant = Tenant(name="Orion Master Tenant", email="admin@orion.local")
            self.db.add(self.tenant)
            self.db.commit()

    def mine_niche(self, niche_query: str, max_videos: int = 1000):
        print(f"\n🕵️‍♂️ [DEEP MINER] Iniciando varredura no nicho: '{niche_query}' (Alvo: {max_videos} vídeos)")
        
        # 1. Busca os vídeos via yt-dlp
        ydl_opts_search = {
            'quiet': True,
            'extract_flat': True,
            'force_generic_extractor': False
        }
        
        # Buscamos os IDs primeiro
        search_query = f"ytsearch{max_videos}:{niche_query}"
        
        with yt_dlp.YoutubeDL(ydl_opts_search) as ydl:
            try:
                search_results = ydl.extract_info(search_query, download=False)
            except Exception as e:
                print(f" ⚠️ Erro na busca por '{niche_query}': {e}")
                return
                
        if 'entries' not in search_results:
            print(f" ⚠️ Nenhum resultado encontrado para '{niche_query}'")
            return
            
        entries = search_results['entries']
        print(f" 📊 Encontrados {len(entries)} vídeos para processar em '{niche_query}'.")
        
        # Cria ou recupera a Fonte no Banco
        source_name = f"YouTube - {niche_query}"
        source = self.db.query(SwipeSource).filter_by(name=source_name).first()
        if not source:
            source = SwipeSource(
                name=source_name,
                category="YouTube Search",
                market=niche_query
            )
            self.db.add(source)
            self.db.commit()

        # Processar cada vídeo
        for i, entry in enumerate(entries):
            video_id = entry.get('id')
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            video_title = entry.get('title', 'Sem título')
            
            print(f"\n   [{i+1}/{len(entries)}] 🎬 Ingerindo: {video_title} ({video_id})")
            
            # Verificar se já processamos
            existing = self.db.query(SwipeAsset).filter_by(source_id=source.id, original_url=video_url).first()
            if existing:
                print(f"      ⏭️ Vídeo já processado. Pulando...")
                continue
                
            # 2. Puxar a Transcrição (Script)
            print("      🎧 Extraindo Transcrição...")
            transcript_text = self.transcript_extractor.extract_video_transcript(video_id)
            if not transcript_text:
                transcript_text = "[FALHA NA TRANSCRIÇÃO - REQUER DOWNLOD ÁUDIO DIRETO]"
                
            asset = SwipeAsset(
                source_id=source.id,
                tenant_id=self.tenant.id,
                title_or_hook=video_title,
                original_url=video_url,
                clean_content=transcript_text,
                asset_type="video_transcript"
            )
            self.db.add(asset)
            self.db.commit()
            print("      ✅ Transcrição salva.")
            
            # 3. Puxar Top Comentários
            print("      💬 Minerando Comentários...")
            ydl_opts_comments = {
                'quiet': True,
                'skip_download': True,
                'getcomments': True,
                'extractor_args': {'youtube': {'comment_sort': ['top'], 'max_comments': ['20', 'all', 'all']}}
            }
            
            try:
                with yt_dlp.YoutubeDL(ydl_opts_comments) as ydl_c:
                    video_info = ydl_c.extract_info(video_url, download=False)
                    comments = video_info.get('comments', [])
                    
                    if comments:
                        print(f"      ✅ Encontrados {len(comments)} comentários. Salvando insights...")
                        for comment in comments:
                            text = comment.get('text', '')
                            like_count = comment.get('like_count', 0)
                            
                            # Filtro de relevância básico (só salva comentários com algum engajamento ou tamanho razoável)
                            if len(text) > 15:
                                insight = SocialInsight(
                                    tenant_id=self.tenant.id,
                                    platform="YouTube Comments",
                                    quote=f"[COMENTÁRIO YT] {text} (👍 {like_count})",
                                    category=niche_query,
                                    intensity="Alta" if like_count > 10 else "Média"
                                )
                                self.db.add(insight)
                        self.db.commit()
                    else:
                        print("      ⚠️ Nenhum comentário retornado (desativados ou não capturados).")
            except Exception as e:
                print(f"      ⚠️ Erro ao puxar comentários: {e}")

            # Sleep de segurança para evitar rate limits
            time.sleep(2)

if __name__ == "__main__":
    init_db()
    miner = YouTubeDeepMiner()
    
    # Lista fornecida pelo usuário
    nichos = [
        "saude", 
        "empreendedorismo", 
        "financeiro", 
        "relacionamentos", 
        "nutricao", 
        "marketing", 
        "advocacia"
    ]
    
    print("=================================================================")
    print("🚀 INICIANDO O GRANDE CENSO (MINERAÇÃO MASSIVA YT)")
    print("=================================================================")
    
    # Para o teste inicial (prova de conceito), vamos minerar 2 vídeos de 2 nichos.
    # Em produção, usaremos max_videos=1000 e varreremos a lista inteira.
    # Alterando para rodar a demonstração técnica agora:
    
    test_nichos = ["marketing e negocios"]
    test_max = 30 
    
    for nicho in test_nichos:
        miner.mine_niche(nicho, max_videos=test_max)
        
    print("\n=================================================================")
    print("🏁 GRANDE CENSO (LOTE DE TESTE) FINALIZADO.")
    print("=================================================================")
