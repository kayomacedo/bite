# Guia para Publicar no GitHub

Este guia vai te ajudar a criar um repositório público no GitHub e enviar o código do bite.

## Passo 1: Criar o repositório no GitHub

1. Acesse [GitHub.com](https://github.com) e faça login
2. Clique no botão **"+"** no canto superior direito e selecione **"New repository"**
3. Preencha os dados:
   - **Repository name**: `bite` (ou outro nome de sua preferência)
   - **Description**: "Aplicativo desktop flutuante de lista de tarefas desenvolvido em Python"
   - **Visibility**: Selecione **Public** (público)
   - **NÃO** marque "Initialize this repository with a README" (já temos um)
   - **NÃO** adicione .gitignore ou license (já temos)
4. Clique em **"Create repository"**

## Passo 2: Conectar o repositório local ao GitHub

Após criar o repositório, o GitHub vai mostrar instruções. Execute os seguintes comandos no terminal:

```bash
# Adicionar todos os arquivos ao git
git add .

# Fazer o primeiro commit
git commit -m "Initial commit: bite - aplicativo de lista de tarefas"

# Adicionar o repositório remoto (substitua SEU_USUARIO pelo seu usuário do GitHub)
git remote add origin https://github.com/SEU_USUARIO/bite.git

# Enviar para o GitHub
git branch -M main
git push -u origin main
```

**Nota**: Se você ainda não configurou suas credenciais do Git, pode precisar fazer isso primeiro:

```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

## Passo 3: Verificar no GitHub

1. Acesse seu repositório no GitHub: `https://github.com/SEU_USUARIO/bite`
2. Verifique se todos os arquivos foram enviados corretamente
3. O README.md será exibido automaticamente na página principal

## Próximos passos (opcional)

- Adicione uma descrição mais detalhada no repositório
- Configure topics/tags: `python`, `todo-list`, `desktop-app`, `customtkinter`, `sqlite`
- Adicione screenshots do aplicativo na pasta `screenshots/` e referencie no README
- Configure GitHub Actions para testes automáticos (se desejar)

## Comandos úteis para futuras atualizações

```bash
# Ver status dos arquivos
git status

# Adicionar arquivos modificados
git add .

# Fazer commit
git commit -m "Descrição das mudanças"

# Enviar para o GitHub
git push
```

## Solução de problemas

### Erro de autenticação
Se você receber erro de autenticação, pode precisar usar um Personal Access Token:
1. Vá em GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Gere um novo token com permissões de `repo`
3. Use o token como senha ao fazer push

### Arquivo muito grande
Se algum arquivo for muito grande (como o banco de dados), ele pode não ser enviado. Verifique o `.gitignore` para garantir que arquivos grandes estão sendo ignorados.
