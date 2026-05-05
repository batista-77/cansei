from datetime import datetime
from functools import wraps
from pathlib import Path
from uuid import uuid4
import sqlite3

from flask import Flask as AplicacaoFlask
from flask import flash as mostrar_mensagem
from flask import redirect as redirecionar
from flask import render_template_string as renderizar_modelo
from flask import request as requisicao
from flask import send_from_directory as enviar_da_pasta
from flask import session as sessao
from flask import url_for as url_para
from werkzeug.security import check_password_hash as conferir_hash_senha
from werkzeug.security import generate_password_hash as gerar_hash_senha
from werkzeug.utils import secure_filename as nome_seguro


# Caminhos e listas fixas usadas pela aplicação.
DIRETORIO_BASE = Path(__file__).resolve().parent
CAMINHO_BANCO = DIRETORIO_BASE / "cansei.db"
PASTA_UPLOADS = DIRETORIO_BASE / "uploads"
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "gif", "webp"}
CATEGORIAS = ["Eletrônicos", "Roupas", "Móveis", "Livros", "Outros"]
CONDICOES = [("novo", "Novo"), ("semi-novo", "Semi-novo"), ("usado", "Usado")]

aplicativo = AplicacaoFlask(__name__)
aplicativo.secret_key = "troque-esta-chave-em-producao"
aplicativo.config["UPLOAD_FOLDER"] = str(PASTA_UPLOADS)
aplicativo.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024


