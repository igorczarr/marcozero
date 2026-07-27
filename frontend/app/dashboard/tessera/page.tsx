"use client";

import { useEffect, useState, useRef } from "react";
import { OrionAPI } from "@/lib/api";
import { useTenant } from "@/contexts/TenantContext";
import { Plus, GripVertical, Trash2, Edit2, Calendar, User as UserIcon, X, Check } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export default function TesseraPage() {
  const { tenantInfo } = useTenant() as any;
  const [columns, setColumns] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  
  const [draggedTask, setDraggedTask] = useState<any>(null);
  const [draggedColumn, setDraggedColumn] = useState<any>(null);
  
  // Modals
  const [isTaskModalOpen, setIsTaskModalOpen] = useState(false);
  const [isColumnModalOpen, setIsColumnModalOpen] = useState(false);
  const [currentTask, setCurrentTask] = useState<any>(null);
  const [currentColumnId, setCurrentColumnId] = useState<number | null>(null);
  const [newColumnName, setNewColumnName] = useState("");

  const fetchColumns = async () => {
    if (!tenantInfo?.id) return;
    try {
      const data = await OrionAPI.getTesseraColumns(tenantInfo.id);
      setColumns(data);
    } catch (e) {
      console.error("Erro ao carregar Tessera:", e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchColumns();
  }, [tenantInfo]);

  // DRAG AND DROP HANDLERS FOR TASKS
  const handleDragStartTask = (e: React.DragEvent, task: any) => {
    setDraggedTask(task);
    e.dataTransfer.effectAllowed = "move";
    // For visual feedback
    setTimeout(() => {
      (e.target as HTMLElement).style.opacity = "0.5";
    }, 0);
  };

  const handleDragEndTask = (e: React.DragEvent) => {
    (e.target as HTMLElement).style.opacity = "1";
    setDraggedTask(null);
  };

  const handleDragOverColumn = (e: React.DragEvent) => {
    e.preventDefault(); // Necessary to allow dropping
    e.dataTransfer.dropEffect = "move";
  };

  const handleDropTask = async (e: React.DragEvent, targetColumnId: number) => {
    e.preventDefault();
    if (!draggedTask) return;
    if (draggedTask.column_id === targetColumnId) return; // Same column
    
    // Optimistic UI Update
    const updatedColumns = columns.map(col => {
      if (col.id === draggedTask.column_id) {
        return { ...col, tasks: col.tasks.filter((t: any) => t.id !== draggedTask.id) };
      }
      if (col.id === targetColumnId) {
        return { ...col, tasks: [...col.tasks, { ...draggedTask, column_id: targetColumnId }] };
      }
      return col;
    });
    setColumns(updatedColumns);

    // Backend call
    try {
      await OrionAPI.updateTesseraTask(draggedTask.id, { column_id: targetColumnId });
      fetchColumns(); // refresh properly
    } catch (err) {
      console.error("Falha ao mover tarefa", err);
      fetchColumns(); // revert on fail
    }
  };

  // CRUD HANDLERS
  const handleSaveTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentColumnId || !currentTask?.title) return;
    
    try {
      if (currentTask.id) {
        await OrionAPI.updateTesseraTask(currentTask.id, currentTask);
      } else {
        await OrionAPI.createTesseraTask(currentColumnId, currentTask);
      }
      setIsTaskModalOpen(false);
      fetchColumns();
    } catch (err) {
      console.error("Erro ao salvar tarefa:", err);
    }
  };

  const handleDeleteTask = async (taskId: number) => {
    if(!confirm("Tem a certeza que deseja eliminar esta tarefa?")) return;
    try {
      await OrionAPI.deleteTesseraTask(taskId);
      fetchColumns();
    } catch(err) {
      console.error("Erro ao eliminar tarefa:", err);
    }
  };

  const handleSaveColumn = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newColumnName.trim()) return;
    try {
      await OrionAPI.createTesseraColumn(tenantInfo.id, { name: newColumnName, order_index: columns.length });
      setIsColumnModalOpen(false);
      setNewColumnName("");
      fetchColumns();
    } catch (err) {
      console.error("Erro ao criar coluna:", err);
    }
  };

  const handleDeleteColumn = async (columnId: number) => {
    if(!confirm("CUIDADO: Eliminar uma coluna apaga todas as suas tarefas. Continuar?")) return;
    try {
      await OrionAPI.deleteTesseraColumn(columnId);
      fetchColumns();
    } catch (err) {
      console.error("Erro ao deletar coluna:", err);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64 text-[#d4af37]">
        Sincronizando Tessera...
      </div>
    );
  }

  return (
    <div className="flex flex-col h-[calc(100vh-120px)] w-full">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-abhaya text-white font-bold tracking-wider">Tessera</h1>
          <p className="text-xs font-mono text-gray-500 uppercase tracking-widest mt-1">Gestão de Projetos e Operações Táticas</p>
        </div>
        <button 
          onClick={() => setIsColumnModalOpen(true)}
          className="flex items-center gap-2 px-4 py-2 bg-[#d4af37]/10 text-[#d4af37] border border-[#d4af37]/30 rounded-lg hover:bg-[#d4af37]/20 transition-all font-mono text-[10px] uppercase tracking-widest font-bold"
        >
          <Plus size={14} /> Nova Coluna
        </button>
      </div>

      <div className="flex-1 overflow-x-auto custom-scrollbar pb-4">
        <div className="flex gap-6 h-full items-start">
          
          {columns.map(col => (
            <div 
              key={col.id} 
              className="min-w-[320px] w-[320px] max-h-full flex flex-col bg-[#050505]/60 border border-white/5 rounded-xl glass-panel"
              onDragOver={handleDragOverColumn}
              onDrop={(e) => handleDropTask(e, col.id)}
            >
              {/* Column Header */}
              <div className="p-4 border-b border-white/5 flex items-center justify-between group/col">
                <h3 className="font-bold text-white uppercase text-xs tracking-wider flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-[#d4af37]"></div>
                  {col.name}
                  <span className="text-gray-500 text-[10px] bg-white/5 px-2 py-0.5 rounded-full">{col.tasks?.length || 0}</span>
                </h3>
                <button 
                  onClick={() => handleDeleteColumn(col.id)}
                  className="text-gray-600 hover:text-red-500 opacity-0 group-hover/col:opacity-100 transition-all"
                >
                  <Trash2 size={14} />
                </button>
              </div>

              {/* Tasks List */}
              <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-3 custom-scrollbar">
                {col.tasks?.map((task: any) => (
                  <div 
                    key={task.id}
                    draggable
                    onDragStart={(e) => handleDragStartTask(e, task)}
                    onDragEnd={handleDragEndTask}
                    className="bg-[#0a0a0a] border border-white/10 hover:border-[#d4af37]/40 rounded-lg p-3 cursor-grab active:cursor-grabbing group/task transition-all shadow-sm"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <span className={`text-[8px] font-mono font-bold uppercase tracking-widest px-2 py-0.5 rounded ${
                        task.priority === 'high' ? 'bg-orange-500/10 text-orange-400' :
                        task.priority === 'urgent' ? 'bg-red-500/10 text-red-400' :
                        'bg-blue-500/10 text-blue-400'
                      }`}>
                        {task.priority}
                      </span>
                      <div className="flex gap-1 opacity-0 group-hover/task:opacity-100 transition-all">
                        <button 
                          onClick={() => { setCurrentTask(task); setCurrentColumnId(col.id); setIsTaskModalOpen(true); }}
                          className="text-gray-500 hover:text-[#d4af37]"
                        >
                          <Edit2 size={12} />
                        </button>
                        <button onClick={() => handleDeleteTask(task.id)} className="text-gray-500 hover:text-red-500">
                          <Trash2 size={12} />
                        </button>
                      </div>
                    </div>
                    <h4 className="text-sm text-gray-200 font-bold mb-1 leading-snug">{task.title}</h4>
                    {task.description && <p className="text-[10px] text-gray-500 line-clamp-2 mb-3">{task.description}</p>}
                    
                    <div className="flex items-center justify-between mt-3 pt-3 border-t border-white/5">
                      <div className="flex items-center gap-1.5 text-[9px] font-mono text-gray-500">
                        <UserIcon size={10} /> {task.assigned_to || "N/A"}
                      </div>
                      {task.due_date && (
                        <div className="flex items-center gap-1.5 text-[9px] font-mono text-gray-500">
                          <Calendar size={10} /> {new Date(task.due_date).toLocaleDateString()}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {/* Add Task Button */}
              <div className="p-3 border-t border-white/5">
                <button 
                  onClick={() => {
                    setCurrentTask({ title: "", description: "", priority: "normal", assigned_to: "" });
                    setCurrentColumnId(col.id);
                    setIsTaskModalOpen(true);
                  }}
                  className="w-full py-2 flex items-center justify-center gap-2 text-xs font-mono tracking-widest uppercase text-gray-500 hover:text-[#d4af37] hover:bg-white/5 rounded-lg transition-all"
                >
                  <Plus size={14} /> Nova Tarefa
                </button>
              </div>
            </div>
          ))}

          {columns.length === 0 && (
            <div className="w-full h-full flex flex-col items-center justify-center text-gray-500 font-mono text-xs uppercase tracking-widest border-2 border-dashed border-white/10 rounded-2xl">
              Nenhuma coluna criada. Adicione a primeira coluna para iniciar o Kanban.
            </div>
          )}

        </div>
      </div>

      {/* MODALS */}
      <AnimatePresence>
        {isColumnModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm">
            <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }} className="w-full max-w-md bg-[#0a0a0a] border border-white/10 rounded-2xl p-6">
              <h2 className="text-xl font-bold text-white mb-4">Nova Coluna</h2>
              <form onSubmit={handleSaveColumn}>
                <input type="text" value={newColumnName} onChange={e => setNewColumnName(e.target.value)} placeholder="Nome da Coluna (ex: Backlog, Em Andamento)" className="w-full bg-[#121927] border border-white/10 rounded-lg p-3 text-white text-sm focus:border-[#d4af37] outline-none mb-4" autoFocus required />
                <div className="flex gap-3 justify-end">
                  <button type="button" onClick={() => setIsColumnModalOpen(false)} className="px-4 py-2 text-xs text-gray-400 hover:text-white uppercase font-mono tracking-widest">Cancelar</button>
                  <button type="submit" className="px-4 py-2 bg-[#d4af37] text-black font-bold uppercase tracking-widest text-xs rounded-lg hover:bg-[#b5952f] transition-all">Criar</button>
                </div>
              </form>
            </motion.div>
          </div>
        )}

        {isTaskModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm">
            <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }} className="w-full max-w-lg bg-[#0a0a0a] border border-white/10 rounded-2xl p-6">
              <h2 className="text-xl font-bold text-white mb-4">{currentTask?.id ? "Editar Tarefa" : "Nova Tarefa"}</h2>
              <form onSubmit={handleSaveTask} className="flex flex-col gap-4">
                <div>
                  <label className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-1 block">Título</label>
                  <input type="text" value={currentTask?.title || ""} onChange={e => setCurrentTask({...currentTask, title: e.target.value})} className="w-full bg-[#121927] border border-white/10 rounded-lg p-2.5 text-white text-sm focus:border-[#d4af37] outline-none" required />
                </div>
                <div>
                  <label className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-1 block">Descrição</label>
                  <textarea value={currentTask?.description || ""} onChange={e => setCurrentTask({...currentTask, description: e.target.value})} className="w-full bg-[#121927] border border-white/10 rounded-lg p-2.5 text-white text-sm focus:border-[#d4af37] outline-none min-h-[80px]" />
                </div>
                <div className="flex gap-4">
                  <div className="flex-1">
                    <label className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-1 block">Responsável</label>
                    <input type="text" value={currentTask?.assigned_to || ""} onChange={e => setCurrentTask({...currentTask, assigned_to: e.target.value})} className="w-full bg-[#121927] border border-white/10 rounded-lg p-2 text-white text-sm focus:border-[#d4af37] outline-none" />
                  </div>
                  <div className="flex-1">
                    <label className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-1 block">Prioridade</label>
                    <select value={currentTask?.priority || "normal"} onChange={e => setCurrentTask({...currentTask, priority: e.target.value})} className="w-full bg-[#121927] border border-white/10 rounded-lg p-2 text-white text-sm focus:border-[#d4af37] outline-none">
                      <option value="low">Baixa</option>
                      <option value="normal">Normal</option>
                      <option value="high">Alta</option>
                      <option value="urgent">Urgente</option>
                    </select>
                  </div>
                </div>
                <div className="flex gap-3 justify-end mt-4">
                  <button type="button" onClick={() => setIsTaskModalOpen(false)} className="px-4 py-2 text-xs text-gray-400 hover:text-white uppercase font-mono tracking-widest">Cancelar</button>
                  <button type="submit" className="px-4 py-2 bg-[#d4af37] text-black font-bold uppercase tracking-widest text-xs rounded-lg hover:bg-[#b5952f] transition-all">Salvar</button>
                </div>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
