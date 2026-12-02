import os

BASE_DIR = r"c:\Users\igorc\OneDrive\Desktop\orion-social-suite\frontend\app\dashboard"

layout_tsx = """import Link from 'next/link';
import { Home, Users, Target, BookOpen, PenTool, LayoutTemplate, MessageSquare, LogOut } from 'lucide-react';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-screen bg-neutral-900 text-white font-sans">
      {/* Sidebar do Cliente */}
      <aside className="w-64 bg-neutral-950 border-r border-neutral-800 flex flex-col">
        <div className="p-6">
          <h1 className="text-2xl font-bold tracking-tighter text-white">ORION</h1>
          <p className="text-xs text-neutral-500 mt-1">Client Portal</p>
        </div>
        
        <nav className="flex-1 px-4 space-y-2 mt-4">
          <Link href="/dashboard" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors">
            <Home className="w-4 h-4" />
            Início
          </Link>
          
          <div className="pt-4 pb-2">
            <p className="px-3 text-xs font-semibold text-neutral-500 uppercase tracking-wider">Entregáveis (Drip Feed)</p>
          </div>
          
          <Link href="/dashboard/vol1" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors">
            <Users className="w-4 h-4" />
            Vol 1: Persona
          </Link>
          <Link href="/dashboard/vol2" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors opacity-50 cursor-not-allowed">
            <Target className="w-4 h-4" />
            Vol 2: Branding (Em breve)
          </Link>
          <Link href="/dashboard/vol3" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors opacity-50 cursor-not-allowed">
            <BookOpen className="w-4 h-4" />
            Vol 3: Mercado (Em breve)
          </Link>
          <Link href="/dashboard/vol4" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors opacity-50 cursor-not-allowed">
            <PenTool className="w-4 h-4" />
            Vol 4: Copywriting (Em breve)
          </Link>
          <Link href="/dashboard/vol5" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors opacity-50 cursor-not-allowed">
            <LayoutTemplate className="w-4 h-4" />
            Vol 5: Conteúdo (Em breve)
          </Link>

          <div className="pt-4 pb-2">
            <p className="px-3 text-xs font-semibold text-neutral-500 uppercase tracking-wider">Suporte</p>
          </div>

          <Link href="/dashboard/comunicacao" className="flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-md hover:bg-neutral-800 text-neutral-300 hover:text-white transition-colors">
            <MessageSquare className="w-4 h-4" />
            Comunicação
          </Link>
        </nav>
        
        <div className="p-4 border-t border-neutral-800">
          <button className="flex items-center gap-3 px-3 py-2 w-full text-sm font-medium rounded-md hover:bg-red-900/30 text-red-400 hover:text-red-300 transition-colors">
            <LogOut className="w-4 h-4" />
            Sair
          </button>
        </div>
      </aside>

      {/* Área Principal */}
      <main className="flex-1 overflow-y-auto bg-neutral-900 p-8">
        {children}
      </main>
    </div>
  );
}
"""

page_tsx = """export default function DashboardHome() {
  return (
    <div className="max-w-5xl mx-auto">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Bem-vindo ao ORION</h1>
        <p className="text-neutral-400">Complete o Formulário de Inteligência Estratégica para destravar o Motor de Geração.</p>
      </header>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Formulário Principal */}
        <div className="lg:col-span-2 bg-neutral-950 border border-neutral-800 p-6 rounded-xl shadow-sm">
          <h2 className="text-xl font-semibold mb-4 text-white">1. Briefing Estratégico</h2>
          <div className="h-64 border-2 border-dashed border-neutral-800 rounded-lg flex items-center justify-center text-neutral-500">
            [ Formulário de Briefing Estratégico Aqui ]
          </div>
        </div>

        {/* Assets Modals Area */}
        <div className="space-y-4">
          <div className="bg-neutral-950 border border-neutral-800 p-6 rounded-xl shadow-sm">
            <h2 className="text-lg font-semibold mb-3 text-white">2. Assets de Marca</h2>
            <ul className="space-y-3">
              <li className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                <span className="text-sm font-medium text-neutral-300">Paleta de Cores</span>
                <button className="text-xs bg-white text-black px-3 py-1 rounded-md font-semibold">Adicionar</button>
              </li>
              <li className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                <span className="text-sm font-medium text-neutral-300">Tipografia</span>
                <button className="text-xs bg-white text-black px-3 py-1 rounded-md font-semibold">Adicionar</button>
              </li>
              <li className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                <span className="text-sm font-medium text-neutral-300">Logos</span>
                <button className="text-xs bg-white text-black px-3 py-1 rounded-md font-semibold">Adicionar</button>
              </li>
              <li className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                <span className="text-sm font-medium text-neutral-300">Referências</span>
                <button className="text-xs bg-white text-black px-3 py-1 rounded-md font-semibold">Adicionar</button>
              </li>
              <li className="flex items-center justify-between p-3 bg-neutral-900 rounded-lg border border-neutral-800">
                <span className="text-sm font-medium text-neutral-300">Links</span>
                <button className="text-xs bg-white text-black px-3 py-1 rounded-md font-semibold">Adicionar</button>
              </li>
            </ul>
          </div>
          
          <button className="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-3 rounded-xl transition-colors">
            Processar Inteligência
          </button>
        </div>
      </div>
    </div>
  );
}
"""