# Os modelos ficam no próprio arquivo para facilitar a entrega e execução do projeto.
MODELO_BASE = """
<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ titulo }} | Cansei</title>
    <style>
        :root {
            --fundo: #F5F5F5;
            --cartao: #FFFFFF;
            --acao: #FF8C42;
            --acao-escura: #e77428;
            --confianca: #4A90E2;
            --sucesso: #2ECC71;
            --perigo: #E74C3C;
            --texto: #263142;
            --texto-suave: #6C7686;
            --borda: #E4E8EF;
            --sombra: 0 18px 45px rgba(38, 49, 66, 0.10);
            --raio: 22px;
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            color: var(--texto);
            background:
                radial-gradient(circle at top left, rgba(255, 140, 66, 0.18), transparent 32rem),
                radial-gradient(circle at top right, rgba(74, 144, 226, 0.18), transparent 28rem),
                var(--fundo);
            font-family: "Trebuchet MS", "Segoe UI", sans-serif;
        }

        a {
            color: inherit;
            text-decoration: none;
        }

        img {
            max-width: 100%;
            display: block;
        }

        .topo {
            position: sticky;
            top: 0;
            z-index: 10;
            backdrop-filter: blur(18px);
            background: rgba(255, 255, 255, 0.84);
            border-bottom: 1px solid rgba(228, 232, 239, 0.85);
        }

        .barra-topo {
            width: min(1180px, calc(100% - 32px));
            margin: 0 auto;
            padding: 16px 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
        }

        .marca {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(1.8rem, 4vw, 2.5rem);
            font-weight: 800;
            letter-spacing: -0.06em;
        }

        .marca-simbolo {
            width: 38px;
            height: 38px;
            border-radius: 16px;
            display: grid;
            place-items: center;
            color: #ffffff;
            background: linear-gradient(135deg, var(--acao), var(--confianca));
            box-shadow: 0 12px 30px rgba(255, 140, 66, 0.35);
            font-family: "Trebuchet MS", sans-serif;
            font-size: 1.2rem;
            letter-spacing: 0;
        }

        .menu {
            display: flex;
            align-items: center;
            justify-content: flex-end;
            flex-wrap: wrap;
            gap: 10px;
        }

        .usuario-topo {
            color: var(--texto-suave);
            font-size: 0.95rem;
            margin-right: 4px;
        }

        .conteudo {
            width: min(1180px, calc(100% - 32px));
            margin: 0 auto;
            padding: 34px 0 54px;
        }

        .hero {
            border-radius: calc(var(--raio) + 10px);
            padding: clamp(26px, 5vw, 52px);
            color: #ffffff;
            background:
                linear-gradient(135deg, rgba(38, 49, 66, 0.86), rgba(74, 144, 226, 0.78)),
                linear-gradient(45deg, var(--acao), var(--confianca));
            box-shadow: var(--sombra);
            margin-bottom: 24px;
            overflow: hidden;
            position: relative;
        }

        .hero::after {
            content: "";
            position: absolute;
            width: 240px;
            height: 240px;
            right: -70px;
            bottom: -90px;
            border-radius: 46% 54% 67% 33%;
            background: rgba(255, 255, 255, 0.16);
        }

        .hero h1 {
            position: relative;
            margin: 0 0 10px;
            max-width: 720px;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(2.3rem, 7vw, 4.8rem);
            line-height: 0.96;
            letter-spacing: -0.08em;
        }

        .hero p {
            position: relative;
            margin: 0;
            max-width: 680px;
            color: rgba(255, 255, 255, 0.86);
            font-size: clamp(1rem, 2vw, 1.2rem);
            line-height: 1.6;
        }

        .mensagens {
            display: grid;
            gap: 10px;
            margin-bottom: 18px;
        }

        .mensagem {
            border-radius: 16px;
            padding: 13px 16px;
            background: #ffffff;
            border: 1px solid var(--borda);
            box-shadow: 0 10px 26px rgba(38, 49, 66, 0.07);
        }

        .mensagem.sucesso {
            border-color: rgba(46, 204, 113, 0.42);
            color: #187b43;
        }

        .mensagem.erro {
            border-color: rgba(231, 76, 60, 0.36);
            color: #a93226;
        }

        .mensagem.alerta {
            border-color: rgba(255, 140, 66, 0.38);
            color: #a85a1d;
        }

        .botao,
        button {
            min-height: 42px;
            border: 0;
            border-radius: 999px;
            padding: 11px 18px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            color: #ffffff;
            background: var(--acao);
            font-weight: 800;
            cursor: pointer;
            transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
            box-shadow: 0 10px 20px rgba(255, 140, 66, 0.24);
            font-family: inherit;
            font-size: 0.95rem;
        }

        .botao:hover,
        button:hover {
            transform: translateY(-1px);
            background: var(--acao-escura);
            box-shadow: 0 14px 26px rgba(255, 140, 66, 0.30);
        }

        .botao.secundario {
            background: #ffffff;
            color: var(--confianca);
            border: 1px solid rgba(74, 144, 226, 0.28);
            box-shadow: none;
        }

        .botao.secundario:hover {
            background: rgba(74, 144, 226, 0.08);
        }

        .botao.sucesso {
            background: var(--sucesso);
            box-shadow: 0 10px 20px rgba(46, 204, 113, 0.24);
        }

        .botao.perigo,
        button.perigo {
            background: var(--perigo);
            box-shadow: 0 10px 20px rgba(231, 76, 60, 0.22);
        }

        .cartao {
            background: var(--cartao);
            border: 1px solid rgba(228, 232, 239, 0.86);
            border-radius: var(--raio);
            box-shadow: var(--sombra);
        }

        .cartao-formulario {
            width: min(560px, 100%);
            margin: 0 auto;
            padding: clamp(22px, 4vw, 34px);
        }

        .cartao-formulario h1,
        .secao-titulo {
            margin: 0 0 18px;
            font-family: Georgia, "Times New Roman", serif;
            font-size: clamp(2rem, 5vw, 3rem);
            letter-spacing: -0.06em;
        }

        .descricao-secao {
            margin: -8px 0 22px;
            color: var(--texto-suave);
            line-height: 1.55;
        }

        .campo {
            display: grid;
            gap: 8px;
            margin-bottom: 16px;
        }

        label {
            font-weight: 800;
            color: #344054;
        }

        input,
        textarea,
        select {
            width: 100%;
            min-height: 46px;
            border: 1px solid var(--borda);
            border-radius: 15px;
            padding: 12px 14px;
            outline: none;
            color: var(--texto);
            background: #ffffff;
            font: inherit;
            transition: border 0.16s ease, box-shadow 0.16s ease;
        }

        textarea {
            min-height: 130px;
            resize: vertical;
        }

        input:focus,
        textarea:focus,
        select:focus {
            border-color: rgba(74, 144, 226, 0.72);
            box-shadow: 0 0 0 4px rgba(74, 144, 226, 0.12);
        }

        .apoio-formulario {
            margin-top: 18px;
            color: var(--texto-suave);
            text-align: center;
        }

        .apoio-formulario a {
            color: var(--confianca);
            font-weight: 800;
        }

        .layout-feed {
            display: grid;
            grid-template-columns: 280px 1fr;
            gap: 22px;
            align-items: start;
        }

        .filtros {
            padding: 20px;
            position: sticky;
            top: 94px;
        }

        .filtros h2 {
            margin: 0 0 16px;
            font-size: 1.2rem;
        }

        .busca {
            margin-bottom: 18px;
            padding: 16px;
            display: grid;
            grid-template-columns: 1fr auto;
            gap: 12px;
            align-items: end;
        }

        .busca .campo {
            margin: 0;
        }

        .grade-produtos {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
            gap: 18px;
        }

        .produto {
            overflow: hidden;
            display: flex;
            min-height: 100%;
            flex-direction: column;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }

        .produto:hover {
            transform: translateY(-3px);
            box-shadow: 0 22px 48px rgba(38, 49, 66, 0.14);
        }

        .produto-imagem {
            width: 100%;
            aspect-ratio: 4 / 3;
            object-fit: cover;
            background: linear-gradient(135deg, rgba(255, 140, 66, 0.14), rgba(74, 144, 226, 0.14));
        }

        .produto-corpo {
            padding: 16px;
            display: grid;
            gap: 9px;
            flex: 1;
        }

        .produto h3 {
            margin: 0;
            font-size: 1.02rem;
            line-height: 1.35;
        }

        .preco {
            color: #19713f;
            font-size: 1.35rem;
            font-weight: 900;
        }

        .etiquetas {
            display: flex;
            flex-wrap: wrap;
            gap: 7px;
        }

        .etiqueta {
            border-radius: 999px;
            padding: 6px 9px;
            color: var(--texto-suave);
            background: rgba(74, 144, 226, 0.10);
            font-size: 0.82rem;
            font-weight: 800;
        }

        .vazio {
            padding: 34px;
            text-align: center;
            color: var(--texto-suave);
        }

        .vazio strong {
            display: block;
            color: var(--texto);
            font-family: Georgia, "Times New Roman", serif;
            font-size: 2rem;
            letter-spacing: -0.05em;
            margin-bottom: 8px;
        }

        .lista-anuncios {
            display: grid;
            gap: 14px;
        }

        .anuncio {
            padding: 14px;
            display: grid;
            grid-template-columns: 120px 1fr auto;
            gap: 16px;
            align-items: center;
        }

        .anuncio img {
            width: 120px;
            height: 92px;
            object-fit: cover;
            border-radius: 16px;
        }

        .anuncio h2 {
            margin: 0 0 7px;
            font-size: 1.2rem;
        }

        .anuncio p {
            margin: 0;
            color: var(--texto-suave);
        }

        .status {
            display: inline-flex;
            width: max-content;
            border-radius: 999px;
            padding: 6px 10px;
            font-size: 0.82rem;
            font-weight: 900;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .status.ativo {
            color: #176a3b;
            background: rgba(46, 204, 113, 0.14);
        }

        .status.vendido {
            color: #9a5a17;
            background: rgba(255, 140, 66, 0.18);
        }

        .acoes-anuncio {
            display: flex;
            justify-content: flex-end;
            flex-wrap: wrap;
            gap: 8px;
        }

        .linha-dupla {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px;
        }

        @media (max-width: 820px) {
            .barra-topo {
                align-items: flex-start;
                flex-direction: column;
            }

            .menu {
                width: 100%;
                justify-content: flex-start;
            }

            .layout-feed {
                grid-template-columns: 1fr;
            }

            .filtros {
                position: static;
            }

            .busca {
                grid-template-columns: 1fr;
            }

            .anuncio {
                grid-template-columns: 86px 1fr;
            }

            .anuncio img {
                width: 86px;
                height: 76px;
            }

            .acoes-anuncio {
                grid-column: 1 / -1;
                justify-content: flex-start;
            }
        }

        @media (max-width: 560px) {
            .conteudo,
            .barra-topo {
                width: min(100% - 22px, 1180px);
            }

            .hero {
                padding: 28px 22px;
            }

            .linha-dupla {
                grid-template-columns: 1fr;
            }

            .grade-produtos {
                grid-template-columns: 1fr;
            }

            .botao,
            button {
                width: 100%;
            }

            .menu .botao {
                width: auto;
            }
        }
    </style>
</head>
<body>
    <header class="topo">
        <div class="barra-topo">
            <a class="marca" href="{{ url_para('tela_principal') }}" aria-label="Página inicial do Cansei">
                <span class="marca-simbolo">C</span>
                <span>Cansei</span>
            </a>
            <nav class="menu" aria-label="Menu principal">
                {% if usuario_logado %}
                    <span class="usuario-topo">Olá, {{ usuario_logado['nome'] }}</span>
                    <a class="botao" href="{{ url_para('tela_novo_produto') }}">Publicar</a>
                    <a class="botao secundario" href="{{ url_para('tela_meus_anuncios') }}">Meus anúncios</a>
                    <a class="botao secundario" href="{{ url_para('sair') }}">Sair</a>
                {% else %}
                    <a class="botao secundario" href="{{ url_para('tela_login') }}">Entrar</a>
                    <a class="botao" href="{{ url_para('tela_cadastro_usuario') }}">Cadastrar-se</a>
                {% endif %}
            </nav>
        </div>
    </header>

    <main class="conteudo">
        {% if mensagens %}
            <section class="mensagens" aria-label="Mensagens do sistema">
                {% for categoria, mensagem in mensagens %}
                    <div class="mensagem {{ categoria }}">{{ mensagem }}</div>
                {% endfor %}
            </section>
        {% endif %}

        {{ conteudo|safe }}
    </main>
</body>
</html>
"""


