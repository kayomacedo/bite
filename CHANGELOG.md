# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

## [Atual] - 2024

### Adicionado
- Migração para SQLite como banco de dados principal
- Migração automática de dados JSON para SQLite
- Mensagem informativa quando não há tarefas cadastradas
- Modal de descrição com conexão visual (linha) entre tarefa e descrição
- Suporte a formatação de descrições usando marcador "#" para criar listas
- Ajuste dinâmico da altura da janela baseado no número de tarefas
- System tray integrado para acesso rápido
- Arquitetura MVC completa (Model-View-Controller)

### Modificado
- Persistência de dados migrada de JSON para SQLite
- Interface melhorada com mensagens informativas
- Cálculo dinâmico da altura da janela
- Melhorias na experiência do usuário

### Removido
- Arquivos de teste antigos (`test_description_modal.py`, `test_tray.py`)
- Código monolítico antigo (`todo_app.py`) - substituído por arquitetura MVC

### Corrigido
- Mensagem de lista vazia agora aparece corretamente
- Melhorias na renderização de componentes
- Ajustes no timing de atualização da interface

## Estrutura do Projeto

### Arquitetura MVC
- **Models**: Gerenciamento de dados e persistência
- **Views**: Componentes de interface do usuário
- **Controllers**: Lógica de controle e coordenação
- **Utils**: Configurações e utilitários

### Banco de Dados
- SQLite (`tasks.db`)
- Migração automática de JSON para SQLite
- Estrutura de tabela otimizada para tarefas

### Funcionalidades Principais
- Modo ícone compacto
- Modo expandido com lista completa
- Descrições de tarefas com formatação
- System tray integration
- Janela sempre no topo
- Arrasto customizado
