"""Modal para exibir descrição da tarefa"""
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
import tkinter as tk
from utils.config import COLORS, WINDOW_CONFIG


class DescriptionModal:
    """Modal para exibir descrição formatada"""
    
    def __init__(self, parent, task, on_close, format_func, task_position=None):
        self.parent = parent
        self.task = task
        self.on_close = on_close
        self.format_func = format_func
        self.task_position = task_position
        
        self.modal = ctk.CTkToplevel(parent)
        self.modal.overrideredirect(True)
        self.modal.configure(fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']))
        self.modal.attributes('-topmost', True)
        self.modal.transient(parent)
        self.modal.lift()
        self.modal.focus_force()
        
        self._create_widgets()
        self._position_modal()
        self._setup_events()
        # Criar seta após tudo estar posicionado
        self.modal.after(100, self._create_arrow_line)
    
    def _create_widgets(self):
        """Cria widgets do modal"""
        # Frame container com borda lateral
        container_frame = ctk.CTkFrame(self.modal, fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']))
        container_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        
        # Borda lateral esquerda mais escura
        border_frame = ctk.CTkFrame(
            container_frame,
            width=4,
            fg_color=(COLORS['bg_main'], COLORS['bg_main']),
            corner_radius=0
        )
        border_frame.pack(side=tk.LEFT, fill=tk.Y)
        border_frame.pack_propagate(False)
        
        # Frame principal do conteúdo
        main_frame = ctk.CTkFrame(container_frame, fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']))
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Botão fechar
        close_frame = ctk.CTkFrame(main_frame, fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']))
        close_frame.pack(fill=tk.X, pady=(0, 8))
        
        close_btn = ctk.CTkButton(
            close_frame,
            text="✕",
            font=ctk.CTkFont(size=12),
            width=24,
            height=24,
            corner_radius=4,
            fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']),
            hover_color=(COLORS['bg_hover'], COLORS['bg_hover']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            command=self.on_close,
            cursor='hand2'
        )
        close_btn.pack(side=tk.RIGHT)
        
        # Textbox com descrição
        description = self.task.get('description', '').strip()
        formatted_description = self.format_func(description)
        
        self.textbox = ctk.CTkTextbox(
            main_frame,
            font=ctk.CTkFont(size=14),
            corner_radius=0,
            wrap=tk.WORD,
            border_width=0,
            fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']),
            text_color=(COLORS['text_primary'], COLORS['text_primary']),
            padx=12,
            pady=12,
            scrollbar_button_color=(COLORS['bg_hover'], COLORS['bg_hover']),
            scrollbar_button_hover_color=(COLORS['text_muted'], COLORS['text_muted'])
        )
        self.textbox.pack(fill=tk.BOTH, expand=True)
        self.textbox.insert("1.0", formatted_description)
        self.textbox.configure(state='disabled')
        
        # Customizar a barra de rolagem após criação
        self._customize_scrollbar()
    
    def _customize_scrollbar(self):
        """Customiza a aparência da barra de rolagem"""
        # Aguardar um pouco para garantir que o widget foi completamente criado
        self.modal.after(100, self._apply_scrollbar_style)
    
    def _apply_scrollbar_style(self):
        """Aplica o estilo na barra de rolagem após criação"""
        try:
            def find_and_style_scrollbar(widget, depth=0):
                """Encontra e estiliza o scrollbar recursivamente"""
                if depth > 5:  # Limitar profundidade
                    return
                
                widget_type = type(widget).__name__
                widget_str = str(widget).lower()
                
                # Verificar se é um scrollbar
                if 'scrollbar' in widget_str or widget_type == 'CTkScrollbar':
                    try:
                        # Configurar cores da barra de rolagem
                        widget.configure(
                            button_color=(COLORS['bg_hover'], COLORS['bg_hover']),
                            button_hover_color=(COLORS['text_muted'], COLORS['text_muted'])
                        )
                    except:
                        pass
                
                # Verificar filhos recursivamente
                try:
                    for child in widget.winfo_children():
                        find_and_style_scrollbar(child, depth + 1)
                except:
                    pass
            
            # Procurar scrollbar no textbox e seus filhos
            find_and_style_scrollbar(self.textbox)
        except:
            pass
    
    def _position_modal(self):
        """Posiciona o modal"""
        self.modal.update_idletasks()
        
        main_x = self.parent.winfo_x()
        main_y = self.parent.winfo_y()
        main_width = self.parent.winfo_width()
        main_height = self.parent.winfo_height()
        
        screen_width = self.modal.winfo_screenwidth()
        screen_height = self.modal.winfo_screenheight()
        margin = 10
        
        # Calcular tamanho
        min_width = WINDOW_CONFIG['min_width']
        max_width = WINDOW_CONFIG['max_width']
        min_height = WINDOW_CONFIG['min_height']
        max_height = WINDOW_CONFIG['max_height']
        
        description = self.task.get('description', '')
        lines = description.count('\n') + 1
        total_chars = len(description)
        chars_per_line = 50
        estimated_lines = max(lines, (total_chars // chars_per_line) + 1)
        estimated_height = min(max(estimated_lines * 28 + 80, min_height), max_height)
        
        longest_line = max(len(line) for line in description.split('\n')) if description else 0
        estimated_width = min(max(longest_line * 8 + 60, min_width), max_width)
        
        modal_width = estimated_width
        modal_height = estimated_height
        
        # Posicionar à esquerda do sistema principal
        margin_between = 20  # Espaço entre o sistema e o modal
        x = main_x - modal_width - margin_between
        
        # Se não couber à esquerda, posicionar à direita
        if x < margin:
            x = main_x + main_width + margin_between
        
        # Alinhar verticalmente com a task se a posição foi fornecida
        if self.task_position:
            task_y = self.task_position[1]
            # Centralizar o modal verticalmente com a task
            y = task_y - (modal_height // 2)
        else:
            # Centralizar sobre janela principal, mas um pouco mais para baixo
            y = main_y + (main_height // 2) - (modal_height // 2) + 55
        
        # Garantir que não saia da tela
        if x + modal_width > screen_width - margin:
            x = screen_width - modal_width - margin
        if x < margin:
            x = margin
        if y + modal_height > screen_height - margin:
            y = screen_height - modal_height - margin
        if y < margin:
            y = margin
        
        self.modal.geometry(f"{modal_width}x{modal_height}+{x}+{y}")
        self.modal_x = x
        self.modal_y = y
        self.modal_width = modal_width
        self.modal_height = modal_height
    
    def _create_arrow_line(self):
        """Cria uma linha com seta conectando a task ao modal"""
        if not self.task_position:
            return
        
        try:
            self._draw_arrow()
        except Exception as e:
            import traceback
            print(f"Erro ao criar seta: {e}")
            print(traceback.format_exc())
    
    def _draw_arrow(self):
        """Desenha a seta após o modal ser posicionado"""
        try:
            # Calcular pontos da linha
            task_x, task_y = self.task_position
            modal_center_x = self.modal_x + self.modal_width
            modal_center_y = self.modal_y + (self.modal_height // 2)
            
            # Obter dimensões da tela
            screen_width = self.parent.winfo_screenwidth()
            screen_height = self.parent.winfo_screenheight()
            
            # Criar janela overlay que cobre toda a tela
            self.arrow_window = tk.Toplevel(self.parent)
            self.arrow_window.overrideredirect(True)
            self.arrow_window.attributes('-topmost', True)  # Ficar acima de outras janelas
            self.arrow_window.geometry(f"{screen_width}x{screen_height}+0+0")
            
            # Canvas para desenhar a linha
            self.arrow_canvas = tk.Canvas(
                self.arrow_window,
                width=screen_width,
                height=screen_height,
                bg='white',  # Branco para transparência
                highlightthickness=0
            )
            self.arrow_canvas.pack(fill=tk.BOTH, expand=True)
            
            # Desenhar linha diretamente nas coordenadas da tela
            line_color = '#4b3ec7'  # Amarelo dourado
            line_width = 5  # Mais espessa para ser visível
            
            # Linha horizontal da task até próximo do modal
            mid_x = (task_x + modal_center_x) // 2
            self.arrow_canvas.create_line(
                task_x, task_y,
                mid_x, task_y,
                fill=line_color,
                width=line_width,
                capstyle=tk.ROUND
            )
            
            # Linha vertical
            self.arrow_canvas.create_line(
                mid_x, task_y,
                mid_x, modal_center_y,
                fill=line_color,
                width=line_width,
                capstyle=tk.ROUND
            )
            
            # Linha horizontal até o modal
            self.arrow_canvas.create_line(
                mid_x, modal_center_y,
                modal_center_x, modal_center_y,
                fill=line_color,
                width=line_width,
                capstyle=tk.ROUND
            )
            
            # Desenhar seta no final
            arrow_size = 10
            self.arrow_canvas.create_polygon(
                modal_center_x, modal_center_y,
                modal_center_x - arrow_size, modal_center_y - arrow_size // 2,
                modal_center_x - arrow_size, modal_center_y + arrow_size // 2,
                fill=line_color,
                outline=line_color
            )
            
            # Tentar tornar o fundo transparente
            try:
                self.arrow_window.attributes('-transparentcolor', 'white')
            except:
                try:
                    # Fallback: usar alpha muito baixo
                    self.arrow_window.attributes('-alpha', 0.01)
                except:
                    pass
            
            # Forçar atualização
            self.arrow_window.update_idletasks()
            self.arrow_window.update()
            self.arrow_canvas.update_idletasks()
            self.arrow_canvas.update()
            
            # Garantir ordem: modal acima da linha, linha acima de outras janelas
            # A linha já tem -topmost=True, então fica acima de outras aplicações
            # Agora precisamos garantir que o modal fique acima da linha
            self.modal.attributes('-topmost', True)
            self.modal.lift()
            
            # Usar after para garantir ordem correta após tudo ser renderizado
            def adjust_z_order():
                # Manter linha acima de outras janelas, mas atrás do modal
                self.arrow_window.attributes('-topmost', True)
                self.arrow_window.lift()
                # Modal deve ficar acima
                self.modal.attributes('-topmost', True)
                self.modal.lift()
            
            self.modal.after(50, adjust_z_order)
            
            # Debug
            print(f"Arrow window criada: {self.arrow_window.winfo_exists()}")
            print(f"Window geometry: {self.arrow_window.geometry()}")
            print(f"Task: ({task_x}, {task_y}), Modal: ({modal_center_x}, {modal_center_y})")
            
        except Exception as e:
            # Se falhar, continuar sem a linha
            import traceback
            print(f"Erro ao desenhar seta: {e}")
            print(traceback.format_exc())
            if hasattr(self, 'arrow_window'):
                try:
                    self.arrow_window.destroy()
                except:
                    pass
    
    def _setup_events(self):
        """Configura eventos do modal"""
        self.modal.bind('<Escape>', lambda e: self.on_close())
        self.modal.bind('<KeyPress-Escape>', lambda e: self.on_close())
    
    def winfo_exists(self):
        """Verifica se o modal ainda existe"""
        try:
            return self.modal.winfo_exists()
        except:
            return False
    
    def winfo_x(self):
        """Retorna posição X"""
        return self.modal.winfo_x()
    
    def winfo_y(self):
        """Retorna posição Y"""
        return self.modal.winfo_y()
    
    def winfo_width(self):
        """Retorna largura"""
        return self.modal.winfo_width()
    
    def winfo_height(self):
        """Retorna altura"""
        return self.modal.winfo_height()
    
    def destroy(self):
        """Destrói o modal"""
        try:
            # Destruir janela da seta se existir
            if hasattr(self, 'arrow_window'):
                try:
                    self.arrow_window.destroy()
                except:
                    pass
            self.modal.destroy()
        except:
            pass
