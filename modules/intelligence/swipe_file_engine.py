from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from database.models import SwipeAsset, SwipeSource, TacticalIntel

class SwipeFileEngine:
    """
    Engine de Ingestão, Indexação e Consulta do Cofre de Inteligência (Swipe File).
    """

    def __init__(self, db_session: Session):
        self.db = db_session

    def search_assets(self, query: str, asset_type: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Busca assets no Swipe File por correspondência em título ou conteúdo."""
        q = self.db.query(SwipeAsset)
        
        if asset_type:
            q = q.filter(SwipeAsset.asset_type == asset_type)
            
        if query:
            search_pattern = f"%{query}%"
            q = q.filter((SwipeAsset.title_or_hook.ilike(search_pattern)) | (SwipeAsset.clean_content.ilike(search_pattern)))
            
        assets = q.limit(limit).all()
        
        results = []
        for a in assets:
            results.append({
                "id": a.id,
                "asset_type": a.asset_type,
                "title_or_hook": a.title_or_hook,
                "content": a.clean_content[:200] + "..." if a.clean_content else "",
                "created_at": a.created_at.isoformat() if a.created_at else None
            })
        return results

    def add_asset(self, source_id: int, title_or_hook: str, content: str, asset_type: str = "hook") -> SwipeAsset:
        """Cadastra um novo ativo de inteligência no cofre."""
        new_asset = SwipeAsset(
            source_id=source_id,
            title_or_hook=title_or_hook,
            clean_content=content,
            asset_type=asset_type
        )
        self.db.add(new_asset)
        self.db.commit()
        self.db.refresh(new_asset)
        return new_asset
