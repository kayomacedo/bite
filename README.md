# bite - Aplicativo Desktop Flutuante de Tarefas

Um aplicativo de lista de tarefas desenvolvido em Python que fica sempre visível sobre outras janelas, com modo ícone compacto e modo expandido.

## Características

- ✅ **Sempre no topo**: A janela fica sobreposta a todas as outras aplicações
- 🎯 **Modo ícone**: Interface compacta que ocupa pouco espaço na tela
- 📋 **Modo expandido**: Lista completa de tarefas quando necessário
- 🖱️ **Arrastável**: Pode ser movido pela tela arrastando com o mouse
- 💾 **Persistência SQLite**: Salva automaticamente as tarefas em banco de dados SQLite
- 📝 **Descrições de tarefas**: Adicione descrições detalhadas às suas tarefas com formatação de lista
- 🎨 **Interface moderna**: Design moderno e minimalista com CustomTkinter
- 🔲 **Bandeja do sistema**: Ícone na bandeja do sistema para acesso rápido
- 🔄 **Migração automática**: Migra automaticamente dados antigos de JSON para SQLite
- 🎵 **Som de vitória**: Reproduz um som agradável quando você conclui uma tarefa

## Requisitos

- Python 3.6 ou superior
- tkinter (geralmente já vem com Python)
- **customtkinter** (para interface moderna)
- pywin32 (apenas no Windows, para melhor detecção de cliques)
- pystray (para ícone na bandeja do sistema)
- Pillow (para criar o ícone)

## Instalação

1. Clone ou baixe este repositório
2. **IMPORTANTE**: Instale as dependências necessárias:

```bash
pip install -r requirements.txt
```

**Nota**: O ícone da bandeja do sistema requer `pystray` e `Pillow`. Sem essas dependências, o aplicativo funcionará, mas o ícone da bandeja não aparecerá.

## Como usar

1. Execute o aplicativo:

```bash
python main.py
```

2. **Modo ícone**: Inicialmente, o aplicativo aparece como um pequeno ícone (logo) no canto superior direito da tela

3. **Expandir**: 
   - Clique no ícone para expandir e ver a lista completa de tarefas
   - Ou dê um duplo clique no ícone
4. **Arrastar o ícone**: Clique e arraste o ícone para qualquer lugar da tela para ancorá-lo onde preferir

5. **Adicionar tarefa**: 
   - Digite a tarefa no campo de texto
   - Pressione Enter ou clique no botão "+"

6. **Adicionar descrição à tarefa**:
   - Clique no botão "○" ao lado da tarefa para adicionar/editar descrição
   - Use "#" no início de cada linha para criar listas formatadas
   - Exemplo: `#Item 1\n#Item 2` será exibido como lista com bullets

7. **Visualizar descrição**: Clique no texto da tarefa para ver sua descrição completa em um modal

8. **Marcar como concluída**: Clique no círculo (○) ao lado da tarefa para marcá-la como concluída

9. **Remover tarefa**: Clique no "×" vermelho para remover uma tarefa

10. **Minimizar**: 
   - Clique no botão "−" na barra de título para voltar ao modo ícone
   - Clique em outra janela (o aplicativo voltará ao modo ícone automaticamente)
   - Feche a janela para minimizar para a bandeja do sistema

11. **Bandeja do sistema**: 
   - O aplicativo aparece na bandeja do sistema (system tray)
   - Clique com o botão direito no ícone para ver o menu
   - Selecione "Mostrar" para restaurar a janela
   - Selecione "Fechar" para encerrar completamente o aplicativo

12. **Mover**: 
   - Arraste a janela expandida pela barra de título para movê-la pela tela
   - Arraste o ícone para posicioná-lo onde quiser na tela

13. **Lista vazia**: Quando não houver tarefas, uma mensagem será exibida indicando que você pode adicionar tarefas acima

## Build do Executável

Para criar um executável standalone usando cx_Freeze:

### Windows
```bash
build.bat
```

### Linux/Mac
```bash
chmod +x build.sh
./build.sh
```

O executável será criado na pasta `build/`. Veja `BUILD.md` para mais detalhes.

## Estrutura de arquivos

- `main.py` - Ponto de entrada da aplicação
- `models/` - Modelos de dados (MVC)
- `views/` - Componentes de interface (MVC)
- `controllers/` - Lógica de controle (MVC)
- `utils/` - Utilitários e configurações
- `tests/` - Testes automatizados
- `setup.py` - Configuração do cx_Freeze para build
- `build.bat` / `build.sh` - Scripts de build
- `tasks.db` - Banco de dados SQLite onde as tarefas são salvas (criado automaticamente)
- `requirements.txt` - Dependências do projeto
- `README.md` - Este arquivo
- `README_MVC.md` - Documentação da arquitetura MVC
- `BUILD.md` - Guia completo de build
- `CHANGELOG.md` - Histórico de mudanças do projeto

## Funcionalidades técnicas

- **Arquitetura MVC**: Separação clara entre Model, View e Controller
- Janela sempre no topo usando `attributes('-topmost', True)`
- Janela sem bordas usando `overrideredirect(True)`
- Detecção de clique fora da janela para minimizar automaticamente
- Sistema de arrasto customizado
- **Persistência SQLite**: Banco de dados SQLite para armazenamento eficiente
- Migração automática de dados JSON para SQLite (se existir arquivo antigo)
- Interface responsiva que se ajusta automaticamente ao número de tarefas
- Modal de descrição com conexão visual (linha) entre tarefa e descrição
- Formatação de descrições com suporte a listas usando marcador "#"
- Mensagem informativa quando não há tarefas cadastradas

## Notas

- O aplicativo salva automaticamente as tarefas no banco de dados SQLite `tasks.db` no mesmo diretório
- Se você já tinha um arquivo `tasks.json`, os dados serão migrados automaticamente para SQLite na primeira execução
- No Windows, a detecção de clique fora funciona melhor com `pywin32` instalado
- O aplicativo funciona em outros sistemas operacionais, mas algumas funcionalidades podem ser limitadas
- Quando você fecha a janela, o aplicativo vai para a bandeja do sistema. Use o menu de contexto no ícone para fechar completamente

## Desenvolvido com

- Python 3
- **CustomTkinter** (GUI moderna)
- tkinter (base)
- **SQLite** (persistência de dados)
- pystray (system tray)
- Pillow (processamento de imagens)
