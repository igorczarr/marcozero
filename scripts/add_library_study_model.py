import os
import sys

def main():
    path = os.path.join(os.getcwd(), 'database', 'marco_zero_models.py')
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    target = """    assets = relationship("LibraryAsset", back_populates="library_item", cascade="all, delete-orphan")
    usage_records = relationship("LibraryUsageRecord", back_populates="library_item", cascade="all, delete-orphan")
    content_assets = relationship("ContentAsset", back_populates="linked_library_item")


class LibraryAsset(Base):"""

    replacement = """    assets = relationship("LibraryAsset", back_populates="library_item", cascade="all, delete-orphan")
    usage_records = relationship("LibraryUsageRecord", back_populates="library_item", cascade="all, delete-orphan")
    content_assets = relationship("ContentAsset", back_populates="linked_library_item")
    study = relationship("LibraryItemStudy", back_populates="library_item", uselist=False, cascade="all, delete-orphan")


class LibraryItemStudy(Base):
    \"\"\"Estudo comentado e guia de implementacao pratica de cartas e ativos da biblioteca (Marco Zero).\"\"\"
    __tablename__ = "library_item_studies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    library_item_id = Column(Integer, ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    title = Column(String(255), nullable=True)
    study_text = Column(Text, nullable=False)  # Estudo comentado detalhado e guia de implementacao pratica
    practical_implementation = Column(Text, nullable=True)  # Resumo operacional ou passos de implementacao
    actionable_steps = Column(JSON, default=list, nullable=False)  # Lista de acoes recomendadas para aplicar
    key_takeaways = Column(JSON, default=list, nullable=False)  # Principais licoes e sacadas praticas
    framework_breakdown = Column(JSON, default=dict, nullable=False)  # Desconstrucao tecnica (gancho, corpo, oferta, etc.)
    target_niches = Column(JSON, default=list, nullable=False)  # Nichos mais indicados para esse modelo
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    library_item = relationship("LibraryItem", back_populates="study")


class LibraryAsset(Base):"""

    if target in content:
        new_content = content.replace(target, replacement, 1)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Successfully updated database/marco_zero_models.py")
    else:
        print("Target not found directly, checking normalized...")
        # Check if already added
        if "class LibraryItemStudy" in content:
            print("LibraryItemStudy already exists in marco_zero_models.py")
        else:
            # Normalize newlines
            c_norm = content.replace("\r\n", "\n")
            t_norm = target.replace("\r\n", "\n")
            r_norm = replacement.replace("\r\n", "\n")
            if t_norm in c_norm:
                c_norm = c_norm.replace(t_norm, r_norm, 1)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(c_norm)
                print("Successfully updated database/marco_zero_models.py (normalized)")
            else:
                print("Could not match target even with normalized lines!")

if __name__ == '__main__':
    main()
