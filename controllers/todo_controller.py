"""Controller principal da aplicação Todo List"""
import time
import sys
import os
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk
from models.task_model import TaskModel
from views.main_window import MainWindow
from views.task_list_view import TaskListView
from utils.config import COLORS, WINDOW_CONFIG, HAS_WIN32, HAS_PYSTRAY, APP_VERSION
from utils.system_tray import SystemTray
from utils.updater import Updater

# Importar módulo de som para tocar som de vitória
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class TodoController:
    """Controller que coordena Model e View"""
    
    def __init__(self, root):
        self.root = root
        self.model = TaskModel()
        self.view = MainWindow(root, self)
        self.task_list_view = TaskListView(self.view.scrollable_frame, self)
        
        # Estado da aplicação
        self.is_dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.user_interacting = False
        self.last_interaction_time = 0
        self.minimize_pending = None
        
        # Estado para detectar clique simples no ícone
        self.icon_click_x = 0
        self.icon_click_y = 0
        self.icon_click_time = 0
        self.icon_click_pending = None
        
        # Estado do modal de descrição
        self._description_modal_open = False
        self._description_modal_task_id = None
        self._description_modal_opened_at = None
        self.description_modal = None
        
        # Configurar eventos
        self._setup_events()
        
        # Atualizar lista inicial
        self.update_task_list()
        
        # Configurar posição inicial
        self.update_position()
        
        # Configurar system tray (sempre ativo)
        self.system_tray = SystemTray(self)
        
        # Configurar sistema de atualização
        self.updater = Updater(self)
        
        # Verificar atualizações automaticamente ao iniciar (em background)
        self.root.after(2000, self._check_updates_on_start)
        
        # Iniciar minimizado na bandeja (opcional - descomente se quiser iniciar escondido)
        # self.root.withdraw()
        # self.view.show_icon_mode()
    
    def _setup_events(self):
        """Configura eventos da aplicação"""
        self.view.setup_drag_bindings(
            self._start_drag,
            self._on_drag,
            self._stop_drag
        )
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.after(100, self._check_click_outside)
    
    def _start_drag(self, event):
        """Inicia o arrasto da janela"""
        widget = event.widget
        widget_type = type(widget).__name__
        
        # Verificar se está minimizando (flag da view)
        if hasattr(self.view, '_minimizing') and self.view._minimizing:
            return
        
        if widget_type == 'Entry':
            return
        
        if widget_type == 'Button':
            try:
                btn_text = widget.cget('text')
                if btn_text in ['+', '×', '−', '✕']:
                    return
            except:
                pass
        
        # Verificar se o clique foi no botão de minimizar através do caminho do widget
        try:
            widget_str = str(widget)
            # Se o widget ou qualquer parent for o botão de minimizar, não arrastar
            if hasattr(self.view, 'minimize_btn'):
                minimize_btn_str = str(self.view.minimize_btn)
                if minimize_btn_str in widget_str or widget == self.view.minimize_btn:
                    return
        except:
            pass
        
        # Verificar se é clique no ícone (modo compacto)
        if not self.view.is_expanded:
            # Marcar posição inicial do clique
            self.icon_click_x = event.x_root
            self.icon_click_y = event.y_root
            self.icon_click_time = time.time()
            
            # Agendar verificação para expandir se não arrastar
            if self.icon_click_pending:
                try:
                    self.root.after_cancel(self.icon_click_pending)
                except:
                    pass
            
            self.icon_click_pending = self.root.after(150, self._check_icon_click_expand)
        
        self.is_dragging = True
        self.drag_start_x = event.x_root - self.root.winfo_x()
        self.drag_start_y = event.y_root - self.root.winfo_y()
    
    def _on_drag(self, event):
        """Durante o arrasto"""
        if self.is_dragging:
            # Se está arrastando, cancelar verificação de clique simples
            if self.icon_click_pending:
                try:
                    self.root.after_cancel(self.icon_click_pending)
                    self.icon_click_pending = None
                except:
                    pass
            
            x = event.x_root - self.drag_start_x
            y = event.y_root - self.drag_start_y
            self.root.geometry(f"+{x}+{y}")
            
            # Fechar modal ao arrastar
            if self._description_modal_open:
                self._close_description_modal()
    
    def _stop_drag(self, event):
        """Para o arrasto"""
        # Verificar se foi um clique simples no ícone (sem arrasto significativo)
        if not self.view.is_expanded and self.icon_click_pending:
            try:
                # Verificar se houve movimento significativo
                current_x = self.root.winfo_x()
                current_y = self.root.winfo_y()
                
                # Calcular movimento
                movement_x = abs(event.x_root - self.icon_click_x)
                movement_y = abs(event.y_root - self.icon_click_y)
                
                # Se o movimento foi muito pequeno (< 3 pixels), é um clique simples
                if movement_x < 3 and movement_y < 3:
                    # Cancelar verificação pendente e expandir imediatamente
                    try:
                        self.root.after_cancel(self.icon_click_pending)
                    except:
                        pass
                    self.icon_click_pending = None
                    # Expandir após pequeno delay para garantir que o arrasto terminou
                    self.root.after(50, self.toggle_expand)
            except:
                pass
        
        self.is_dragging = False
    
    def _check_icon_click_expand(self):
        """Verifica se o clique no ícone foi para expandir (não arrastou)"""
        # Verificar se está minimizando (não expandir se estiver minimizando)
        if hasattr(self.view, '_minimizing') and self.view._minimizing:
            self.icon_click_pending = None
            return
        
        if not self.view.is_expanded and not self.is_dragging:
            # Se não houve arrasto significativo, expandir
            try:
                current_x = self.root.winfo_x()
                current_y = self.root.winfo_y()
                
                # Verificar se a posição mudou significativamente
                movement_x = abs(current_x - (self.icon_click_x - self.drag_start_x))
                movement_y = abs(current_y - (self.icon_click_y - self.drag_start_y))
                
                # Se o movimento foi muito pequeno, expandir
                if movement_x < 5 and movement_y < 5:
                    self.toggle_expand()
            except:
                # Em caso de erro, expandir de qualquer forma (mas só se não estiver minimizando)
                if not (hasattr(self.view, '_minimizing') and self.view._minimizing):
                    self.toggle_expand()
        
        self.icon_click_pending = None
    
    def toggle_expand(self, event=None):
        """Alterna entre modo ícone e expandido"""
        # Cancelar qualquer arrasto em andamento
        self.is_dragging = False
        
        # Cancelar verificações pendentes
        if self.icon_click_pending:
            try:
                self.root.after_cancel(self.icon_click_pending)
            except:
                pass
            self.icon_click_pending = None
        
        # Verificar estado atual ANTES de alternar
        current_state = self.view.is_expanded
        
        # Alternar entre modos
        if current_state:
            # Minimizar para modo ícone
            self.view.show_icon_mode()
        else:
            # Expandir
            self.view.show_expanded_mode()
            self.update_task_list()
        
        # Forçar atualização da interface
        self.root.update_idletasks()
        self.root.update()
    
    def update_position(self):
        """Atualiza a posição da janela"""
        if not hasattr(self, 'initial_position_set'):
            screen_width = self.root.winfo_screenwidth()
            screen_height = self.root.winfo_screenheight()
            
            if self.view.is_expanded:
                x = screen_width - WINDOW_CONFIG['expanded_width'] - 50
                y = 50
                self.root.geometry(f"{WINDOW_CONFIG['expanded_width']}x{WINDOW_CONFIG['expanded_height']}+{x}+{y}")
            else:
                x = screen_width - 85
                y = 50
                self.root.geometry(f"75x75+{x}+{y}")
            
            self.initial_position_set = True
    
    def update_icon_position(self):
        """Atualiza posição no modo ícone"""
        current_x = self.root.winfo_x()
        current_y = self.root.winfo_y()
        icon_size = WINDOW_CONFIG['icon_size']
        
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        if current_x + icon_size > screen_width:
            current_x = screen_width - icon_size - 10
        if current_x < 0:
            current_x = 10
        if current_y + icon_size > screen_height:
            current_y = screen_height - icon_size - 10
        if current_y < 0:
            current_y = 10
        
        self.root.geometry(f"{icon_size}x{icon_size}+{current_x}+{current_y}")
    
    def update_expanded_position(self):
        """Atualiza posição no modo expandido"""
        window_width = WINDOW_CONFIG['expanded_width']
        
        # Calcular altura baseada no número de tarefas
        # Altura base: title bar (50) + input frame (70) + padding (40) = ~160
        # Altura por tarefa: ~42 pixels (com padding de 4px acima e abaixo)
        # Sem scrollbar: mostrar todas as tarefas
        tasks = self.model.get_all_tasks()
        num_tasks = len(tasks)
        
        # Altura base da janela (sem tarefas)
        # Title bar: 50px + Input frame: 70px + Padding: 40px = 160px
        base_height = 160
        
        # Altura por tarefa (altura do frame + padding)
        # Cada tarefa tem aproximadamente 42 pixels de altura
        task_height = 42
        
        # Calcular altura dinamicamente para mostrar todas as tarefas
        if num_tasks == 0:
            # Sem tarefas: altura mínima maior para mostrar mensagem
            window_height = base_height + 100  # Espaço extra para mensagem vazia
        else:
            # Mostrar todas as tarefas sem scrollbar
            window_height = base_height + (num_tasks * task_height)
        
        # Garantir altura mínima e máxima
        window_height = max(window_height, 300)  # Altura mínima aumentada para mensagem
        window_height = min(window_height, WINDOW_CONFIG['expanded_height'])  # Altura máxima
        
        current_x = self.root.winfo_x()
        current_y = self.root.winfo_y()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        margin = 10
        
        if current_x + window_width > screen_width - margin:
            current_x = screen_width - window_width - margin
        if current_x < margin:
            current_x = margin
        if current_y + window_height > screen_height - margin:
            current_y = screen_height - window_height - margin
        if current_y < margin:
            current_y = margin
        
        self.root.geometry(f"{window_width}x{window_height}+{current_x}+{current_y}")
    
    def add_task(self, event=None):
        """Adiciona uma nova tarefa"""
        self._on_user_interaction()
        task_text = self.view.get_task_entry_text()
        
        if not task_text:
            return
        
        self.model.add_task(task_text)
        self.view.clear_task_entry()
        self.update_task_list()
    
    def remove_task(self, task_id):
        """Remove uma tarefa"""
        self._on_user_interaction()
        self.model.remove_task(task_id)
        self.update_task_list()
    
    def toggle_task(self, task_id):
        """Alterna o estado de conclusão de uma tarefa"""
        self._on_user_interaction()
        
        # Obter estado atual antes de alternar
        task = self.model.get_task(task_id)
        was_completed = task['completed'] if task else False
        
        # Alternar tarefa
        updated_task = self.model.toggle_task(task_id)
        
        # Se a tarefa foi concluída (não estava completa antes e agora está), tocar som de vitória
        if updated_task and not was_completed and updated_task['completed']:
            self._play_victory_sound()
        
        self.update_task_list()
    
    def _play_victory_sound(self):
        """Toca um som de vitória quando uma tarefa é concluída"""
        try:
            if sys.platform == "win32" and HAS_WINSOUND:
                # Tocar um som de vitória usando beeps musicais
                # Sequência de notas ascendentes (do, re, mi, fa, sol)
                frequencies = [523, 587, 659, 698, 784]  # Frequências em Hz
                duration = 150  # Duração de cada nota em ms
                
                for freq in frequencies:
                    winsound.Beep(freq, duration)
            else:
                # Fallback: usar som do sistema se disponível
                try:
                    if HAS_WINSOUND:
                        # Tocar som de sistema padrão (Asterisk)
                        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS)
                except:
                    pass
        except Exception as e:
            # Silenciosamente ignorar erros de som
            pass
    
    def update_task_list(self):
        """Atualiza a lista de tarefas na view"""
        tasks = self.model.get_all_tasks()
        
        # Só atualizar se estiver no modo expandido
        if not self.view.is_expanded:
            return
        
        self.task_list_view.update_task_list(tasks)
        
        # Forçar atualização visual
        self.root.update_idletasks()
        self.root.update()
        
        # Atualizar altura da janela se estiver expandida
        if self.view.is_expanded:
            self.root.after(50, self.update_expanded_position)
    
    def show_task_description(self, task_id, task_widget=None):
        """Mostra o modal de descrição"""
        self._on_user_interaction()
        
        # Verificar se já está aberto para esta tarefa
        if (self._description_modal_open and 
            self._description_modal_task_id == task_id):
            self._close_description_modal()
            return
        
        task = self.model.get_task(task_id)
        if not task or not task.get('description', '').strip():
            return
        
        # Importar aqui para evitar importação circular
        from views.description_modal import DescriptionModal
        
        # Fechar modal anterior se existir
        if self._description_modal_open:
            self._close_description_modal()
        
        # Obter posição da task se o widget foi fornecido
        task_position = None
        if task_widget:
            try:
                task_x = task_widget.winfo_rootx()
                task_y = task_widget.winfo_rooty()
                task_height = task_widget.winfo_height()
                # Posição central da task
                task_position = (task_x, task_y + task_height // 2)
            except:
                pass
        
        # Criar novo modal
        self.description_modal = DescriptionModal(
            self.root,
            task,
            self._close_description_modal,
            self.model.format_description_as_list,
            task_position=task_position
        )
        
        self._description_modal_open = True
        self._description_modal_task_id = task_id
        self._description_modal_opened_at = time.time()
        
        # Configurar fechamento ao clicar fora
        self._setup_modal_click_outside()
    
    def edit_task_description(self, task_id):
        """Abre modal para editar descrição"""
        self._on_user_interaction()
        task = self.model.get_task(task_id)
        if not task:
            return
        
        # Importar aqui para evitar importação circular
        from views.edit_description_modal import EditDescriptionModal
        
        def on_save(description):
            self.model.update_task_description(task_id, description)
            self.update_task_list()
        
        EditDescriptionModal(self.root, task, on_save)
    
    def _close_description_modal(self):
        """Fecha o modal de descrição"""
        if hasattr(self, 'description_modal') and self.description_modal:
            try:
                if self.description_modal.winfo_exists():
                    self.description_modal.destroy()
            except:
                pass
        
        self._description_modal_open = False
        self._description_modal_task_id = None
        self._description_modal_opened_at = None
        self.description_modal = None
    
    def _setup_modal_click_outside(self):
        """Configura fechamento do modal ao clicar fora"""
        def check_click_outside_modal(event):
            if not self._description_modal_open:
                return
            
            # Ignorar cliques muito rápidos após abrir
            if self._description_modal_opened_at:
                time_since_open = time.time() - self._description_modal_opened_at
                if time_since_open < 0.5:
                    return
            
            # Verificar se clique foi fora do modal
            widget = event.widget
            try:
                widget_path = str(widget)
                modal_path = str(self.description_modal)
                if modal_path in widget_path or widget == self.description_modal:
                    return
            except:
                pass
            
            try:
                click_x = event.x_root
                click_y = event.y_root
                
                modal_x = self.description_modal.winfo_x()
                modal_y = self.description_modal.winfo_y()
                modal_width = self.description_modal.winfo_width()
                modal_height = self.description_modal.winfo_height()
                
                click_inside_modal = (
                    modal_x <= click_x <= modal_x + modal_width and
                    modal_y <= click_y <= modal_y + modal_height
                )
                
                if not click_inside_modal:
                    main_x = self.root.winfo_x()
                    main_y = self.root.winfo_y()
                    main_width = self.root.winfo_width()
                    main_height = self.root.winfo_height()
                    
                    click_inside_main = (
                        main_x <= click_x <= main_x + main_width and
                        main_y <= click_y <= main_y + main_height
                    )
                    
                    if click_inside_main:
                        self.root.after(100, self._close_description_modal)
            except:
                pass
        
        self.root.bind('<Button-1>', check_click_outside_modal, add='+')
    
    def _on_user_interaction(self):
        """Marca interação do usuário"""
        if not self.view.is_expanded:
            return
        
        self.user_interacting = True
        self.last_interaction_time = time.time()
        
        if self.minimize_pending:
            try:
                self.root.after_cancel(self.minimize_pending)
            except:
                pass
            self.minimize_pending = None
    
    def _check_click_outside(self):
        """Verifica cliques fora da janela"""
        if not self.view.is_expanded or self.is_dragging or self.user_interacting:
            self.root.after(500, self._check_click_outside)
            return
        
        # Lógica simplificada de verificação
        self.root.after(500, self._check_click_outside)
    
    def on_closing(self):
        """Trata o fechamento da janela - minimiza para bandeja"""
        # Salvar tarefas
        self.model.save_tasks()
        
        # Minimizar para bandeja (esconder janela, mas manter na bandeja)
        self.root.withdraw()
        self.view.show_icon_mode()
        # Não fechar completamente - apenas esconder
    
    def _show_window_impl(self):
        """Implementação interna para mostrar a janela"""
        self.root.deiconify()
        self.root.attributes('-topmost', True)
        self.root.lift()
        self.root.focus_force()
        if not self.view.is_expanded:
            self.view.show_expanded_mode()
            self.update_task_list()
    
    def quit_app(self):
        """Fecha completamente o aplicativo"""
        # Salvar tarefas
        self.model.save_tasks()
        
        # Parar system tray
        if hasattr(self, 'system_tray'):
            self.system_tray.stop()
        
        # Fechar janela
        self.root.quit()
        self.root.destroy()
        
        # Forçar saída
        sys.exit(0)
    
    def _check_updates_on_start(self):
        """Verifica atualizações silenciosamente ao iniciar"""
        self.updater.check_for_updates(callback=self._on_update_check_result)
    
    def check_updates(self):
        """Verifica atualizações manualmente"""
        self.updater.check_for_updates(callback=self._on_update_check_result_manual)
    
    def _on_update_check_result(self, update_available, latest_version, release_notes, release_url):
        """Callback quando verificação automática de atualizações termina"""
        if update_available:
            # Mostrar notificação apenas se houver atualização
            self._show_update_available_notification(latest_version, release_notes, release_url)
    
    def _on_update_check_result_manual(self, update_available, latest_version, release_notes, release_url):
        """Callback quando verificação manual de atualizações termina"""
        if update_available:
            self._show_update_available_dialog(latest_version, release_notes, release_url)
        elif update_available is False:
            # Mostrar mensagem de que está atualizado
            self._show_no_update_dialog()
        else:
            # Erro na verificação
            self._show_update_error_dialog(release_notes)
    
    def _show_update_available_notification(self, latest_version, release_notes, release_url):
        """Mostra notificação quando há atualização disponível"""
        try:
            import tkinter.messagebox as messagebox
            current_version = self.updater.get_current_version()
            msg = f"Atualização disponível!\n\n"
            msg += f"Versão atual: {current_version}\n"
            msg += f"Nova versão: {latest_version}\n\n"
            msg += "Deseja atualizar agora?"
            
            result = messagebox.askyesno("Atualização Disponível", msg)
            if result:
                self._start_update(latest_version, release_notes, release_url)
        except Exception as e:
            print(f"Erro ao mostrar notificação de atualização: {e}")
    
    def _show_update_available_dialog(self, latest_version, release_notes, release_url):
        """Mostra diálogo de atualização disponível"""
        try:
            import tkinter.messagebox as messagebox
            current_version = self.updater.get_current_version()
            msg = f"Atualização disponível!\n\n"
            msg += f"Versão atual: {current_version}\n"
            msg += f"Nova versão: {latest_version}\n\n"
            if release_notes:
                # Limitar tamanho das notas de release
                notes = release_notes[:500] + "..." if len(release_notes) > 500 else release_notes
                msg += f"Notas da versão:\n{notes}\n\n"
            msg += "Deseja baixar e instalar a atualização?"
            
            result = messagebox.askyesno("Atualização Disponível", msg)
            if result:
                self._start_update(latest_version, release_notes, release_url)
        except Exception as e:
            print(f"Erro ao mostrar diálogo de atualização: {e}")
    
    def _show_no_update_dialog(self):
        """Mostra mensagem de que não há atualização"""
        try:
            import tkinter.messagebox as messagebox
            current_version = self.updater.get_current_version()
            messagebox.showinfo("Sem Atualizações", 
                              f"Você está usando a versão mais recente ({current_version})!")
        except Exception as e:
            print(f"Erro ao mostrar diálogo: {e}")
    
    def _show_update_error_dialog(self, error_msg):
        """Mostra mensagem de erro ao verificar atualizações"""
        try:
            import tkinter.messagebox as messagebox
            messagebox.showerror("Erro", 
                               f"Não foi possível verificar atualizações:\n\n{error_msg}")
        except Exception as e:
            print(f"Erro ao mostrar diálogo de erro: {e}")
    
    def _start_update(self, latest_version, release_notes, release_url):
        """Inicia o processo de atualização"""
        # Por enquanto, apenas abrir o release no navegador
        # Em uma versão futura, pode implementar download e instalação automática
        try:
            import webbrowser
            webbrowser.open(release_url)
        except Exception as e:
            print(f"Erro ao abrir URL de atualização: {e}")
            # Fallback: mostrar mensagem
            try:
                import tkinter.messagebox as messagebox
                messagebox.showinfo("Atualização", 
                                  f"Por favor, baixe a versão {latest_version} de:\n{release_url}")
            except:
                pass