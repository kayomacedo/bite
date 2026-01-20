"""View da lista de tarefas"""
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
import tkinter as tk
from utils.config import COLORS


class TaskListView:
    """View para exibir a lista de tarefas"""
    
    def __init__(self, parent_frame, controller):
        self.parent_frame = parent_frame
        self.controller = controller
        self.task_widgets = {}
    
    def update_task_list(self, tasks):
        """Atualiza a lista de tarefas"""
        # Limpar widgets existentes
        for widget in list(self.parent_frame.winfo_children()):
            try:
                widget.pack_forget()
                widget.destroy()
            except:
                pass
        
        self.task_widgets = {}
        
        if not tasks:
            # Mensagem quando não há tarefas
            empty_label = ctk.CTkLabel(
                self.parent_frame,
                text="Nenhuma tarefa ainda.\nAdicione uma tarefa acima.",
                font=ctk.CTkFont(size=15),
                text_color=(COLORS['text_secondary'], COLORS['text_secondary']),
                justify=tk.CENTER
            )
            # Usar place para centralizar independente do tamanho do frame
            empty_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
            
            # Forçar atualização visual
            self.parent_frame.update_idletasks()
            self.parent_frame.update()
            return
        
        for task in tasks:
            self._create_task_widget(task)
        
        # Forçar atualização visual
        self.parent_frame.update_idletasks()
    
    def _create_task_widget(self, task):
        """Cria um widget para uma tarefa"""
        task_frame = ctk.CTkFrame(
            self.parent_frame,
            corner_radius=0,
            fg_color="transparent",
            border_width=0
        )
        task_frame.pack(fill=tk.X, pady=4, padx=0)
        
        # Checkbox
        check_size = 22
        if task['completed']:
            check_btn = ctk.CTkButton(
                task_frame,
                text="✓",
                font=ctk.CTkFont(size=11, weight="bold"),
                width=check_size,
                height=check_size,
                corner_radius=3,
                fg_color=(COLORS['primary'], COLORS['primary']),
                hover_color=("#4F46E5", "#4F46E5"),
                text_color="white",
                border_width=0,
                command=lambda tid=task['id']: self.controller.toggle_task(tid),
                cursor='hand2'
            )
        else:
            check_btn = ctk.CTkButton(
                task_frame,
                text="",
                font=ctk.CTkFont(size=12),
                width=check_size,
                height=check_size,
                corner_radius=3,
                fg_color=(COLORS['bg_main'], COLORS['bg_main']),
                hover_color=(COLORS['bg_hover'], COLORS['bg_hover']),
                text_color=(COLORS['bg_main'], COLORS['bg_main']),
                border_width=1,
                border_color=(COLORS['text_primary'], COLORS['text_primary']),
                command=lambda tid=task['id']: self.controller.toggle_task(tid),
                cursor='hand2'
            )
        check_btn.pack(side=tk.LEFT, padx=(0, 14), pady=6)
        
        # Texto da tarefa
        task_text = task['text']
        text_color = (COLORS['text_muted'], COLORS['text_muted']) if task['completed'] else (COLORS['text_primary'], COLORS['text_primary'])
        
        task_label = ctk.CTkLabel(
            task_frame,
            text=task_text,
            font=ctk.CTkFont(size=15, overstrike=task['completed']),
            anchor='w',
            justify=tk.LEFT,
            text_color=text_color,
            fg_color="transparent"
        )
        task_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=0, pady=6)
        task_label.bind('<Button-1>', lambda e, tid=task['id'], tw=task_frame: self.controller.show_task_description(tid, tw))
        task_label.configure(cursor='hand2')
        
        # Botão de descrição
        has_description = task.get('description', '').strip() != ''
        desc_btn = ctk.CTkButton(
            task_frame,
            text="◉" if has_description else "○",
            font=ctk.CTkFont(size=10, weight="normal"),
            width=24,
            height=24,
            corner_radius=4,
            fg_color=(COLORS['primary'], COLORS['primary']) if has_description else "transparent",
            hover_color=("#4F46E5", "#4F46E5") if has_description else (COLORS['bg_hover'], COLORS['bg_hover']),
            text_color="white" if has_description else (COLORS['text_muted'], COLORS['text_muted']),
            border_width=1 if not has_description else 0,
            border_color=(COLORS['border'], COLORS['border']) if not has_description else None,
            command=lambda tid=task['id']: self.controller.edit_task_description(tid),
            cursor='hand2'
        )
        desc_btn.pack(side=tk.RIGHT, padx=(5, 0), pady=8)
        
        # Botão remover
        remove_btn = ctk.CTkButton(
            task_frame,
            text="✕",
            font=ctk.CTkFont(size=14, weight="normal"),
            width=24,
            height=24,
            corner_radius=4,
            fg_color="transparent",
            hover_color=(COLORS['danger'], COLORS['danger']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            border_width=0,
            command=lambda tid=task['id']: self.controller.remove_task(tid),
            cursor='hand2'
        )
        remove_btn.pack(side=tk.RIGHT, padx=(0, 0), pady=8)
        
        self.task_widgets[task['id']] = task_frame
