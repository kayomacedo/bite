# Testes - Todo List App

Esta pasta contém os testes automatizados para a aplicação Todo List.

## 📁 Estrutura

```
tests/
├── __init__.py
├── test_minimize_button.py    # Testes do botão de minimizar
└── README.md                  # Este arquivo
```

## 🧪 Testes Disponíveis

### `test_minimize_button.py`
Testes para verificar se o botão de minimizar funciona corretamente:

- ✅ Verifica se o botão existe
- ✅ Verifica se o botão tem o texto correto ("−")
- ✅ Testa se minimizar esconde o frame expandido
- ✅ Testa se minimizar mostra o frame do ícone
- ✅ Testa se clicar no botão minimiza
- ✅ Testa se a função toggle_expand funciona
- ✅ Testa se minimizar não fecha a aplicação
- ✅ Testa se o command do botão está configurado
- ✅ Testa se minimizar preserva as tarefas
- ✅ Testa múltiplas minimizações/expansões
- ✅ Testa transição completa expandido → ícone
- ✅ Testa se não inicia arrasto ao clicar no botão

## 🚀 Como Executar

### Executar todos os testes:
```bash
python -m unittest discover tests
```

### Executar um arquivo de teste específico:
```bash
python tests/test_minimize_button.py
```

### Executar com mais detalhes:
```bash
python -m unittest discover tests -v
```

## 📊 Resultados Esperados

Todos os testes devem passar (OK) indicando que:
- O botão de minimizar existe e funciona
- O sistema principal é escondido ao minimizar
- O ícone é mostrado ao minimizar
- As tarefas são preservadas
- A aplicação não fecha ao minimizar

## 🔧 Requisitos

- Python 3.x
- customtkinter
- unittest (biblioteca padrão)

## 📝 Adicionar Novos Testes

Para adicionar novos testes:

1. Crie um novo arquivo `test_*.py` na pasta `tests/`
2. Importe `unittest` e os módulos necessários
3. Crie uma classe que herda de `unittest.TestCase`
4. Adicione métodos `test_*` para cada teste
5. Execute com `python -m unittest discover tests`

## ✅ Status dos Testes

- **test_minimize_button.py**: ✅ 12 testes passando
