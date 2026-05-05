# Cansei

Aplicação web em Python com Flask para venda de produtos usados, inspirada em plataformas como OLX e Enjoei.

## Funcionalidades

- Cadastro e login de usuários com senha protegida por hash.
- Sessão para manter o usuário logado.
- Feed público com produtos ativos em grade.
- Busca por título ou descrição.
- Filtros por categoria, preço mínimo, preço máximo e condição.
- Cadastro de produtos protegido por login.
- Upload de imagens para a pasta `uploads`.
- Tela de meus anúncios com opção de marcar como vendido ou excluir.
- Banco SQLite com tabelas `usuarios` e `produtos`.

## Requisitos

- Python 3.10 ou superior.

## Instalação

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

No Windows PowerShell:

```powershell
.\\.venv\\Scripts\\Activate.ps1
```

No Linux ou macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Execução

Rode a aplicação:

```bash
python app.py
```

Abra no navegador:

```text
http://127.0.0.1:5000
```

## Banco de dados

O arquivo `cansei.db` é criado automaticamente na primeira execução.

Estrutura criada:

- `usuarios`: `id`, `nome`, `email`, `senha_hash`, `data_cadastro`
- `produtos`: `id`, `id_usuario`, `titulo`, `descricao`, `preco`, `categoria`, `condicao`, `imagem_url`, `data_publicacao`, `status`

## Observações

- As imagens enviadas são salvas automaticamente na pasta `uploads`.
- A chave secreta em `app.py` é simples para facilitar testes locais. Em produção, troque `aplicativo.secret_key` por um valor seguro vindo de variável de ambiente.
- O limite de upload está configurado para 6 MB por imagem.