MODELO_FEED = """
<section class="hero">
    <h1>Desapegou? No Cansei vira oportunidade.</h1>
    <p>Compre e venda produtos usados com uma experiência leve, segura e direta. Garimpos bons, preços honestos e anúncios pertinho de você.</p>
</section>

<form class="busca cartao" method="get" action="{{ url_para('tela_principal') }}">
    <div class="campo">
        <label for="busca">Buscar por título ou descrição</label>
        <input id="busca" name="busca" type="search" placeholder="Ex.: bicicleta, jaqueta, mesa..." value="{{ filtros.busca }}">
    </div>
    <button type="submit">Buscar</button>
</form>

<section class="layout-feed">
    <aside class="filtros cartao">
        <h2>Filtros</h2>
        <form method="get" action="{{ url_para('tela_principal') }}">
            <input type="hidden" name="busca" value="{{ filtros.busca }}">

            <div class="campo">
                <label for="categoria">Categoria</label>
                <select id="categoria" name="categoria">
                    <option value="">Todas</option>
                    {% for categoria in categorias %}
                        <option value="{{ categoria }}" {% if filtros.categoria == categoria %}selected{% endif %}>{{ categoria }}</option>
                    {% endfor %}
                </select>
            </div>

            <div class="linha-dupla">
                <div class="campo">
                    <label for="preco_minimo">Preço mínimo</label>
                    <input id="preco_minimo" name="preco_minimo" type="number" step="0.01" min="0" value="{{ filtros.preco_minimo }}">
                </div>
                <div class="campo">
                    <label for="preco_maximo">Preço máximo</label>
                    <input id="preco_maximo" name="preco_maximo" type="number" step="0.01" min="0" value="{{ filtros.preco_maximo }}">
                </div>
            </div>

            <div class="campo">
                <label for="condicao">Condição</label>
                <select id="condicao" name="condicao">
                    <option value="">Todas</option>
                    {% for valor, rotulo in condicoes %}
                        <option value="{{ valor }}" {% if filtros.condicao == valor %}selected{% endif %}>{{ rotulo }}</option>
                    {% endfor %}
                </select>
            </div>

            <button type="submit">Aplicar filtros</button>
            <a class="botao secundario" style="margin-top: 10px;" href="{{ url_para('tela_principal') }}">Limpar</a>
        </form>
    </aside>

    <div>
        {% if produtos %}
            <div class="grade-produtos">
                {% for produto in produtos %}
                    <article class="produto cartao">
                        <img class="produto-imagem" src="{{ produto['imagem_url'] }}" alt="Imagem do produto {{ produto['titulo'] }}">
                        <div class="produto-corpo">
                            <h3>{{ produto['titulo'] }}</h3>
                            <div class="preco">{{ produto['preco'] | moeda }}</div>
                            <div class="etiquetas">
                                <span class="etiqueta">{{ produto['categoria'] }}</span>
                                <span class="etiqueta">{{ produto['condicao'] | rotulo_condicao }}</span>
                            </div>
                        </div>
                    </article>
                {% endfor %}
            </div>
        {% else %}
            <div class="vazio cartao">
                <strong>Nenhum produto encontrado</strong>
                Ajuste os filtros ou seja a primeira pessoa a publicar um anúncio nessa vitrine.
            </div>
        {% endif %}
    </div>
</section>
"""


