# SharePoint Python App

Este é um exemplo de aplicativo Python que se conecta ao SharePoint usando a biblioteca `office365-rest-python-client`.

Funcionalidades:
- Autenticação com username e senha (user credentials)
- Autenticação com client id e client secret (app-only)
- Listar arquivos de uma biblioteca (server relative path)
- Baixar arquivo
- Fazer upload de arquivo
- Criar pasta

Pré-requisitos:
- Python 3.8+
- Pacotes listados em `requirements.txt`
- No caso de autenticação via app (client credentials), registre um app no Azure AD e conceda permissões ao SharePoint (ex: Sites.ReadWrite.All / Files.ReadWrite.All). Gere um `client_id` e `client_secret`.

Como usar:
1. Instale as dependências:

```powershell
python -m pip install -r sharepoint_app/requirements.txt
```

2. Informe a URL do site e as credenciais pelos argumentos da linha de comando (o `main.py` não lê arquivo de configuração).

3. Exemplos de uso:

```powershell
# Listar arquivos
python sharepoint_app/main.py list --mode user --site-url "https://<tenant>.sharepoint.com/sites/<site>" --folder "/sites/<site>/Shared Documents" --username user@domain.com --password "senha"

# Baixar arquivo
python sharepoint_app/main.py download --mode user --site-url "https://..." --file "/sites/<site>/Shared Documents/folder/file.xlsx" --dest "./file.xlsx" --username user@domain.com --password "senha"

# Upload
python sharepoint_app/main.py upload --mode app --site-url "https://..." --target-folder "/sites/<site>/Shared Documents/folder" --file "./localfile.pdf" --client-id "xxx" --client-secret "yyy" --tenant "contoso.onmicrosoft.com"

# Criar pasta
python sharepoint_app/main.py mkdir --mode app --site-url "https://..." --target-folder "/sites/<site>/Shared Documents/newfolder" --client-id "xxx" --client-secret "yyy" --tenant "contoso.onmicrosoft.com"
```

Notas:
- Para autenticação por usuário, dependendo da configuração do tenant o login direto com senha pode não ser permitido (MFA obrigatório). Use app auth (client credentials) neste caso.
- Este projeto é um exemplo minimalista: em produção, armazene segredos de forma segura (Azure Key Vault, variáveis de ambiente, etc.).

