"""Configurações e constantes da aplicação"""
import customtkinter as ctk

# Configurar CustomTkinter
ctk.set_appearance_mode("dark")  # Modo escuro
ctk.set_default_color_theme("blue")  # Tema azul

# Paleta de cores minimalista com tons escuros uniformes
COLORS = {
    'primary': '#6366F1',      # Índigo suave
    'success': '#10B981',      # Verde suave
    'danger': '#EF4444',       # Vermelho suave
    'text_primary': '#F9FAFB', # Texto principal (quase branco)
    'text_secondary': '#9CA3AF', # Texto secundário (cinza)
    'text_muted': '#6B7280',   # Texto desabilitado
    'bg_main': '#111827',      # Fundo principal (cinza muito escuro uniforme)
    'bg_elevated': '#1F2937',  # Fundo elevado (cinza escuro uniforme)
    'bg_hover': '#374151',     # Fundo hover (cinza médio-escuro uniforme)
    'border': '#374151',       # Borda sutil (mesmo tom para uniformidade)
}

# Verificar dependências opcionais
try:
    import win32gui
    import win32api
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

try:
    import pystray
    from PIL import Image, ImageDraw
    HAS_PYSTRAY = True
except ImportError:
    HAS_PYSTRAY = False

# Configurações da janela
WINDOW_CONFIG = {
    'icon_size': 70,
    'expanded_width': 420,
    'expanded_height': 600,
    'min_width': 300,
    'max_width': 600,
    'min_height': 120,
    'max_height': 500,
}

# Configurações de arquivo
DATA_FILE = 'tasks.db'  # SQLite database

# Informações da aplicação
APP_VERSION = "1.0.0"
GITHUB_REPO = "kayomacedo/bite"  # Repositório no GitHub (user/repo)
GITHUB_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
