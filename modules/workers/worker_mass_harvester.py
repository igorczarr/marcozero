import sys
import os
import time
from dotenv import load_dotenv

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from sqlalchemy.orm import Session
from urllib.parse import urlparse, parse_qs

from database.connection import SessionLocal, init_db
from database.models import SwipeSource, SwipeAsset
from modules.workers.worker_transcripts import TranscriptExtractorWorker

class MassHarvesterWorker:
    """
    O MOTOR DE MINERAÇÃO (The Harvester).
    Responsável por coletar massivamente vídeos, baixar legendas, classificar por nicho
    e armazenar na tabela SwipeAsset, pronto para a Autópsia Cognitiva.
    """
    def __init__(self):
        self.db = SessionLocal()
        self.yt_extractor = TranscriptExtractorWorker()

    def _get_or_create_source(self, name: str, category: str, market: str) -> int:
        """Cria uma fonte de tráfego se não existir (Ex: 'YouTube Shorts - B2B', 'TikTok - Comédia')"""
        source = self.db.query(SwipeSource).filter(SwipeSource.name == name).first()
        if not source:
            source = SwipeSource(name=name, category=category, market=market, authority_score=80)
            self.db.add(source)
            self.db.commit()
            self.db.refresh(source)
        return source.id

    def extract_youtube_video_id(self, url: str) -> str:
        """Extrai o ID do vídeo do YouTube a partir de diversas URLs."""
        if "youtu.be" in url:
            return url.split("/")[-1].split("?")[0]
        elif "youtube.com" in url:
            query = urlparse(url).query
            params = parse_qs(query)
            if "v" in params:
                return params["v"][0]
            elif "shorts/" in url:
                return url.split("shorts/")[-1].split("?")[0]
        return url # Assume que já é o ID se falhar

    def harvest_youtube_batch(self, urls: list, market_niche: str, tenant_id: int = None):
        """Processa um lote de URLs do YouTube, extrai transcrições e joga na esteira."""
        print(f"\n[HARVESTER] ========================================================")
        print(f"[HARVESTER] INICIANDO COLHEITA MASSIVA (YOUTUBE) - Lote: {len(urls)} vídeos")
        print(f"[HARVESTER] ========================================================\n")

        source_id = self._get_or_create_source(f"YouTube - {market_niche}", "Video", market_niche)
        sucessos = 0
        
        for url in urls:
            vid_id = self.extract_youtube_video_id(url)
            print(f"    🎣 Minerando vídeo ID: {vid_id}")
            
            transcript = self.yt_extractor.extract_video_transcript(vid_id)
            if transcript:
                # O título geralmente teríamos que puxar da API do YT, mas vamos usar um placeholder descritivo
                # O ideal no futuro é integrar youtube-dl ou Yt API para puxar metadados.
                asset = SwipeAsset(
                    source_id=source_id,
                    tenant_id=tenant_id,
                    asset_type="youtube_video",
                    title_or_hook=f"YouTube Video: {vid_id}",
                    clean_content=transcript,
                    original_url=f"https://www.youtube.com/watch?v={vid_id}"
                )
                self.db.add(asset)
                self.db.commit()
                sucessos += 1
                print(f"      ✅ Transcrição salva! ({len(transcript)} caracteres)")
            else:
                print(f"      ⚠️ Falha ao obter transcrição para {vid_id}.")
                
            time.sleep(1) # Rate limit protection

        print(f"\n[HARVESTER] COLHEITA FINALIZADA. {sucessos}/{len(urls)} vídeos processados.")

    def harvest_tiktok_instagram_placeholder(self, urls: list, market_niche: str, tenant_id: int = None):
        """
        Placeholder para a integração futura do Apify e Webscraping Nativo.
        Aqui a infraestrutura chamará ferramentas de download de mídia para baixar vídeos e usar Whisper AI,
        ou raspará a legenda diretamente dependendo da disponibilidade.
        """
        print(f"\n[HARVESTER] [WEBSCRAPER MODULE] Iniciando extração de TikTok/IG...")
        print(f"    ⚠️ Módulo Webscraper em desenvolvimento. A infraestrutura para {len(urls)} URLs está pronta para receber os downloads de vídeo.")
        # Em breve, a lógica vai injetar os vídeos na tabela SwipeAsset igual ao YouTube.
        
    def fechar_conexao(self):
        self.db.close()

if __name__ == "__main__":
    load_dotenv()
    try:
        init_db()
    except Exception as e:
        pass
    
    harvester = MassHarvesterWorker()
    
    # Simulação de colheita para teste
    test_urls = [
        "https://www.youtube.com/watch?v=M7FIvfx5J10", # Exemplo real
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Rick Roll
    ]
    harvester.harvest_youtube_batch(test_urls, market_niche="Entretenimento Geral")
    
    harvester.fechar_conexao()
