import argparse
import json
import os
from sharepoint_client import SharePointClient


def parse_args():
    parser = argparse.ArgumentParser(description='SharePoint CLI (Python)')
    subparsers = parser.add_subparsers(dest='command', required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--mode', choices=['user', 'app'], default='user', help='Modo de autenticação: user or app (client credentials)')
    common.add_argument('--site-url', required=True, help='Site URL do SharePoint ex: https://yourtenant.sharepoint.com/sites/yoursite')

    # user creds
    common.add_argument('--username', help='Username (user@domain.com) - usado para --mode user')
    common.add_argument('--password', help='Password - usado para --mode user')

    # app creds
    common.add_argument('--client-id', help='Client Id - usado para --mode app')
    common.add_argument('--client-secret', help='Client Secret - usado para --mode app')
    common.add_argument('--tenant', help='Tenant (ex: contoso.onmicrosoft.com) - opcional, para informações de login')

    # List
    parser_list = subparsers.add_parser('list', parents=[common], help='Listar arquivos no folder/serverRelativePath')
    parser_list.add_argument('--folder', required=True, help='Caminho relativo ao site da pasta (ex: /Shared Documents/folder)')

    # Download
    parser_download = subparsers.add_parser('download', parents=[common], help='Baixar um arquivo')
    parser_download.add_argument('--file', required=True, help='Caminho server relative do arquivo (ex: /sites/yoursite/Shared Documents/folder/file.xlsx)')
    parser_download.add_argument('--dest', required=True, help='Destino local para salvar o arquivo')

    # Upload
    parser_upload = subparsers.add_parser('upload', parents=[common], help='Upload de um arquivo para a pasta alvo')
    parser_upload.add_argument('--file', required=True, help='Arquivo local a enviar')
    parser_upload.add_argument('--target-folder', required=True, help='Caminho server relative da pasta destino (ex: /sites/yoursite/Shared Documents/folder)')

    # mkdir
    parser_mkdir = subparsers.add_parser('mkdir', parents=[common], help='Criar pasta')
    parser_mkdir.add_argument('--target-folder', required=True, help='Caminho server relative da pasta destino (ex: /sites/yoursite/Shared Documents/novapasta)')

    return parser.parse_args()


def load_client_from_args(args):
    if args.mode == 'user' and (not args.username or not args.password):
        raise SystemExit('Para --mode user, forneça --username e --password')
    if args.mode == 'app' and (not args.client_id or not args.client_secret):
        raise SystemExit('Para --mode app, forneça --client-id e --client-secret')

    client = SharePointClient(
        site_url=args.site_url,
        mode=args.mode,
        username=args.username,
        password=args.password,
        client_id=args.client_id,
        client_secret=args.client_secret,
        tenant=args.tenant
    )
    return client


if __name__ == '__main__':
    args = parse_args()
    client = load_client_from_args(args)

    try:
        if args.command == 'list':
            print(f'Conectando a {args.site_url}...')
            files = client.list_files(args.folder)
            print('Arquivos encontrados:')
            for f in files:
                print(f"- {f['name']} ({f['length']} bytes) - {f['serverRelativeUrl']}")

        elif args.command == 'download':
            print('Baixando...')
            client.download_file(args.file, args.dest)
            print(f'Arquivo salvo em: {args.dest}')

        elif args.command == 'upload':
            print('Fazendo upload...')
            res = client.upload_file(args.target_folder, args.file)
            print('Upload feito com sucesso. Detalhes:', res)

        elif args.command == 'mkdir':
            print('Criando pasta...')
            res = client.create_folder(args.target_folder)
            print('Pasta criada com sucesso')

    except Exception as e:
        print('Erro:', e)
        raise
