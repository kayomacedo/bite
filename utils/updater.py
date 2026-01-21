"""Sistema de atualização automática do bite"""
import sys
import os
import json
import threading
import urllib.request
import urllib.error
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from packaging import version
from utils.config import APP_VERSION, GITHUB_API_URL, GITHUB_REPO


class Updater:
    """Gerenciador de atualizações"""
    
    def __init__(self, controller=None):
        self.controller = controller
        self.latest_version = None
        self.latest_release_url = None
        self.download_url = None
        self.release_notes = ""
        self.update_available = False
    
    def check_for_updates(self, callback=None):
        """
        Verifica se há atualizações disponíveis
        callback: função que será chamada com (update_available, latest_version, release_notes)
        """
        def check():
            try:
                # Fazer requisição à API do GitHub
                req = urllib.request.Request(
                    GITHUB_API_URL,
                    headers={'User-Agent': 'bite-updater/1.0'}
                )
                
                with urllib.request.urlopen(req, timeout=10) as response:
                    data = json.loads(response.read().decode())
                    
                    # Extrair informações do release
                    latest_version = data.get('tag_name', '').lstrip('v')
                    self.latest_version = latest_version
                    self.release_notes = data.get('body', 'Sem descrição disponível.')
                    self.latest_release_url = data.get('html_url', '')
                    
                    # Encontrar URL de download (assumindo que é um .exe no Windows ou arquivo compactado)
                    assets = data.get('assets', [])
                    for asset in assets:
                        asset_name = asset.get('name', '')
                        if sys.platform == "win32" and asset_name.endswith('.exe'):
                            self.download_url = asset.get('browser_download_url', '')
                            break
                        elif asset_name.endswith('.zip') or asset_name.endswith('.tar.gz'):
                            self.download_url = asset.get('browser_download_url', '')
                    
                    # Comparar versões
                    current_v = version.parse(APP_VERSION)
                    latest_v = version.parse(latest_version) if latest_version else None
                    
                    if latest_v and latest_v > current_v:
                        self.update_available = True
                        if callback:
                            self.controller.root.after(0, lambda: callback(
                                True, latest_version, self.release_notes, self.latest_release_url
                            ))
                    else:
                        self.update_available = False
                        if callback:
                            self.controller.root.after(0, lambda: callback(
                                False, APP_VERSION, None, None
                            ))
                        
            except urllib.error.URLError as e:
                print(f"Erro ao verificar atualizações: {e}")
                if callback:
                    self.controller.root.after(0, lambda: callback(
                        None, None, f"Erro ao conectar: {str(e)}", None
                    ))
            except Exception as e:
                print(f"Erro ao verificar atualizações: {e}")
                import traceback
                traceback.print_exc()
                if callback:
                    self.controller.root.after(0, lambda: callback(
                        None, None, f"Erro: {str(e)}", None
                    ))
        
        # Executar em thread separada para não bloquear a UI
        thread = threading.Thread(target=check, daemon=True)
        thread.start()
    
    def download_update(self, progress_callback=None, completion_callback=None):
        """
        Baixa a atualização disponível
        progress_callback: função(percent) chamada durante o download
        completion_callback: função(success, filepath) chamada ao terminar
        """
        if not self.download_url:
            if completion_callback:
                completion_callback(False, None)
            return
        
        def download():
            try:
                # Criar pasta temporária para downloads
                temp_dir = os.path.join(os.path.expanduser("~"), ".bite_updates")
                os.makedirs(temp_dir, exist_ok=True)
                
                # Nome do arquivo de destino
                filename = os.path.basename(self.download_url) or f"bite-{self.latest_version}.exe"
                filepath = os.path.join(temp_dir, filename)
                
                # Baixar arquivo
                req = urllib.request.Request(
                    self.download_url,
                    headers={'User-Agent': 'bite-updater/1.0'}
                )
                
                with urllib.request.urlopen(req, timeout=30) as response:
                    total_size = int(response.headers.get('Content-Length', 0))
                    downloaded = 0
                    
                    with open(filepath, 'wb') as f:
                        while True:
                            chunk = response.read(8192)
                            if not chunk:
                                break
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            if progress_callback and total_size > 0:
                                percent = (downloaded / total_size) * 100
                                self.controller.root.after(0, lambda p=percent: progress_callback(p))
                
                if completion_callback:
                    self.controller.root.after(0, lambda: completion_callback(True, filepath))
                    
            except Exception as e:
                print(f"Erro ao baixar atualização: {e}")
                import traceback
                traceback.print_exc()
                if completion_callback:
                    self.controller.root.after(0, lambda: completion_callback(False, None))
        
        # Executar em thread separada
        thread = threading.Thread(target=download, daemon=True)
        thread.start()
    
    def get_release_url(self):
        """Retorna a URL do release no GitHub"""
        if self.latest_release_url:
            return self.latest_release_url
        return f"https://github.com/{GITHUB_REPO}/releases/latest"
    
    def get_current_version(self):
        """Retorna a versão atual"""
        return APP_VERSION
