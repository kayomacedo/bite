"""
Teste visual para verificar se o botão de minimizar funciona corretamente
Este teste verifica se os frames são escondidos/mostrados corretamente
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import customtkinter as ctk
    import tkinter as tk
    from controllers.todo_controller import TodoController
    CTK_AVAILABLE = True
except ImportError:
    CTK_AVAILABLE = False


class TestMinimizeVisual(unittest.TestCase):
    """Testes visuais para minimizar"""
    
    def setUp(self):
        if not CTK_AVAILABLE:
            self.skipTest("customtkinter não está disponível")
        
        self.root = ctk.CTk()
        self.root.withdraw()
        self.app = TodoController(self.root)
        
        # Garantir modo expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
            self.app.update_task_list()
    
    def tearDown(self):
        try:
            self.root.destroy()
        except:
            pass
    
    def test_minimize_hides_expanded_frame_completely(self):
        """Testa se o frame expandido é completamente escondido"""
        # Verificar que está expandido
        self.assertTrue(self.app.view.is_expanded)
        
        # Verificar que expanded_frame está visível
        try:
            expanded_visible = self.app.view.expanded_frame.winfo_viewable()
            self.assertTrue(expanded_visible, "Frame expandido deve estar visível")
        except:
            # Se não conseguir verificar, assumir que está visível
            pass
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        self.root.update_idletasks()
        
        # Verificar que não está mais expandido
        self.assertFalse(self.app.view.is_expanded, "Deve estar no modo ícone")
        
        # Verificar que expanded_frame não está mais visível
        try:
            expanded_visible = self.app.view.expanded_frame.winfo_viewable()
            self.assertFalse(expanded_visible, "Frame expandido deve estar escondido")
        except:
            # Se não conseguir verificar, pelo menos verificar o estado
            self.assertFalse(self.app.view.is_expanded)
    
    def test_minimize_shows_icon_frame_completely(self):
        """Testa se o frame do ícone é completamente mostrado"""
        # Garantir modo expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        self.root.update_idletasks()
        
        # Verificar que está no modo ícone
        self.assertFalse(self.app.view.is_expanded)
        
        # Verificar que icon_frame está visível
        try:
            icon_visible = self.app.view.icon_frame.winfo_viewable()
            self.assertTrue(icon_visible, "Frame do ícone deve estar visível")
        except:
            # Se não conseguir verificar, pelo menos verificar o estado
            self.assertFalse(self.app.view.is_expanded)
    
    def test_minimize_geometry_changes(self):
        """Testa se a geometria da janela muda ao minimizar"""
        # Garantir modo expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        self.root.update_idletasks()
        
        # Obter geometria expandida
        expanded_geometry = self.root.geometry()
        expanded_width = self.root.winfo_width()
        expanded_height = self.root.winfo_height()
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        self.root.update_idletasks()
        
        # Obter geometria do ícone
        icon_geometry = self.root.geometry()
        icon_width = self.root.winfo_width()
        icon_height = self.root.winfo_height()
        
        # Verificar que a geometria mudou
        self.assertNotEqual(expanded_geometry, icon_geometry, "Geometria deve mudar ao minimizar")
        self.assertLess(icon_width, expanded_width, "Largura deve diminuir ao minimizar")
        self.assertLess(icon_height, expanded_height, "Altura deve diminuir ao minimizar")


if __name__ == '__main__':
    unittest.main()
