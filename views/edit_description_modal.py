"""Modal para editar descrição da tarefa"""
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
import tkinter as tk
from utils.config import COLORS


class EditDescriptionModal:
    """Modal para editar/adicionar descrição"""
    
    def __init__(self, parent, task, on_save):
        self.parent = parent
        self.task = task
        self.on_save = on_save
        
        self.modal = ctk.CTkToplevel(parent)
        self.modal.overrideredirect(True)
        self.modal.geometry("550x450")
        self.modal.configure(fg_color=(COLORS['bg_main'], COLORS['bg_main']))
        self.modal.attributes('-topmost', True)
        self.modal.transient(parent)
        self.modal.lift()
        self.modal.focus_force()
        
        self._position_modal()
        self._create_widgets()
    
    def _position_modal(self):
        """Posiciona o modal"""
        self.modal.update_idletasks()
        main_x = self.parent.winfo_x()
        main_y = self.parent.winfo_y()
        main_width = self.parent.winfo_width()
        main_height = self.parent.winfo_height()
        modal_width = 550
        modal_height = 450
        screen_width = self.modal.winfo_screenwidth()
        screen_height = self.modal.winfo_screenheight()
        margin = 10
        
        space_right = screen_width - (main_x + main_width) - margin
        space_left = main_x - margin
        
        if space_right >= modal_width:
            x = main_x + main_width + margin
        elif space_left >= modal_width:
            x = main_x - modal_width - margin
        else:
            x = main_x + main_width + margin if space_right >= space_left else main_x - modal_width - margin
        
        y = main_y
        if y + modal_height > screen_height - margin:
            y = screen_height - modal_height - margin
        if y < margin:
            y = margin
        
        if x + modal_width > screen_width - margin:
            x = screen_width - modal_width - margin
        if x < margin:
            x = margin
        
        self.modal.geometry(f"{modal_width}x{modal_height}+{x}+{y}")
    
    def _create_widgets(self):
        """Cria widgets do modal"""
        modal_frame = ctk.CTkFrame(
            self.modal,
            corner_radius=0,
            fg_color=(COLORS['bg_main'], COLORS['bg_main'])
        )
        modal_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        
        # Título
        title_frame = ctk.CTkFrame(modal_frame, fg_color=(COLORS['bg_main'], COLORS['bg_main']))
        title_frame.pack(fill=tk.X, pady=(0, 8))
        
        title_label = ctk.CTkLabel(
            title_frame,
            text=self.task['text'],
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor='w',
            text_color=(COLORS['text_primary'], COLORS['text_primary'])
        )
        title_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=0)
        
        close_btn = ctk.CTkButton(
            title_frame,
            text="✕",
            font=ctk.CTkFont(size=14, weight="normal"),
            width=28,
            height=28,
            corner_radius=6,
            fg_color="transparent",
            hover_color=(COLORS['danger'], COLORS['danger']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            command=self.modal.destroy,
            cursor='hand2'
        )
        close_btn.pack(side=tk.RIGHT, padx=(0, 8), pady=11)
        
        # Textbox
        self.desc_textbox = ctk.CTkTextbox(
            modal_frame,
            font=ctk.CTkFont(size=14),
            corner_radius=0,
            wrap=tk.WORD,
            border_width=0,
            fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']),
            text_color=(COLORS['text_primary'], COLORS['text_primary']),
            padx=12,
            pady=12
        )
        self.desc_textbox.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        current_description = self.task.get('description', '').strip()
        placeholder_text = "Add a detailed description and instructions for this task...\n\nUse # at the start of a line to create list items:\n#First item\n#Second item"
        
        if current_description:
            self.desc_textbox.insert("1.0", current_description)
            self.desc_placeholder_active = False
        else:
            self.desc_textbox.insert("1.0", placeholder_text)
            self.desc_textbox.configure(text_color=(COLORS['text_muted'], COLORS['text_muted']))
            self.desc_placeholder_active = True
        
        def on_text_change(event=None):
            if self.desc_placeholder_active:
                self.desc_textbox.delete("1.0", tk.END)
                self.desc_textbox.configure(text_color=(COLORS['text_primary'], COLORS['text_primary']))
                self.desc_placeholder_active = False
        
        self.desc_textbox.bind('<KeyPress>', on_text_change)
        self.desc_textbox.bind('<Button-1>', on_text_change)
        
        # Botões
        buttons_frame = ctk.CTkFrame(modal_frame, fg_color="transparent")
        buttons_frame.pack(fill=tk.X, pady=(0, 0))
        
        save_btn = ctk.CTkButton(
            buttons_frame,
            text="Save",
            font=ctk.CTkFont(size=15, weight="normal"),
            height=40,
            corner_radius=6,
            fg_color=(COLORS['primary'], COLORS['primary']),
            hover_color=("#4F46E5", "#4F46E5"),
            text_color="white",
            command=self._save,
            cursor='hand2'
        )
        save_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        clear_btn = ctk.CTkButton(
            buttons_frame,
            text="Clear",
            font=ctk.CTkFont(size=15),
            height=40,
            corner_radius=6,
            fg_color="transparent",
            hover_color=(COLORS['bg_hover'], COLORS['bg_hover']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            border_width=1,
            border_color=(COLORS['border'], COLORS['border']),
            command=lambda: self.desc_textbox.delete("1.0", tk.END),
            cursor='hand2'
        )
        clear_btn.pack(side=tk.RIGHT)
        
        self.modal.after(100, lambda: self.desc_textbox.focus())
    
    def _save(self):
        """Salva a descrição"""
        if self.desc_placeholder_active:
            description = ''
        else:
            description = self.desc_textbox.get("1.0", tk.END).strip()
        
        self.on_save(description)
        self.modal.destroy()
