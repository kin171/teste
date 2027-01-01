import os
import tempfile
from office365.runtime.auth.authentication_context import AuthenticationContext
from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.client_credential import ClientCredential
from office365.runtime.auth.user_credential import UserCredential


class SharePointClient:
    """Pequena camada para operações comuns no SharePoint"""

    def __init__(self, site_url, mode='user', username=None, password=None, client_id=None, client_secret=None, tenant=None):
        self.site_url = site_url
        self.mode = mode
        self.username = username
        self.password = password
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant = tenant
        self.ctx = None

    def connect(self):
        if self.mode == 'user':
            # Autenticação por usuário (username/password). Pode não funcionar em tenants com MFA
            ctx_auth = AuthenticationContext(self.site_url)
            if not ctx_auth.acquire_token_for_user(self.username, self.password):
                raise Exception('Falha na autenticação com username/senha')
            self.ctx = ClientContext(self.site_url, ctx_auth)
        elif self.mode == 'app':
            # App-only com client credentials
            client_cred = ClientCredential(self.client_id, self.client_secret)
            # with_credentials -> cria o contexto com as credenciais
            self.ctx = ClientContext(self.site_url).with_credentials(client_cred)
        else:
            raise ValueError('mode deve ser "user" ou "app"')

    def list_files(self, relative_folder):
        """Listar arquivos em um folder (caminho relativo ao site)
        ex: '/Shared Documents' ou '/sites/yoursite/Shared Documents/folder'
        """
        if not self.ctx:
            self.connect()
        # obter a pasta
        folder = self.ctx.web.get_folder_by_server_relative_url(relative_folder)
        files = folder.files
        self.ctx.load(files)
        self.ctx.execute_query()
        return [{'name': f.properties['Name'], 'serverRelativeUrl': f.properties['ServerRelativeUrl'], 'length': f.properties['Length']} for f in files]

    def download_file(self, server_relative_url, dest_path):
        if not self.ctx:
            self.connect()
        file = self.ctx.web.get_file_by_server_relative_path(server_relative_url)
        # baixa para um temporário na mesma pasta: se falhar, o arquivo existente fica intacto
        dest_dir = os.path.dirname(os.path.abspath(dest_path))
        with tempfile.NamedTemporaryFile(dir=dest_dir, suffix='.part', delete=False) as local_file:
            temp_path = local_file.name
        try:
            with open(temp_path, 'wb') as local_file:
                file.download(local_file).execute_query()
            os.replace(temp_path, dest_path)
        except BaseException:
            os.remove(temp_path)
            raise
        return dest_path

    def upload_file(self, target_folder_relative, local_file_path):
        if not self.ctx:
            self.connect()
        folder = self.ctx.web.get_folder_by_server_relative_url(target_folder_relative)
        with open(local_file_path, 'rb') as content_file:
            content = content_file.read()
        name = os.path.basename(local_file_path)
        uploaded_file = folder.upload_file(name, content).execute_query()
        return uploaded_file

    def create_folder(self, folder_relative):
        if not self.ctx:
            self.connect()
        # Normaliza e separa o caminho: cria a última parte como subpasta do pai
        path = folder_relative.strip('/')
        parts = path.split('/')
        parent_path = '/' + '/'.join(parts[:-1]) if len(parts) > 1 else '/' + parts[0]
        new_folder_name = parts[-1]
        parent_folder = self.ctx.web.get_folder_by_server_relative_url(parent_path)
        parent_folder_folders = parent_folder.folders
        self.ctx.load(parent_folder_folders)
        self.ctx.execute_query()
        new_folder = parent_folder_folders.add(new_folder_name).execute_query()
        return new_folder


if __name__ == '__main__':
    print('Use o script main.py para interagir com o SharePoint.')