MODELO_LOGIN = """
<section class="cartao cartao-formulario">
    <h1>Entrar</h1>
    <p class="descricao-secao">Acesse sua conta para publicar anúncios e acompanhar seus desapegos.</p>

    <form method="post">
        <div class="campo">
            <label for="email">Email</label>
            <input id="email" name="email" type="email" required autocomplete="email" value="{{ formulario.get('email', '') }}">
        </div>

        <div class="campo">
            <label for="senha">Senha</label>
            <input id="senha" name="senha" type="password" required autocomplete="current-password">
        </div>

        <button type="submit">Entrar</button>
    </form>

    <p class="apoio-formulario">
        Ainda não tem conta?
        <a href="{{ url_para('tela_cadastro_usuario') }}">Cadastrar-se</a>
    </p>
</section>
"""


MODELO_CADASTRO_USUARIO = """
<section class="cartao cartao-formulario">
    <h1>Criar conta</h1>
    <p class="descricao-secao">Seu cadastro fica pronto em poucos segundos para comprar, vender e desapegar com confiança.</p>

    <form method="post">
        <div class="campo">
            <label for="nome">Nome</label>
            <input id="nome" name="nome" type="text" required autocomplete="name" value="{{ formulario.get('nome', '') }}">
        </div>

        <div class="campo">
            <label for="email">Email</label>
            <input id="email" name="email" type="email" required autocomplete="email" value="{{ formulario.get('email', '') }}">
        </div>

        <div class="linha-dupla">
            <div class="campo">
                <label for="senha">Senha</label>
                <input id="senha" name="senha" type="password" required autocomplete="new-password">
            </div>

            <div class="campo">
                <label for="confirmar_senha">Confirmar senha</label>
                <input id="confirmar_senha" name="confirmar_senha" type="password" required autocomplete="new-password">
            </div>
        </div>

        <button type="submit">Cadastrar-se</button>
    </form>

    <p class="apoio-formulario">
        Já tem uma conta?
        <a href="{{ url_para('tela_login') }}">Entrar</a>
    </p>
</section>
"""


