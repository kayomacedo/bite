# Guia de Build - Todo List

Este guia explica como criar um executável do Todo List usando cx_Freeze.

## Pré-requisitos

1. **Python 3.6 ou superior** instalado
2. **Todas as dependências** instaladas:
   ```bash
   pip install -r requirements.txt
   ```

## Instalação do cx_Freeze

Se ainda não tiver o cx_Freeze instalado:

```bash
pip install cx_Freeze
```

Ou instale todas as dependências:

```bash
pip install -r requirements.txt
```

## Build no Windows

### Método 1: Usando o script batch (recomendado)

Execute o arquivo `build.bat`:

```bash
build.bat
```

### Método 2: Usando Python diretamente

```bash
python setup.py build
```

O executável será criado em: `build\exe.win-amd64-3.x\TodoList.exe`

## Build no Linux/Mac

Execute o script shell:

```bash
chmod +x build.sh
./build.sh
```

Ou use Python diretamente:

```bash
python setup.py build
```

O executável será criado em: `build/exe.linux-x86_64-3.x/TodoList` (Linux) ou `build/exe.macosx-10.x-x86_64/TodoList` (Mac)

## Estrutura do Build

Após o build, você terá:

```
build/
└── exe.win-amd64-3.x/  (ou equivalente no seu SO)
    ├── TodoList.exe    (ou TodoList no Linux/Mac)
    ├── lib/            (bibliotecas Python)
    ├── python3x.dll    (Windows)
    └── ...             (outros arquivos necessários)
```

## Distribuição

Para distribuir o aplicativo:

1. **Windows**: Copie toda a pasta `build\exe.win-amd64-3.x\` para o computador destino
2. **Linux/Mac**: Copie toda a pasta `build/exe.linux-x86_64-3.x/` (ou equivalente)

**Importante**: 
- O usuário não precisa ter Python instalado
- Todos os arquivos na pasta do build são necessários
- O banco de dados `tasks.db` será criado automaticamente na primeira execução

## Personalização

### Alterar o nome do executável

Edite `setup.py` e modifique o campo `target_name`:

```python
target_name="MeuTodoList.exe",  # Windows
target_name="MeuTodoList",      # Linux/Mac
```

### Adicionar um ícone

1. Crie ou obtenha um arquivo `.ico` (Windows) ou `.png` (Linux/Mac)
2. Coloque-o na raiz do projeto
3. Edite `setup.py`:

```python
icon="icone.ico",  # Caminho para o arquivo de ícone
```

### Executar sem console (Windows)

Para ocultar a janela do console, altere em `setup.py`:

```python
base="Win32GUI",  # Ao invés de None
```

## Solução de Problemas

### Erro: "ModuleNotFoundError"

Se algum módulo não for encontrado durante a execução:

1. Adicione o módulo em `packages` ou `includes` no `setup.py`
2. Execute o build novamente

### Erro: Assets do CustomTkinter não aparecem

O setup.py já inclui automaticamente os assets do CustomTkinter. Se ainda houver problemas:

1. Verifique se o CustomTkinter está instalado corretamente
2. Os assets devem ser copiados automaticamente para `lib/customtkinter/assets/`

### Executável muito grande

Para reduzir o tamanho:

1. Remova pacotes desnecessários da lista `excludes` em `setup.py`
2. Use `optimize=2` (já configurado)
3. Considere usar UPX para compactar (opcional)

## Testando o Executável

Após o build:

1. Navegue até a pasta do build
2. Execute o executável
3. Teste todas as funcionalidades:
   - Adicionar tarefas
   - Editar descrições
   - Marcar como concluída
   - Remover tarefas
   - System tray

## Notas

- O primeiro build pode demorar alguns minutos
- Builds subsequentes são mais rápidos
- O executável inclui todas as dependências necessárias
- O banco de dados SQLite será criado automaticamente na primeira execução
