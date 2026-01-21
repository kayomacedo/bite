"""Módulo para gerenciar o system tray"""
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import threading
from utils.config import HAS_PYSTRAY, COLORS

if HAS_PYSTRAY:
    import pystray
    from PIL import Image, ImageDraw


class SystemTray:
    """Gerenciador do system tray"""
    
    def __init__(self, controller):
        self.controller = controller
        self.tray_icon = None
        self.tray_thread = None
        
        if HAS_PYSTRAY:
            self._setup_tray()
        else:
            print("AVISO: pystray não está instalado. O ícone da bandeja não aparecerá.")
            print("Instale com: pip install pystray Pillow")
    
    def _create_tray_icon(self):
        """Cria o ícone para a bandeja do sistema"""
        if not HAS_PYSTRAY:
            return None
        
        # Tentar carregar logo.png se existir
        # Procurar no diretório do executável primeiro (quando buildado)
        if getattr(sys, 'frozen', False):
            # Executável congelado
            base_dir = os.path.dirname(sys.executable)
        else:
            # Executando como script Python
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Tentar logo.png no diretório base
        logo_path = os.path.join(base_dir, "logo.png")
        
        # Se não encontrar, tentar no diretório do executável (build)
        if not os.path.exists(logo_path) and getattr(sys, 'frozen', False):
            exe_dir = os.path.dirname(sys.executable)
            logo_path = os.path.join(exe_dir, "logo.png")
        
        if os.path.exists(logo_path):
            try:
                # Carregar e redimensionar o logo
                image = Image.open(logo_path)
                # Converter para RGBA se necessário
                if image.mode != 'RGBA':
                    image = image.convert('RGBA')
                # Redimensionar para 64x64
                image = image.resize((64, 64), Image.Resampling.LANCZOS)
                return image
            except Exception as e:
                print(f"Erro ao carregar logo.png: {e}")
                # Continuar com criação padrão
        
        # Criar ícone padrão se logo não estiver disponível
        size = 64
        # Usar cor de fundo principal
        bg_color = tuple(int(COLORS['bg_main'][i:i+2], 16) for i in (1, 3, 5)) + (255,)
        image = Image.new('RGBA', (size, size), color=bg_color)
        draw = ImageDraw.Draw(image)
        
        # Desenhar círculo minimalista
        margin = size // 3
        primary_color = tuple(int(COLORS['primary'][i:i+2], 16) for i in (1, 3, 5)) + (255,)
        draw.ellipse([margin, margin, size - margin, size - margin], 
                    fill=primary_color, outline=primary_color)
        
        inner_margin = margin + size // 8
        elevated_color = tuple(int(COLORS['bg_elevated'][i:i+2], 16) for i in (1, 3, 5)) + (255,)
        draw.ellipse([inner_margin, inner_margin, size - inner_margin, size - inner_margin], 
                    fill=elevated_color, outline=elevated_color)
        
        return image
    
    def _setup_tray(self):
        """Configura o ícone na bandeja do sistema"""
        if not HAS_PYSTRAY or self.tray_icon is not None:
            return
        
        try:
            # Criar menu
            menu = pystray.Menu(
                pystray.MenuItem("Mostrar", self._show_window, default=True),
                pystray.MenuItem("Verificar atualizações", self._check_updates),
                pystray.MenuItem("Fechar", self._quit_app)
            )
            
            # Criar ícone
            icon_image = self._create_tray_icon()
            self.tray_icon = pystray.Icon(
                "bite",
                icon_image,
                "bite - Clique para mostrar",
                menu
            )
            
            # Handler para clique
            self.tray_icon.on_click = self._on_tray_click
            
            # Iniciar em thread separada
            self.tray_thread = threading.Thread(target=self._run_tray_icon, daemon=True)
            self.tray_thread.start()
            
            print("Ícone da bandeja criado com sucesso!")
        except Exception as e:
            print(f"Erro ao configurar system tray: {e}")
            import traceback
            traceback.print_exc()
    
    def _run_tray_icon(self):
        """Executa o ícone da bandeja em thread separada"""
        try:
            if self.tray_icon:
                self.tray_icon.run()
        except Exception as e:
            print(f"Erro ao executar tray icon: {e}")
    
    def _on_tray_click(self, icon, item):
        """Trata clique no ícone da bandeja"""
        self._show_window()
    
    def _show_window(self, icon=None, item=None):
        """Mostra a janela quando clicar no ícone"""
        if self.controller:
            self.controller.root.after(0, self.controller._show_window_impl)
    
    def _check_updates(self, icon=None, item=None):
        """Verifica atualizações disponíveis"""
        if self.controller and hasattr(self.controller, 'check_updates'):
            self.controller.check_updates()
    
    def _quit_app(self, icon=None, item=None):
        """Fecha completamente o aplicativo"""
        if self.controller:
            self.controller.quit_app()
    
    def stop(self):
        """Para o ícone da bandeja"""
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except:
                pass