MODELO_NOVO_PRODUTO = """
<section class="cartao cartao-formulario">
    <h1>Publicar anúncio</h1>
    <p class="descricao-secao">Capriche no título, escolha uma boa foto e deixe claro o estado do produto.</p>

    <form method="post" enctype="multipart/form-data">
        <div class="campo">
            <label for="titulo">Título</label>
            <input id="titulo" name="titulo" type="text" required maxlength="120" value="{{ formulario.get('titulo', '') }}">
        </div>

        <div class="campo">
            <label for="descricao">Descrição</label>
            <textarea id="descricao" name="descricao" required>{{ formulario.get('descricao', '') }}</textarea>
        </div>

        <div class="linha-dupla">
            <div class="campo">
                <label for="preco">Preço</label>
                <input id="preco" name="preco" type="number" min="0" step="0.01" required value="{{ formulario.get('preco', '') }}">
            </div>

            <div class="campo">
                <label for="categoria">Categoria</label>
                <select id="categoria" name="categoria" required>
                    <option value="">Selecione</option>
                    {% for categoria in categorias %}
                        <option value="{{ categoria }}" {% if formulario.get('categoria', '') == categoria %}selected{% endif %}>{{ categoria }}</option>
                    {% endfor %}
                </select>
            </div>
        </div>

        <div class="linha-dupla">
            <div class="campo">
                <label for="condicao">Condição</label>
                <select id="condicao" name="condicao" required>
                    <option value="">Selecione</option>
                    {% for valor, rotulo in condicoes %}
                        <option value="{{ valor }}" {% if formulario.get('condicao', '') == valor %}selected{% endif %}>{{ rotulo }}</option>
                    {% endfor %}
                </select>
            </div>

            <div class="campo">
                <label for="imagem">Imagem do produto</label>
                <input id="imagem" name="imagem" type="file" accept=".png,.jpg,.jpeg,.gif,.webp" required>
            </div>
        </div>

        <button class="sucesso" type="submit">Publicar Anúncio</button>
    </form>
</section>
"""


MODELO_MEUS_ANUNCIOS = """
<section>
    <h1 class="secao-titulo">Meus anúncios</h1>
    <p class="descricao-secao">Aqui ficam seus produtos publicados. Você pode marcar como vendido ou remover anúncios quando precisar.</p>

    {% if produtos %}
        <div class="lista-anuncios">
            {% for produto in produtos %}
                <article class="anuncio cartao">
                    <img src="{{ produto['imagem_url'] }}" alt="Imagem do produto {{ produto['titulo'] }}">
                    <div>
                        <h2>{{ produto['titulo'] }}</h2>
                        <p>{{ produto['preco'] | moeda }} · {{ produto['categoria'] }} · {{ produto['condicao'] | rotulo_condicao }}</p>
                        <span class="status {{ produto['status'] }}">{{ produto['status'] }}</span>
                    </div>
                    <div class="acoes-anuncio">
                        {% if produto['status'] == 'ativo' %}
                            <form method="post" action="{{ url_para('marcar_produto_vendido', id_produto=produto['id']) }}">
                                <button class="sucesso" type="submit">Marcar vendido</button>
                            </form>
                        {% endif %}
                        <form method="post" action="{{ url_para('excluir_produto', id_produto=produto['id']) }}" onsubmit="return confirm('Excluir este anúncio?');">
                            <button class="perigo" type="submit">Excluir</button>
                        </form>
                    </div>
                </article>
            {% endfor %}
        </div>
    {% else %}
        <div class="vazio cartao">
            <strong>Você ainda não publicou anúncios</strong>
            Quando quiser desapegar de algo, o botão Publicar está te esperando.
        </div>
    {% endif %}
</section>
"""


