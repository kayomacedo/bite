"""Ponto de entrada da aplicação bite"""
import os
import customtkinter as ctk
from controllers.todo_controller import TodoController


def main():
    """Função principal"""
    root = ctk.CTk()
    
    # Configurar ícone da janela se existir
    icon_path = os.path.join(os.path.dirname(__file__), "logo.ico")
    if os.path.exists(icon_path):
        try:
            root.iconbitmap(icon_path)
        except:
            pass  # Se falhar, continua sem ícone
    
    app = TodoController(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        # Limpar ao sair
        if hasattr(app, 'model'):
            app.model.save_tasks()
        
        # Parar system tray
        if hasattr(app, 'system_tray'):
            try:
                app.system_tray.stop()
            except:
                pass


if __name__ == "__main__":
    main()
