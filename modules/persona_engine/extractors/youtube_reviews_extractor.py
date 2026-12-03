import json
import time
from typing import Dict, List
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    sync_playwright = None
    PLAYWRIGHT_AVAILABLE = False

class YoutubeReviewsExtractor:
    """
    Extrator de Objeções via YouTube (Review Mining).
    Usa o Playwright para buscar vídeos de avaliação, extrai seus IDs e 
    baixa os comentários através de uma API interna sem bloqueios.
    """
    def __init__(self):
        self.downloader = YoutubeCommentDownloader()

    def _get_top_videos(self, search_query: str, max_videos: int = 1) -> List[Dict]:
        """Faz a busca visual no Youtube via Playwright para contornar bibliotecas quebradas."""
        if not PLAYWRIGHT_AVAILABLE:
            return []
        video_data = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # URL de busca do Youtube
            url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
            print(f"[YouTube Extractor] Navegando para {url}")
            page.goto(url, wait_until="domcontentloaded")
            time.sleep(2)
            
            # Extrair os links dos vídeos renderizados
            # a#video-title
            elements = page.query_selector_all('a#video-title')
            
            for el in elements:
                title = el.get_attribute("title")
                href = el.get_attribute("href")
                if href and "/watch?v=" in href:
                    vid = href.split("v=")[1].split("&")[0]
                    video_data.append({"id": vid, "title": title})
                    if len(video_data) >= max_videos:
                        break
            browser.close()
        return video_data

    def extract(self, niche_keyword: str, max_videos: int = 1, max_comments_per_video: int = 5) -> Dict[str, List[Dict]]:
        search_query = f"{niche_keyword} review ou vale a pena"
        results = {"keyword": niche_keyword, "objections": []}
        
        try:
            videos = self._get_top_videos(search_query, max_videos=max_videos)
            
            for video in videos:
                vid = video['id']
                title = video['title']
                safe_title = title.encode('ascii', 'ignore').decode()
                print(f"[YouTube Extractor] Extraindo comentários de: {safe_title} ({vid})")
                
                comments_gen = self.downloader.get_comments(vid, sort_by=SORT_BY_POPULAR)
                count = 0
                for comment in comments_gen:
                    text = comment.get('text', '').strip()
                    if len(text) > 20: 
                        results["objections"].append({
                            "source": f"YouTube: {safe_title}",
                            "text": text,
                            "votes": comment.get('votes', 0)
                        })
                        count += 1
                        
                    if count >= max_comments_per_video:
                        break
        except Exception as e:
            print(f"[YouTube Extractor] Erro: {e}")
            
        return results

if __name__ == "__main__":
    extractor = YoutubeReviewsExtractor()
    res = extractor.extract("curso de marketing digital", max_videos=1, max_comments_per_video=5)
    print(json.dumps(res, indent=4, ensure_ascii=False))