def conectar_banco():
    # Cada operação abre uma conexão curta para evitar travamentos no SQLite.
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_banco():
    # As tabelas seguem exatamente os campos solicitados nos requisitos.
    conexao = conectar_banco()
    try:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                data_cadastro TEXT NOT NULL
            )
            """
        )
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                preco REAL NOT NULL,
                categoria TEXT NOT NULL,
                condicao TEXT NOT NULL,
                imagem_url TEXT NOT NULL,
                data_publicacao TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'ativo',
                FOREIGN KEY (id_usuario) REFERENCES usuarios (id)
            )
            """
        )
        conexao.commit()
    finally:
        conexao.close()


def preparar_ambiente():
    # O banco e a pasta de imagens são criados automaticamente ao iniciar.
    PASTA_UPLOADS.mkdir(exist_ok=True)
    criar_banco()


def agora_formatado():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def obter_registro(consulta, parametros=()):
    conexao = conectar_banco()
    try:
        return conexao.execute(consulta, parametros).fetchone()
    finally:
        conexao.close()


def obter_registros(consulta, parametros=()):
    conexao = conectar_banco()
    try:
        return conexao.execute(consulta, parametros).fetchall()
    finally:
        conexao.close()


def executar_escrita(consulta, parametros=()):
    conexao = conectar_banco()
    try:
        cursor = conexao.execute(consulta, parametros)
        conexao.commit()
        return cursor.lastrowid
    finally:
        conexao.close()


def usuario_atual():
    id_usuario = sessao.get("id_usuario")
    if not id_usuario:
        return None
    return obter_registro("SELECT id, nome, email, data_cadastro FROM usuarios WHERE id = ?", (id_usuario,))


def login_obrigatorio(funcao):
    # Decorador simples para proteger páginas que exigem usuário logado.
    @wraps(funcao)
    def rota_protegida(*argumentos, **opcoes):
        if not sessao.get("id_usuario"):
            mostrar_mensagem("Faça login para acessar essa área.", "alerta")
            return redirecionar(url_para("tela_login", proxima=requisicao.path))
        return funcao(*argumentos, **opcoes)

    return rota_protegida


def renderizar_pagina(titulo, modelo_conteudo, **contexto):
    # Centraliza o layout para todas as telas manterem a mesma identidade visual.
    mensagens = list(sessao.pop("_flashes", []))
    contexto_padrao = {
        "categorias": CATEGORIAS,
        "condicoes": CONDICOES,
        "url_para": url_para,
    }
    contexto_padrao.update(contexto)
    conteudo = renderizar_modelo(modelo_conteudo, **contexto_padrao)
    return renderizar_modelo(
        MODELO_BASE,
        titulo=titulo,
        conteudo=conteudo,
        mensagens=mensagens,
        usuario_logado=usuario_atual(),
        url_para=url_para,
    )


def email_ja_cadastrado(email):
    usuario = obter_registro("SELECT id FROM usuarios WHERE lower(email) = lower(?)", (email,))
    return usuario is not None


def extensao_permitida(nome_arquivo):
    return "." in nome_arquivo and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


def salvar_imagem(arquivo):
    # O nome único evita conflito quando usuários enviam arquivos com nomes iguais.
    if not arquivo or not arquivo.filename:
        return None, "Envie uma imagem do produto."

    if not extensao_permitida(arquivo.filename):
        return None, "Use uma imagem nos formatos PNG, JPG, JPEG, GIF ou WEBP."

    nome_original = nome_seguro(arquivo.filename)
    nome_unico = f"{uuid4().hex}_{nome_original}"
    caminho_destino = PASTA_UPLOADS / nome_unico
    arquivo.save(caminho_destino)
    return f"/uploads/{nome_unico}", None


def apagar_imagem(imagem_url):
    if not imagem_url:
        return

    nome_arquivo = Path(imagem_url).name
    caminho_imagem = PASTA_UPLOADS / nome_arquivo
    if caminho_imagem.exists() and caminho_imagem.is_file():
        caminho_imagem.unlink()


def converter_preco(valor):
    try:
        preco = float(str(valor).replace(",", "."))
    except ValueError:
        return None

    if preco < 0:
        return None
    return round(preco, 2)


def filtros_do_feed():
    return {
        "busca": requisicao.args.get("busca", "").strip(),
        "categoria": requisicao.args.get("categoria", "").strip(),
        "preco_minimo": requisicao.args.get("preco_minimo", "").strip(),
        "preco_maximo": requisicao.args.get("preco_maximo", "").strip(),
        "condicao": requisicao.args.get("condicao", "").strip(),
    }


