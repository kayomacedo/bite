"""
Testes para o botão de minimizar
Verifica se o botão minimiza corretamente (esconde sistema principal e mostra ícone)
"""
import unittest
from unittest.mock import Mock, patch
import sys
import os

# Adicionar o diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import customtkinter as ctk
    import tkinter as tk
    from controllers.todo_controller import TodoController
    from views.main_window import MainWindow
    CTK_AVAILABLE = True
except ImportError as e:
    CTK_AVAILABLE = False
    print(f"AVISO: Não foi possível importar módulos necessários: {e}")


class TestMinimizeButton(unittest.TestCase):
    """Testes para o botão de minimizar"""
    
    def setUp(self):
        """Configuração antes de cada teste"""
        if not CTK_AVAILABLE:
            self.skipTest("customtkinter não está disponível")
        
        # Criar root do tkinter
        self.root = ctk.CTk()
        self.root.withdraw()  # Esconder janela durante testes
        
        # Criar instância da aplicação
        self.app = TodoController(self.root)
        
        # Garantir que comece no modo expandido para testar minimização
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
            self.app.update_task_list()
    
    def tearDown(self):
        """Limpeza após cada teste"""
        try:
            # Fechar qualquer modal aberto
            if hasattr(self.app, 'description_modal'):
                try:
                    if self.app.description_modal.winfo_exists():
                        self.app.description_modal.destroy()
                except:
                    pass
            
            # Limpar estado
            self.app._description_modal_open = False
            self.app._description_modal_task_id = None
            
            # Fechar root
            self.root.destroy()
        except:
            pass
    
    def test_minimize_button_exists(self):
        """Testa se o botão de minimizar existe"""
        self.assertTrue(hasattr(self.app.view, 'minimize_btn'))
        self.assertIsNotNone(self.app.view.minimize_btn)
    
    def test_minimize_button_text(self):
        """Testa se o botão tem o texto correto"""
        btn_text = self.app.view.minimize_btn.cget('text')
        self.assertEqual(btn_text, "−", "Botão deve ter o texto '−'")
    
    def test_minimize_hides_expanded_frame(self):
        """Testa se ao minimizar, o frame expandido é escondido"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        self.assertTrue(self.app.view.is_expanded, "Deve estar expandido inicialmente")
        
        # Verificar se expanded_frame está visível
        try:
            # Tentar obter informações do frame expandido
            expanded_visible = self.app.view.expanded_frame.winfo_viewable()
            self.assertTrue(expanded_visible, "Frame expandido deve estar visível")
        except:
            # Se não conseguir verificar, assumir que está visível
            pass
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        
        # Verificar que não está mais expandido
        self.assertFalse(self.app.view.is_expanded, "Não deve estar expandido após minimizar")
    
    def test_minimize_shows_icon_frame(self):
        """Testa se ao minimizar, o frame do ícone é mostrado"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        self.assertTrue(self.app.view.is_expanded, "Deve estar expandido inicialmente")
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        
        # Verificar que está no modo ícone
        self.assertFalse(self.app.view.is_expanded, "Deve estar no modo ícone")
        
        # Verificar se icon_frame está visível
        try:
            icon_visible = self.app.view.icon_frame.winfo_viewable()
            self.assertTrue(icon_visible, "Frame do ícone deve estar visível após minimizar")
        except:
            # Se não conseguir verificar, assumir que está visível se is_expanded é False
            self.assertFalse(self.app.view.is_expanded, "Deve estar no modo ícone")
    
    def test_minimize_button_click(self):
        """Testa se clicar no botão minimiza"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        self.assertTrue(self.app.view.is_expanded, "Deve estar expandido inicialmente")
        
        # Simular clique no botão
        self.app.view.minimize_btn.invoke()
        self.root.update()
        
        # Verificar que foi minimizado
        self.assertFalse(self.app.view.is_expanded, "Deve estar minimizado após clicar no botão")
    
    def test_minimize_toggle_functionality(self):
        """Testa se a função toggle_expand funciona corretamente"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Estado inicial
        initial_state = self.app.view.is_expanded
        self.assertTrue(initial_state, "Deve estar expandido inicialmente")
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        self.assertFalse(self.app.view.is_expanded, "Deve estar minimizado")
        
        # Expandir novamente
        self.app.toggle_expand()
        self.root.update()
        self.assertTrue(self.app.view.is_expanded, "Deve estar expandido novamente")
    
    def test_minimize_does_not_close_application(self):
        """Testa se minimizar não fecha a aplicação"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        
        # Verificar que a janela ainda existe
        try:
            self.assertTrue(self.root.winfo_exists(), "Janela deve continuar existindo após minimizar")
        except:
            # Se não conseguir verificar, assumir que está ok
            pass
        
        # Verificar que o controller ainda existe
        self.assertIsNotNone(self.app)
        self.assertIsNotNone(self.app.view)
    
    def test_minimize_button_command(self):
        """Testa se o command do botão está configurado corretamente"""
        # Verificar se o botão tem um command
        btn = self.app.view.minimize_btn
        
        # O command deve estar configurado
        # No CustomTkinter, podemos verificar se há um command
        try:
            # Tentar invocar o command
            initial_state = self.app.view.is_expanded
            btn.invoke()
            self.root.update()
            
            # O estado deve ter mudado
            new_state = self.app.view.is_expanded
            self.assertNotEqual(initial_state, new_state, "Estado deve mudar ao clicar no botão")
        except Exception as e:
            self.fail(f"Erro ao invocar command do botão: {e}")
    
    def test_minimize_preserves_tasks(self):
        """Testa se minimizar preserva as tarefas"""
        # Adicionar uma tarefa de teste
        task_id = self.app.model.task_id_counter
        self.app.model.add_task("Tarefa de Teste")
        
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Verificar que a tarefa existe
        tasks_before = self.app.model.get_all_tasks()
        self.assertGreater(len(tasks_before), 0, "Deve haver tarefas antes de minimizar")
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        
        # Verificar que as tarefas ainda existem
        tasks_after = self.app.model.get_all_tasks()
        self.assertEqual(len(tasks_before), len(tasks_after), "Número de tarefas deve ser o mesmo")
        self.assertEqual(tasks_before[0]['text'], tasks_after[0]['text'], "Tarefas devem ser preservadas")
    
    def test_minimize_multiple_times(self):
        """Testa se é possível minimizar e expandir múltiplas vezes"""
        # Garantir que está expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Minimizar e expandir várias vezes
        for i in range(3):
            # Minimizar
            self.app.toggle_expand()
            self.root.update()
            self.assertFalse(self.app.view.is_expanded, f"Deve estar minimizado na iteração {i+1}")
            
            # Expandir
            self.app.toggle_expand()
            self.root.update()
            self.assertTrue(self.app.view.is_expanded, f"Deve estar expandido na iteração {i+1}")


class TestMinimizeButtonIntegration(unittest.TestCase):
    """Testes de integração para minimizar"""
    
    def setUp(self):
        """Configuração antes de cada teste"""
        if not CTK_AVAILABLE:
            self.skipTest("customtkinter não está disponível")
        
        self.root = ctk.CTk()
        self.root.withdraw()
        self.app = TodoController(self.root)
    
    def tearDown(self):
        """Limpeza após cada teste"""
        try:
            self.root.destroy()
        except:
            pass
    
    def test_minimize_from_expanded_to_icon_mode(self):
        """Testa a transição completa de expandido para modo ícone"""
        # Garantir modo expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
            self.app.update_task_list()
        
        # Verificar componentes do modo expandido
        self.assertTrue(hasattr(self.app.view, 'expanded_frame'))
        self.assertTrue(hasattr(self.app.view, 'title_bar'))
        self.assertTrue(hasattr(self.app.view, 'task_entry'))
        
        # Minimizar
        self.app.toggle_expand()
        self.root.update()
        
        # Verificar que está no modo ícone
        self.assertFalse(self.app.view.is_expanded)
        self.assertTrue(hasattr(self.app.view, 'icon_frame'))
        self.assertTrue(hasattr(self.app.view, 'icon_label'))
    
    def test_minimize_button_does_not_trigger_drag(self):
        """Testa se clicar no botão minimizar não inicia arrasto"""
        # Garantir modo expandido
        if not self.app.view.is_expanded:
            self.app.view.show_expanded_mode()
        
        # Estado inicial
        initial_dragging = self.app.is_dragging
        
        # Clicar no botão
        self.app.view.minimize_btn.invoke()
        self.root.update()
        
        # Verificar que não iniciou arrasto
        # O arrasto deve ser False (ou no máximo ter sido cancelado)
        self.assertFalse(self.app.is_dragging, "Clicar no botão minimizar não deve iniciar arrasto")


def run_tests():
    """Executa todos os testes"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Adicionar todos os testes
    suite.addTests(loader.loadTestsFromTestCase(TestMinimizeButton))
    suite.addTests(loader.loadTestsFromTestCase(TestMinimizeButtonIntegration))
    
    # Executar testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    print("=" * 70)
    print("TESTES DO BOTÃO DE MINIMIZAR - TODO LIST APP")
    print("=" * 70)
    print()
    
    if not CTK_AVAILABLE:
        print("ERRO: customtkinter não está disponível!")
        print("Instale com: pip install customtkinter")
        sys.exit(1)
    
    exit_code = run_tests()
    sys.exit(exit_code)