comunicacao_tsx = """export default function Comunicacao() {
  return (
    <div className="max-w-4xl mx-auto h-[80vh] flex flex-col bg-neutral-950 border border-neutral-800 rounded-xl overflow-hidden shadow-sm">
      <header className="p-4 border-b border-neutral-800 bg-neutral-950">
        <h1 className="text-lg font-bold text-white">Comunicação Direta</h1>
        <p className="text-sm text-neutral-400">Fale diretamente com a equipe estratégica da VRTICE.</p>
      </header>
      
      <div className="flex-1 p-6 overflow-y-auto space-y-4">
        <div className="flex flex-col gap-1 items-start">
          <div className="bg-neutral-800 text-white px-4 py-2 rounded-2xl rounded-tl-none max-w-md text-sm">
            Olá! Seja bem-vindo ao projeto ORION. Já revisamos seus materiais iniciais. Qualquer dúvida, é só mandar aqui.
          </div>
          <span className="text-xs text-neutral-500">Equipe VRTICE • 10:42</span>
        </div>
      </div>

      <div className="p-4 border-t border-neutral-800 bg-neutral-900">
        <div className="flex gap-2">
          <input type="text" placeholder="Digite sua mensagem..." className="flex-1 bg-neutral-950 border border-neutral-700 text-white rounded-lg px-4 py-2 focus:outline-none focus:border-indigo-500" />
          <button className="bg-indigo-600 hover:bg-indigo-500 text-white px-6 py-2 rounded-lg font-medium transition-colors">Enviar</button>
        </div>
      </div>
    </div>
  );
}
"""

def write_placeholder(path, title):
    content = f"""export default function {title.replace(' ', '')}() {{
  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">{title}</h1>
        <p className="text-neutral-400">Este módulo será liberado de acordo com o cronograma do projeto.</p>
      </header>
      
      <div className="bg-neutral-950 border border-neutral-800 rounded-xl p-12 flex flex-col items-center justify-center text-center">
        <div className="w-16 h-16 border-4 border-neutral-800 border-t-indigo-500 rounded-full animate-spin mb-6"></div>
        <h2 className="text-xl font-semibold text-white mb-2">Processando Inteligência...</h2>
        <p className="text-neutral-500 max-w-md">
          A inteligência artificial está analisando milhares de dados no momento. 
          Você receberá uma notificação quando o relatório estiver pronto.
        </p>
      </div>
    </div>
  );
}}"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

with open(os.path.join(BASE_DIR, "layout.tsx"), "w", encoding="utf-8") as f:
    f.write(layout_tsx)

with open(os.path.join(BASE_DIR, "page.tsx"), "w", encoding="utf-8") as f:
    f.write(page_tsx)

with open(os.path.join(BASE_DIR, "comunicacao", "page.tsx"), "w", encoding="utf-8") as f:
    f.write(comunicacao_tsx)

write_placeholder(os.path.join(BASE_DIR, "vol1", "page.tsx"), "Volume 1: Persona & Psicografia")
write_placeholder(os.path.join(BASE_DIR, "vol2", "page.tsx"), "Volume 2: Branding & Posicionamento")
write_placeholder(os.path.join(BASE_DIR, "vol3", "page.tsx"), "Volume 3: Mercado & Competitividade")
write_placeholder(os.path.join(BASE_DIR, "vol4", "page.tsx"), "Volume 4: Copywriting & Arsenal")
write_placeholder(os.path.join(BASE_DIR, "vol5", "page.tsx"), "Volume 5: Linha Editorial")

print("Nova arquitetura frontend criada.")