def buscar_produtos_ativos(filtros):
    # A consulta é montada aos poucos para aplicar apenas os filtros preenchidos.
    consulta = "SELECT * FROM produtos WHERE status = 'ativo'"
    parametros = []

    if filtros["busca"]:
        consulta += " AND (lower(titulo) LIKE lower(?) OR lower(descricao) LIKE lower(?))"
        termo_busca = f"%{filtros['busca']}%"
        parametros.extend([termo_busca, termo_busca])

    if filtros["categoria"] in CATEGORIAS:
        consulta += " AND categoria = ?"
        parametros.append(filtros["categoria"])

    if filtros["condicao"] in [valor for valor, _rotulo in CONDICOES]:
        consulta += " AND condicao = ?"
        parametros.append(filtros["condicao"])

    preco_minimo = converter_preco(filtros["preco_minimo"]) if filtros["preco_minimo"] else None
    preco_maximo = converter_preco(filtros["preco_maximo"]) if filtros["preco_maximo"] else None

    if preco_minimo is not None:
        consulta += " AND preco >= ?"
        parametros.append(preco_minimo)

    if preco_maximo is not None:
        consulta += " AND preco <= ?"
        parametros.append(preco_maximo)

    consulta += " ORDER BY datetime(data_publicacao) DESC"
    return obter_registros(consulta, parametros)


def validar_cadastro_usuario(nome, email, senha, confirmar_senha):
    if not nome or not email or not senha or not confirmar_senha:
        return "Preencha todos os campos."

    if "@" not in email or "." not in email:
        return "Informe um email válido."

    if senha != confirmar_senha:
        return "As senhas precisam ser iguais."

    if len(senha) < 6:
        return "A senha deve ter pelo menos 6 caracteres."

    if email_ja_cadastrado(email):
        return "Este email já está cadastrado."

    return None


def validar_produto(titulo, descricao, preco, categoria, condicao):
    if not titulo or not descricao or preco is None or not categoria or not condicao:
        return "Preencha todos os campos obrigatórios."

    if categoria not in CATEGORIAS:
        return "Escolha uma categoria válida."

    if condicao not in [valor for valor, _rotulo in CONDICOES]:
        return "Escolha uma condição válida."

    return None


@aplicativo.template_filter("moeda")
def formatar_moeda(valor):
    valor_formatado = f"R$ {float(valor):,.2f}"
    return valor_formatado.replace(",", "X").replace(".", ",").replace("X", ".")


@aplicativo.template_filter("rotulo_condicao")
def formatar_condicao(valor):
    mapa_condicoes = dict(CONDICOES)
    return mapa_condicoes.get(valor, valor)


@aplicativo.route("/uploads/<nome_arquivo>")
def servir_upload(nome_arquivo):
    return enviar_da_pasta(PASTA_UPLOADS, nome_arquivo)


@aplicativo.route("/")
def tela_principal():
    filtros = filtros_do_feed()
    produtos = buscar_produtos_ativos(filtros)
    return renderizar_pagina("Produtos usados", MODELO_FEED, produtos=produtos, filtros=filtros)


@aplicativo.route("/login", methods=["GET", "POST"])
def tela_login():
    if sessao.get("id_usuario"):
        return redirecionar(url_para("tela_principal"))

    if requisicao.method == "POST":
        email = requisicao.form.get("email", "").strip().lower()
        senha = requisicao.form.get("senha", "")
        usuario = obter_registro("SELECT * FROM usuarios WHERE lower(email) = lower(?)", (email,))

        if usuario and conferir_hash_senha(usuario["senha_hash"], senha):
            sessao.clear()
            sessao["id_usuario"] = usuario["id"]
            sessao["nome_usuario"] = usuario["nome"]
            mostrar_mensagem("Login realizado com sucesso.", "sucesso")

            proxima_pagina = requisicao.args.get("proxima") or url_para("tela_principal")
            if not proxima_pagina.startswith("/"):
                proxima_pagina = url_para("tela_principal")
            return redirecionar(proxima_pagina)

        mostrar_mensagem("Email ou senha inválidos.", "erro")

    return renderizar_pagina("Entrar", MODELO_LOGIN, formulario=requisicao.form)


