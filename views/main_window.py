"""View principal da aplicação"""
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
import tkinter as tk
from utils.config import COLORS, WINDOW_CONFIG


class MainWindow:
    """Janela principal da aplicação"""
    
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.is_expanded = False
        
        # Configurar janela
        self.root.title("bite")
        self.root.attributes('-topmost', True)
        self.root.overrideredirect(True)
        
        # Criar widgets
        self._create_widgets()
    
    def _create_widgets(self):
        """Cria os widgets da interface"""
        # Frame principal
        self.main_frame = ctk.CTkFrame(
            self.root, 
            fg_color=(COLORS['bg_main'], COLORS['bg_main'])
        )
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Modo ícone (compacto)
        self.icon_frame = ctk.CTkFrame(
            self.main_frame,
            width=60,
            height=60,
            corner_radius=16,
            fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated']),
            border_width=1,
            border_color=(COLORS['border'], COLORS['border'])
        )
        
        # Tentar carregar logo.png como ícone
        # Procurar logo no diretório correto (desenvolvimento ou executável)
        if getattr(sys, 'frozen', False):
            # Executável congelado
            base_dir = os.path.dirname(sys.executable)
        else:
            # Executando como script Python
            base_dir = os.path.dirname(os.path.dirname(__file__))
        
        logo_path = os.path.join(base_dir, "logo.png")
        
        # Se não encontrar, tentar no diretório do executável (build)
        if not os.path.exists(logo_path) and getattr(sys, 'frozen', False):
            exe_dir = os.path.dirname(sys.executable)
            logo_path = os.path.join(exe_dir, "logo.png")
        
        icon_image = None
        
        if os.path.exists(logo_path):
            try:
                from PIL import Image as PILImage
                # Carregar e redimensionar o logo
                pil_image = PILImage.open(logo_path)
                # Converter para RGBA se necessário
                if pil_image.mode != 'RGBA':
                    pil_image = pil_image.convert('RGBA')
                # Redimensionar para 50x50 (um pouco menor que o frame de 60x60)
                pil_image = pil_image.resize((50, 50), PILImage.Resampling.LANCZOS)
                icon_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(50, 50))
            except Exception as e:
                print(f"Erro ao carregar logo para ícone: {e}")
        
        self.icon_label = ctk.CTkLabel(
            self.icon_frame,
            text="" if icon_image else "◉",  # Usar texto apenas se não houver imagem
            image=icon_image,
            font=ctk.CTkFont(size=24, weight="normal") if not icon_image else None,
            fg_color="transparent",
            text_color=(COLORS['text_primary'], COLORS['text_primary']) if not icon_image else None,
            cursor="hand2"
        )
        self.icon_label.pack(expand=True)
        
        # Modo expandido
        self.expanded_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=(COLORS['bg_main'], COLORS['bg_main'])
        )
        
        # Barra de título
        self.title_bar = ctk.CTkFrame(
            self.expanded_frame,
            height=50,
            corner_radius=0,
            fg_color=(COLORS['bg_main'], COLORS['bg_main'])
        )
        self.title_bar.pack(fill=tk.X, padx=0, pady=0)
        self.title_bar.pack_propagate(False)
        
        self.title_label = ctk.CTkLabel(
            self.title_bar,
            text="Things to do",
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color="transparent",
            text_color=(COLORS['text_primary'], COLORS['text_primary']),
            anchor='w'
        )
        self.title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        # Função para minimizar - usar método do controller diretamente
        # Flag para prevenir chamadas duplicadas
        self._minimizing = False
        
        def minimize_action(event=None):
            """Ação de minimizar"""
            # Prevenir chamadas duplicadas
            if self._minimizing:
                return "break"
            
            self._minimizing = True
            
            # Cancelar qualquer arrasto
            if hasattr(self.controller, 'is_dragging'):
                self.controller.is_dragging = False
            
            # Cancelar qualquer verificação pendente de clique no ícone
            if hasattr(self.controller, 'icon_click_pending') and self.controller.icon_click_pending:
                try:
                    self.root.after_cancel(self.controller.icon_click_pending)
                except:
                    pass
                self.controller.icon_click_pending = None
            
            # Chamar toggle diretamente
            self.controller.toggle_expand()
            
            # Resetar flag após pequeno delay
            self.root.after(200, lambda: setattr(self, '_minimizing', False))
            
            # Retornar break para parar propagação
            return "break"
        
        self.minimize_btn = ctk.CTkButton(
            self.title_bar,
            text="−",
            font=ctk.CTkFont(size=16, weight="normal"),
            width=28,
            height=28,
            corner_radius=6,
            command=lambda: minimize_action(None),
            fg_color="transparent",
            hover_color=(COLORS['bg_hover'], COLORS['bg_hover']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            cursor='hand2'
        )
        self.minimize_btn.pack(side=tk.RIGHT, padx=8, pady=11)
        
        # Bind no Button-1 para parar propagação e chamar minimize_action
        def on_minimize_click(event):
            minimize_action(event)
            return "break"
        
        # Prevenir propagação de eventos
        def prevent_all_events(event):
            return "break"
        
        self.minimize_btn.bind('<Button-1>', on_minimize_click)
        self.minimize_btn.bind('<B1-Motion>', prevent_all_events)
        self.minimize_btn.bind('<ButtonRelease-1>', prevent_all_events)
        
        self.close_btn = ctk.CTkButton(
            self.title_bar,
            text="✕",
            font=ctk.CTkFont(size=14, weight="normal"),
            width=28,
            height=28,
            corner_radius=6,
            command=self.controller.on_closing,
            fg_color="transparent",
            hover_color=(COLORS['danger'], COLORS['danger']),
            text_color=(COLORS['text_muted'], COLORS['text_muted']),
            cursor='hand2'
        )
        self.close_btn.pack(side=tk.RIGHT, padx=(0, 8), pady=11)
        
        # Frame de entrada
        self.input_frame = ctk.CTkFrame(
            self.expanded_frame,
            fg_color="transparent"
        )
        self.input_frame.pack(fill=tk.X, padx=20, pady=(10, 20))
        
        self.task_entry = ctk.CTkEntry(
            self.input_frame,
            font=ctk.CTkFont(size=15),
            placeholder_text="Add a new task...",
            height=40,
            corner_radius=6,
            border_width=1,
            border_color=(COLORS['border'], COLORS['border']),
            fg_color=(COLORS['bg_elevated'], COLORS['bg_elevated'])
        )
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.task_entry.bind('<Return>', lambda e: self.controller.add_task())
        
        self.add_btn = ctk.CTkButton(
            self.input_frame,
            text="+",
            font=ctk.CTkFont(size=20, weight="normal"),
            width=40,
            height=40,
            corner_radius=6,
            command=self.controller.add_task,
            fg_color=(COLORS['primary'], COLORS['primary']),
            hover_color=("#4F46E5", "#4F46E5"),
            text_color="white",
            cursor='hand2'
        )
        self.add_btn.pack(side=tk.RIGHT)
        
        # Frame de lista sem scrollbar
        self.list_frame = ctk.CTkFrame(
            self.expanded_frame,
            fg_color="transparent",
            corner_radius=0,
            height=200  # Altura mínima para garantir espaço para mensagem vazia
        )
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(5, 20))
        self.scrollable_frame = self.list_frame
        
        # Mostrar modo ícone inicialmente
        self.show_icon_mode()
    
    def show_icon_mode(self):
        """Mostra o modo ícone compacto"""
        # Atualizar estado primeiro
        self.is_expanded = False
        
        # Esconder frame expandido
        try:
            self.expanded_frame.pack_forget()
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        # Atualizar interface para processar pack_forget
        self.root.update_idletasks()
        
        # Mostrar frame do ícone
        # Primeiro remover se já estiver empacotado
        try:
            self.icon_frame.pack_forget()
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        # Empacotar o frame do ícone
        try:
            self.icon_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        # Atualizar interface para processar pack
        self.root.update_idletasks()
        
        # Atualizar posição e geometria
        self.controller.update_icon_position()
        
        # Forçar atualização visual completa
        self.root.update_idletasks()
        self.root.update()
    
    def show_expanded_mode(self):
        """Mostra o modo expandido"""
        # Atualizar estado primeiro
        self.is_expanded = True
        
        # Esconder frame do ícone (sempre tentar, mesmo se já estiver escondido)
        try:
            self.icon_frame.pack_forget()
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        # Atualizar interface
        self.root.update_idletasks()
        
        # Mostrar frame expandido (sempre tentar, mesmo se já estiver visível)
        try:
            self.expanded_frame.pack_forget()  # Remover primeiro se já estiver empacotado
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        try:
            self.expanded_frame.pack(fill=tk.BOTH, expand=True)
        except (tk.TclError, AttributeError, RuntimeError):
            pass
        
        # Atualizar posição
        self.root.update_idletasks()
        self.controller.update_expanded_position()
        
        # Atualizar lista de tarefas após o frame estar visível
        # Usar múltiplos delays para garantir renderização
        self.root.after(50, lambda: self.controller.update_task_list())
        self.root.after(150, lambda: self.controller.update_task_list())
        
        # Forçar atualização visual
        self.root.update()
        
        # Focar no campo de entrada
        self.root.after(200, lambda: self.task_entry.focus())
    
    def get_task_entry_text(self):
        """Obtém o texto do campo de entrada"""
        return self.task_entry.get().strip()
    
    def clear_task_entry(self):
        """Limpa o campo de entrada"""
        self.task_entry.delete(0, tk.END)
        self.root.after(100, lambda: self.task_entry.focus())
    
    def setup_drag_bindings(self, start_drag, on_drag, stop_drag):
        """Configura os eventos de arrasto"""
        # Função wrapper para start_drag que verifica se é o botão de minimizar
        def safe_start_drag(event):
            # Verificar se o clique foi no botão de minimizar
            widget = event.widget
            try:
                # Se for o botão de minimizar, não iniciar arrasto
                if widget == self.minimize_btn or str(widget) == str(self.minimize_btn):
                    return "break"
                # Se for qualquer filho do botão, não iniciar arrasto
                widget_str = str(widget)
                minimize_str = str(self.minimize_btn)
                if minimize_str in widget_str:
                    return "break"
                # Verificar se está minimizando
                if hasattr(self, '_minimizing') and self._minimizing:
                    return "break"
            except:
                pass
            # Chamar start_drag normalmente
            start_drag(event)
        
        # Bind no ícone - clique simples também expande
        self.icon_label.bind('<Button-1>', start_drag)
        self.icon_label.bind('<B1-Motion>', on_drag)
        self.icon_label.bind('<ButtonRelease-1>', stop_drag)
        self.icon_frame.bind('<Button-1>', start_drag)
        self.icon_frame.bind('<B1-Motion>', on_drag)
        self.icon_frame.bind('<ButtonRelease-1>', stop_drag)
        # Manter duplo clique também funciona
        self.icon_label.bind('<Double-Button-1>', lambda e: self.controller.toggle_expand())
        self.icon_frame.bind('<Double-Button-1>', lambda e: self.controller.toggle_expand())
        
        # Bind na janela principal - usar wrapper para proteger botão de minimizar
        self.root.bind('<Button-1>', safe_start_drag)
        self.root.bind('<B1-Motion>', on_drag)
        self.root.bind('<ButtonRelease-1>', stop_drag)
        self.main_frame.bind('<Button-1>', safe_start_drag)
        self.main_frame.bind('<B1-Motion>', on_drag)
        # Não fazer bind no title_bar para evitar interferir com botões
        # Apenas no title_label (texto)
        self.title_label.bind('<Button-1>', start_drag)
        self.title_label.bind('<B1-Motion>', on_drag)