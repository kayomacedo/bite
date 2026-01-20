# Estrutura MVC - Todo List App

Este projeto foi refatorado para seguir o padrão arquitetural **MVC (Model-View-Controller)**.

## 📁 Estrutura de Pastas

```
todo-list/
├── models/              # Modelos de dados
│   ├── __init__.py
│   └── task_model.py    # Modelo de tarefas e persistência
│
├── views/               # Componentes de interface
│   ├── __init__.py
│   ├── main_window.py   # Janela principal
│   ├── task_list_view.py # Lista de tarefas
│   ├── description_modal.py # Modal de visualização de descrição
│   └── edit_description_modal.py # Modal de edição de descrição
│
├── controllers/         # Lógica de controle
│   ├── __init__.py
│   └── todo_controller.py # Controller principal
│
├── utils/               # Utilitários e configurações
│   ├── __init__.py
│   ├── config.py        # Constantes e configurações
│   └── system_tray.py   # Gerenciamento da bandeja do sistema
│
├── tests/               # Testes automatizados
│   ├── __init__.py
│   ├── test_minimize_button.py
│   └── test_minimize_visual.py
│
├── main.py              # Ponto de entrada da aplicação
├── run_tests.py         # Script para executar todos os testes
├── tasks.db             # Banco de dados SQLite (criado automaticamente)
└── requirements.txt     # Dependências
```

## 🏗️ Arquitetura MVC

### **Model (Modelo)**
- **Responsabilidade**: Gerenciar dados e lógica de negócio
- **Arquivo**: `models/task_model.py`
- **Funcionalidades**:
  - CRUD de tarefas (Create, Read, Update, Delete)
  - Persistência em banco de dados SQLite
  - Migração automática de dados JSON para SQLite
  - Formatação de descrições (lista com #)
  - Gerenciamento de estado de conclusão das tarefas

### **View (Visualização)**
- **Responsabilidade**: Interface do usuário
- **Arquivos**:
  - `views/main_window.py`: Janela principal (modo ícone/expandido)
  - `views/task_list_view.py`: Lista de tarefas com mensagem quando vazia
  - `views/description_modal.py`: Modal de visualização com conexão visual
  - `views/edit_description_modal.py`: Modal de edição de descrições
- **Funcionalidades**:
  - Renderização de componentes
  - Captura de eventos do usuário
  - Exibição de dados
  - Mensagem informativa quando não há tarefas
  - Conexão visual (linha) entre tarefa e modal de descrição
  - Ajuste dinâmico da altura da janela baseado no número de tarefas

### **Controller (Controlador)**
- **Responsabilidade**: Coordenar Model e View
- **Arquivo**: `controllers/todo_controller.py`
- **Funcionalidades**:
  - Gerenciar eventos
  - Coordenar comunicação entre Model e View
  - Lógica de arrasto, posicionamento, etc.

### **Utils (Utilitários)**
- **Responsabilidade**: Configurações e utilitários
- **Arquivos**:
  - `utils/config.py`: Constantes e configurações
    - Paleta de cores minimalista
    - Configurações de janela
    - Flags de dependências opcionais
    - Configuração do arquivo de dados (SQLite)
  - `utils/system_tray.py`: Gerenciamento da bandeja do sistema
    - Ícone na bandeja do sistema
    - Menu de contexto
    - Integração com o controller

## 🚀 Como Usar

### Executar a aplicação:
```bash
python main.py
```

### Estrutura de Importação:
```python
# Model
from models.task_model import TaskModel

# Views
from views.main_window import MainWindow
from views.task_list_view import TaskListView

# Controller
from controllers.todo_controller import TodoController

# Utils
from utils.config import COLORS, WINDOW_CONFIG
```

## 🔄 Fluxo de Dados

1. **Usuário interage com View** → View dispara evento
2. **Controller recebe evento** → Processa lógica
3. **Controller atualiza Model** → Model persiste dados
4. **Controller atualiza View** → View renderiza mudanças

## 📝 Exemplo de Uso

```python
# Criar controller (coordena tudo)
controller = TodoController(root)

# Controller cria Model e Views internamente
# Model gerencia dados
# Views renderizam interface
# Controller coordena tudo
```

## ✅ Benefícios da Arquitetura MVC

1. **Separação de Responsabilidades**: Cada componente tem uma função clara
2. **Manutenibilidade**: Código mais organizado e fácil de manter
3. **Testabilidade**: Componentes podem ser testados isoladamente
4. **Escalabilidade**: Fácil adicionar novas features
5. **Reutilização**: Views e Models podem ser reutilizados

## 📊 Banco de Dados

O projeto utiliza **SQLite** para persistência de dados:

- **Arquivo**: `tasks.db` (criado automaticamente)
- **Tabela**: `tasks`
  - `id`: INTEGER PRIMARY KEY AUTOINCREMENT
  - `text`: TEXT NOT NULL
  - `description`: TEXT DEFAULT ''
  - `completed`: INTEGER DEFAULT 0
  - `created_at`: TEXT NOT NULL

### Migração Automática

Se você já tinha um arquivo `tasks.json` anterior, os dados serão migrados automaticamente para SQLite na primeira execução após a atualização.

## 🎨 Funcionalidades Implementadas

- ✅ Arquitetura MVC completa
- ✅ Persistência em SQLite
- ✅ Migração automática de JSON para SQLite
- ✅ Descrições de tarefas com formatação de lista
- ✅ Modal de visualização de descrição com conexão visual
- ✅ Modal de edição de descrição
- ✅ System tray integrado
- ✅ Ajuste dinâmico da altura da janela
- ✅ Mensagem quando não há tarefas
- ✅ Modo ícone e modo expandido
- ✅ Arrasto de janela customizado

## 🔧 Próximos Passos

- Adicionar mais testes unitários para cada componente
- Implementar filtros e busca de tarefas
- Adicionar categorias/tags para tarefas
- Implementar exportação/importação de dados
- Adicionar mais funcionalidades mantendo a estrutura MVC