@aplicativo.route("/cadastro", methods=["GET", "POST"])
def tela_cadastro_usuario():
    if sessao.get("id_usuario"):
        return redirecionar(url_para("tela_principal"))

    if requisicao.method == "POST":
        nome = requisicao.form.get("nome", "").strip()
        email = requisicao.form.get("email", "").strip().lower()
        senha = requisicao.form.get("senha", "")
        confirmar_senha = requisicao.form.get("confirmar_senha", "")

        erro = validar_cadastro_usuario(nome, email, senha, confirmar_senha)
        if erro:
            mostrar_mensagem(erro, "erro")
        else:
            executar_escrita(
                """
                INSERT INTO usuarios (nome, email, senha_hash, data_cadastro)
                VALUES (?, ?, ?, ?)
                """,
                (nome, email, gerar_hash_senha(senha), agora_formatado()),
            )
            mostrar_mensagem("Conta criada com sucesso. Agora é só entrar.", "sucesso")
            return redirecionar(url_para("tela_login"))

    return renderizar_pagina("Criar conta", MODELO_CADASTRO_USUARIO, formulario=requisicao.form)


@aplicativo.route("/sair")
def sair():
    sessao.clear()
    mostrar_mensagem("Você saiu da sua conta.", "sucesso")
    return redirecionar(url_para("tela_principal"))


@aplicativo.route("/produto/novo", methods=["GET", "POST"])
@login_obrigatorio
def tela_novo_produto():
    if requisicao.method == "POST":
        titulo = requisicao.form.get("titulo", "").strip()
        descricao = requisicao.form.get("descricao", "").strip()
        preco = converter_preco(requisicao.form.get("preco", ""))
        categoria = requisicao.form.get("categoria", "").strip()
        condicao = requisicao.form.get("condicao", "").strip()

        erro = validar_produto(titulo, descricao, preco, categoria, condicao)
        if erro:
            mostrar_mensagem(erro, "erro")
            return renderizar_pagina("Publicar anúncio", MODELO_NOVO_PRODUTO, formulario=requisicao.form)

        imagem_url, erro_imagem = salvar_imagem(requisicao.files.get("imagem"))
        if erro_imagem:
            mostrar_mensagem(erro_imagem, "erro")
            return renderizar_pagina("Publicar anúncio", MODELO_NOVO_PRODUTO, formulario=requisicao.form)

        executar_escrita(
            """
            INSERT INTO produtos (
                id_usuario, titulo, descricao, preco, categoria, condicao,
                imagem_url, data_publicacao, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'ativo')
            """,
            (
                sessao["id_usuario"],
                titulo,
                descricao,
                preco,
                categoria,
                condicao,
                imagem_url,
                agora_formatado(),
            ),
        )
        mostrar_mensagem("Anúncio publicado com sucesso.", "sucesso")
        return redirecionar(url_para("tela_meus_anuncios"))

    return renderizar_pagina("Publicar anúncio", MODELO_NOVO_PRODUTO, formulario={})


@aplicativo.route("/meus-anuncios")
@login_obrigatorio
def tela_meus_anuncios():
    produtos = obter_registros(
        """
        SELECT * FROM produtos
        WHERE id_usuario = ?
        ORDER BY datetime(data_publicacao) DESC
        """,
        (sessao["id_usuario"],),
    )
    return renderizar_pagina("Meus anúncios", MODELO_MEUS_ANUNCIOS, produtos=produtos)


@aplicativo.route("/produto/<int:id_produto>/vendido", methods=["POST"])
@login_obrigatorio
def marcar_produto_vendido(id_produto):
    produto = obter_registro(
        "SELECT id FROM produtos WHERE id = ? AND id_usuario = ?",
        (id_produto, sessao["id_usuario"]),
    )
    if not produto:
        mostrar_mensagem("Anúncio não encontrado.", "erro")
        return redirecionar(url_para("tela_meus_anuncios"))

    executar_escrita(
        "UPDATE produtos SET status = 'vendido' WHERE id = ? AND id_usuario = ?",
        (id_produto, sessao["id_usuario"]),
    )
    mostrar_mensagem("Anúncio marcado como vendido.", "sucesso")
    return redirecionar(url_para("tela_meus_anuncios"))


@aplicativo.route("/produto/<int:id_produto>/excluir", methods=["POST"])
@login_obrigatorio
def excluir_produto(id_produto):
    produto = obter_registro(
        "SELECT * FROM produtos WHERE id = ? AND id_usuario = ?",
        (id_produto, sessao["id_usuario"]),
    )
    if not produto:
        mostrar_mensagem("Anúncio não encontrado.", "erro")
        return redirecionar(url_para("tela_meus_anuncios"))

    executar_escrita("DELETE FROM produtos WHERE id = ? AND id_usuario = ?", (id_produto, sessao["id_usuario"]))
    apagar_imagem(produto["imagem_url"])
    mostrar_mensagem("Anúncio excluído com sucesso.", "sucesso")
    return redirecionar(url_para("tela_meus_anuncios"))


preparar_ambiente()


if __name__ == "__main__":
    aplicativo.run(debug=True)
