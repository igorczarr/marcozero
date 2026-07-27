import os
import glob
import fitz  # PyMuPDF
import chromadb
from chromadb.utils import embedding_functions

# Configuração de caminhos
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SWIPEFILE_DIR = os.path.join(BASE_DIR, "database", "swipefile")
CHROMA_DB_DIR = os.path.join(BASE_DIR, "database", "chroma_db")

# Inicia o cliente Chroma local
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)

# Usando modelo local leve (MiniLM) para evitar problemas de compatibilidade da lib do Gemini com ChromaDB atual
embedding_function = embedding_functions.DefaultEmbeddingFunction()

# Obtém ou cria a coleção para o RAG
collection = chroma_client.get_or_create_collection(
    name="orion_swipefile",
    embedding_function=embedding_function
)

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extrai todo o texto de um arquivo PDF usando PyMuPDF."""
    text = ""
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text("text") + "\n\n"
        doc.close()
    except Exception as e:
        print(f"[ERRO] Falha ao ler o PDF {pdf_path}: {e}")
    return text

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """Divide um texto muito longo em pedaços (chunks) menores, preservando algum overlap."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def ingest_swipefiles():
    print(f"[START] Iniciando Ingestao de PDFs na pasta: {SWIPEFILE_DIR}")
    
    if not os.path.exists(SWIPEFILE_DIR):
        print("[ERRO] A pasta do Swipefile nao foi encontrada!")
        return

    # Busca todos os PDFs recursivamente
    pdf_files = glob.glob(os.path.join(SWIPEFILE_DIR, "**", "*.pdf"), recursive=True)
    
    if not pdf_files:
        print("[INFO] Nenhum arquivo PDF encontrado na pasta.")
        return
        
    print(f"[INFO] Foram encontrados {len(pdf_files)} PDFs. Iniciando processamento...\n")

    for idx, pdf_path in enumerate(pdf_files):
        filename = os.path.basename(pdf_path)
        category = os.path.basename(os.path.dirname(pdf_path))
        print(f"[{idx+1}/{len(pdf_files)}] Lendo: {filename} (Categoria: {category})")
        
        # 1. Extração
        content = extract_text_from_pdf(pdf_path)
        if not content.strip():
            print("[AVISO] PDF vazio ou inacessivel. Pulando.")
            continue
            
        # 2. Chunking
        chunks = chunk_text(content, chunk_size=800, overlap=150)
        
        # 3. Preparando para o ChromaDB
        documents = []
        metadatas = []
        ids = []
        
        for i, chunk in enumerate(chunks):
            documents.append(chunk)
            metadatas.append({
                "source": filename,
                "category": category,
                "path": pdf_path,
                "chunk_index": i
            })
            ids.append(f"{filename}_chunk_{i}")
        
        # 4. Inserção (upsert para atualizar se já existir)
        try:
            collection.upsert(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"[OK] Inseridos {len(chunks)} fragmentos no ChromaDB.")
        except Exception as e:
            print(f"[ERRO] Falha ao salvar chunks no ChromaDB para {filename}: {e}")
            
    print("\n[SUCESSO] Ingestao concluida com sucesso! Os PDFs foram injetados no Cerebro RAG.")

if __name__ == "__main__":
    ingest_swipefiles()
