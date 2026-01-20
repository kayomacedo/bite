"""
Script de build para criar executável com cx_Freeze
"""
import sys
import os
from cx_Freeze import setup, Executable

# Diretório base
base_dir = os.path.dirname(os.path.abspath(__file__))

# Encontrar assets do customtkinter
customtkinter_path = None
try:
    import customtkinter
    customtkinter_path = os.path.dirname(customtkinter.__file__)
except ImportError:
    pass

# Arquivos adicionais para incluir
include_files = []

# Adicionar logo.png se existir (para system tray e ícone compacto)
logo_png_path = os.path.join(base_dir, "logo.png")
if os.path.exists(logo_png_path):
    include_files.append((logo_png_path, "logo.png"))

# Adicionar logo.ico se existir (para ícone da janela)
logo_ico_path = os.path.join(base_dir, "logo.ico")
if os.path.exists(logo_ico_path):
    include_files.append((logo_ico_path, "logo.ico"))

# Adicionar assets do customtkinter se encontrados
if customtkinter_path:
    assets_path = os.path.join(customtkinter_path, "assets")
    if os.path.exists(assets_path):
        include_files.append((assets_path, "lib/customtkinter/assets"))

# Pacotes obrigatórios
packages_list = [
    "customtkinter",
    "tkinter",
    "sqlite3",
    "threading",
    "json",
    "datetime",
    "time",
]

# Adicionar pacotes opcionais se disponíveis
try:
    import PIL
    packages_list.extend(["PIL", "PIL.Image", "PIL.ImageDraw"])
except ImportError:
    pass

try:
    import pystray
    packages_list.append("pystray")
except ImportError:
    pass

# Opções de build
build_exe_options = {
    "packages": packages_list,
    "includes": [
        "controllers",
        "models",
        "views",
        "utils",
        "controllers.todo_controller",
        "models.task_model",
        "views.main_window",
        "views.task_list_view",
        "views.description_modal",
        "views.edit_description_modal",
        "utils.config",
        "utils.system_tray",
    ],
    "include_files": include_files,
    "excludes": [
        "matplotlib",
        "numpy",
        "pandas",
        "scipy",
        "pytest",
        "unittest",
        "test",
        "tests",
        "email",
        "http",
        "urllib",
        "xml",
        "xmlrpc",
    ],
    "optimize": 2,
    "zip_include_packages": ["encodings", "importlib"],
}

# Adicionar módulos do Windows se disponíveis
if sys.platform == "win32":
    try:
        import win32gui
        import win32api
        import win32con
        build_exe_options["packages"].extend([
            "win32gui",
            "win32api",
            "win32con",
        ])
    except ImportError:
        pass

# Configuração do executável
icon_path = os.path.join(base_dir, "logo.ico")
if not os.path.exists(icon_path):
    icon_path = None

# Determinar a base correta para o executável
# Versões mais recentes do cx_Freeze usam "gui" ao invés de "Win32GUI"
if sys.platform == "win32":
    base_name = "gui"  # Sem console no Windows
else:
    base_name = None

executables = [
    Executable(
        script="main.py",
        base=base_name,
        target_name="bite.exe",
        icon=icon_path,  # Usar logo.ico se existir
    )
]

# Configuração do setup
setup(
    name="bite",
    version="1.0.0",
    description="Aplicativo de lista de tarefas desktop flutuante",
    author="Seu Nome",
    options={"build_exe": build_exe_options},
    executables=executables
)
