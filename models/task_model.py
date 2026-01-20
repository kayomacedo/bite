"""Modelo de dados para tarefas"""
import sys
import sqlite3
import os
import json
# Adicionar diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from typing import List, Dict, Optional
from utils.config import DATA_FILE


class TaskModel:
    """Modelo para gerenciar tarefas e persistência usando SQLite"""
    
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.tasks: List[Dict] = []
        self.task_id_counter = 0
        self._init_database()
        self._migrate_from_json_if_needed()
        self.load_tasks()
    
    def _init_database(self):
        """Inicializa o banco de dados SQLite"""
        try:
            conn = sqlite3.connect(self.data_file)
            cursor = conn.cursor()
            
            # Criar tabela de tarefas se não existir
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    completed INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL
                )
            ''')
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Erro ao inicializar banco de dados: {e}")
    
    def _migrate_from_json_if_needed(self):
        """Migra dados do JSON antigo para SQLite se necessário"""
        json_file = 'tasks.json'
        if os.path.exists(json_file):
            try:
                conn = sqlite3.connect(self.data_file)
                cursor = conn.cursor()
                
                # Verificar se já existem tarefas no banco
                cursor.execute('SELECT COUNT(*) FROM tasks')
                count = cursor.fetchone()[0]
                
                if count == 0:
                    # Carregar dados do JSON
                    with open(json_file, 'r', encoding='utf-8') as f:
                        tasks = json.load(f)
                    
                    if tasks:
                        # Inserir tarefas do JSON
                        for task in tasks:
                            cursor.execute('''
                                INSERT INTO tasks (id, text, description, completed, created_at)
                                VALUES (?, ?, ?, ?, ?)
                            ''', (
                                task.get('id', 0),
                                task.get('text', ''),
                                task.get('description', ''),
                                1 if task.get('completed', False) else 0,
                                task.get('created_at', datetime.now().isoformat())
                            ))
                        
                        conn.commit()
                        print(f"Migrados {len(tasks)} tarefas do JSON para SQLite")
                
                conn.close()
            except Exception as e:
                print(f"Erro ao migrar dados do JSON: {e}")
    
    def load_tasks(self) -> List[Dict]:
        """Carrega tarefas do banco de dados SQLite"""
        try:
            conn = sqlite3.connect(self.data_file)
            conn.row_factory = sqlite3.Row  # Para retornar dicionários
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM tasks ORDER BY id')
            rows = cursor.fetchall()
            
            self.tasks = []
            for row in rows:
                task = {
                    'id': row['id'],
                    'text': row['text'],
                    'description': row['description'] or '',
                    'completed': bool(row['completed']),
                    'created_at': row['created_at']
                }
                self.tasks.append(task)
            
            # Atualizar contador de IDs
            if self.tasks:
                self.task_id_counter = max(t['id'] for t in self.tasks) + 1
            else:
                # Obter o próximo ID do banco
                cursor.execute('SELECT MAX(id) FROM tasks')
                result = cursor.fetchone()
                max_id = result[0] if result and result[0] is not None else 0
                self.task_id_counter = max_id + 1
            
            conn.close()
            return self.tasks
        except Exception as e:
            print(f"Erro ao carregar tarefas: {e}")
            return []
    
    def save_tasks(self) -> bool:
        """Salva tarefas no banco de dados SQLite"""
        # Com SQLite, cada operação já salva automaticamente
        # Este método é mantido para compatibilidade, mas não faz nada
        return True
    
    def add_task(self, text: str, description: str = '') -> Dict:
        """Adiciona uma nova tarefa"""
        try:
            conn = sqlite3.connect(self.data_file)
            cursor = conn.cursor()
            
            created_at = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO tasks (text, description, completed, created_at)
                VALUES (?, ?, ?, ?)
            ''', (text, description, 0, created_at))
            
            task_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            task = {
                'id': task_id,
                'text': text,
                'description': description,
                'completed': False,
                'created_at': created_at
            }
            self.tasks.append(task)
            self.task_id_counter = max(self.task_id_counter, task_id + 1)
            return task
        except Exception as e:
            print(f"Erro ao adicionar tarefa: {e}")
            return None
    
    def remove_task(self, task_id: int) -> bool:
        """Remove uma tarefa"""
        try:
            conn = sqlite3.connect(self.data_file)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            deleted = cursor.rowcount > 0
            
            conn.commit()
            conn.close()
            
            if deleted:
                self.tasks = [t for t in self.tasks if t['id'] != task_id]
            return deleted
        except Exception as e:
            print(f"Erro ao remover tarefa: {e}")
            return False
    
    def toggle_task(self, task_id: int) -> Optional[Dict]:
        """Alterna o estado de conclusão de uma tarefa"""
        try:
            conn = sqlite3.connect(self.data_file)
            cursor = conn.cursor()
            
            # Obter estado atual
            cursor.execute('SELECT completed FROM tasks WHERE id = ?', (task_id,))
            row = cursor.fetchone()
            
            if row:
                new_completed = 0 if row[0] else 1
                cursor.execute('''
                    UPDATE tasks SET completed = ? WHERE id = ?
                ''', (new_completed, task_id))
                
                conn.commit()
                conn.close()
                
                # Atualizar na lista em memória
                for task in self.tasks:
                    if task['id'] == task_id:
                        task['completed'] = bool(new_completed)
                        return task
            else:
                conn.close()
                return None
        except Exception as e:
            print(f"Erro ao alternar tarefa: {e}")
            return None
    
    def update_task_description(self, task_id: int, description: str) -> Optional[Dict]:
        """Atualiza a descrição de uma tarefa"""
        try:
            conn = sqlite3.connect(self.data_file)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE tasks SET description = ? WHERE id = ?
            ''', (description, task_id))
            
            updated = cursor.rowcount > 0
            conn.commit()
            conn.close()
            
            if updated:
                # Atualizar na lista em memória
                for task in self.tasks:
                    if task['id'] == task_id:
                        task['description'] = description
                        return task
            return None
        except Exception as e:
            print(f"Erro ao atualizar descrição: {e}")
            return None
    
    def get_task(self, task_id: int) -> Optional[Dict]:
        """Obtém uma tarefa por ID"""
        try:
            # Buscar na lista em memória primeiro
            for task in self.tasks:
                if task['id'] == task_id:
                    return task
            
            # Se não encontrar, buscar no banco
            conn = sqlite3.connect(self.data_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'id': row['id'],
                    'text': row['text'],
                    'description': row['description'] or '',
                    'completed': bool(row['completed']),
                    'created_at': row['created_at']
                }
            return None
        except Exception as e:
            print(f"Erro ao obter tarefa: {e}")
            return None
    
    def get_all_tasks(self) -> List[Dict]:
        """Retorna todas as tarefas"""
        # Retornar lista em memória (já sincronizada com o banco)
        return self.tasks.copy()
    
    def format_description_as_list(self, description: str) -> str:
        """Formata a descrição convertendo linhas que começam com # em itens de lista"""
        if not description:
            return description
        
        lines = description.split('\n')
        formatted_lines = []
        
        for line in lines:
            stripped = line.strip()
            # Se a linha começa com #, converter para item de lista
            if stripped.startswith('#'):
                # Remover o # e adicionar bullet point
                item_text = stripped[1:].strip()
                if item_text:
                    formatted_lines.append(f"• {item_text}")
                else:
                    formatted_lines.append(line)  # Manter linha vazia com #
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
