from sharepoint_client import SharePointClient

# EXEMPLO PROGRAMÁTICO - ajustar conforme necessário
SITE_URL = 'https://yourtenant.sharepoint.com/sites/yoursite'
USERNAME = 'user@domain.com'
PASSWORD = 'password'

# Listar arquivos usando credenciais de usuário
client = SharePointClient(site_url=SITE_URL, mode='user', username=USERNAME, password=PASSWORD)
client.connect()
print('Arquivos em /Shared Documents:')
files = client.list_files('/Shared Documents')
for f in files:
    print(f)

# Fazer download de um arquivo
# client.download_file('/sites/yoursite/Shared Documents/folder/file.xlsx', './file.xlsx')
