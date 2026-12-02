#!/usr/bin/env python3
"""Gera o index.html do site da Lígia Gervásio a partir do template.html.

Como usar:
  1. Edite os dados abaixo (endereço, formação, depoimentos, domínio...).
  2. Troque as fotos na pasta fonte/fotos/ mantendo os mesmos nomes.
  3. Rode:  python3 fonte/build.py
O arquivo index.html é gerado na pasta acima de fonte/.
"""
import base64, html, io, json, os, urllib.parse
from PIL import Image

# =====================================================================
# DADOS DA PROFISSIONAL (edite aqui)
# =====================================================================
NOME_COMPLETO = "Lígia Maria Magalhães Gervásio"
NOME_SITE     = "Lígia Gervásio"          # como aparece no cabeçalho e no título
PRIMEIRO_NOME = "Lígia"
ARTIGO_DE     = "da"                       # "da" para profissional mulher, "do" para homem
PROFISSAO     = "Hipnoterapeuta Clínica"
CIDADE        = "São José do Rio Pardo"
UF            = "SP"
WHATSAPP      = "5519981810682"            # DDI + DDD + número, só números
INSTAGRAM_URL = "https://www.instagram.com/ligia_hipnoterapia/"

# Domínio final, com https e sem barra no fim. Ex.: "https://www.ligiagervasio.com.br"
# Enquanto estiver vazio, as tags de URL absoluta (canonical, og:url) ficam de fora.
DOMINIO = ""

# Endereço do consultório. Deixe RUA vazia enquanto não estiver confirmado.
RUA    = "Rua Prefeito José Soares, 265"
BAIRRO = "Jardim Aeroporto"
CEP    = "13720-478"

# Fotos do consultório: coloque os arquivos em fonte/fotos/ e liste aqui, com uma
# descrição curta de cada foto (aparece para leitores de tela e no visualizador).
# A primeira foto fica em destaque. Lista vazia = bloco visual no lugar da galeria.
FOTOS_CONSULTORIO = [
    ("fachada.jpg", "Fachada do Um Caminho Espaço Terapêutico, com muro de tijolos e casa verde"),
    ("consultorio-pedra.jpg", "Sala com parede de pedra, estantes, tapete azul e mesa de centro"),
    ("consultorio-mesa.jpg", "Sala de atendimento com mesa, cadeira e poltrona junto à janela"),
    ("consultorio-recepcao.jpg", "Duas cadeiras de madeira, planta e estantes com livros"),
    ("consultorio-sala.jpg", "Sala de atendimento com poltrona, mandala na parede azul e cortina clara"),
    ("consultorio-poltrona.jpg", "Poltrona de madeira diante de dois quadros com pássaros na parede azul"),
]

# Nome do espaço onde fica o consultório e foto da fachada para o cartão "No consultório"
# (deixe FOTO_FACHADA = None quando a fachada já estiver na galeria).
ESPACO = "Um Caminho Espaço Terapêutico"
FOTO_FACHADA = None

# Formação e cursos (aparecem como etiquetas). Lista vazia = bloco escondido.
FORMACAO = [
    "Ciências Farmacêuticas",
    "Hipnose Clínica",
    "Hipnose Master",
    "PNL",
    "EFT (Tapping)",
    "Aromaterapia",
    "Florais de Bach",
    "Auriculoterapia",
    "Técnica Corazza para dor",
    "Reprogramação Quântica Celular",
    "Técnicas energéticas de René Mey",
    "Cura Frequencial Evolutiva",
    "Radiestesia",
    "Método Equilíbrio",
    "Nova Medicina Germânica",
]

# Relatos de casos atendidos, contados pela Lígia sem identificar ninguém.
# Lista vazia = seção escondida.
RELATOS = [
    {"tema": "Pânico", "quem": "Mulher, 50 anos",
     "texto": "Tinha pânico desde pequena e tomava medicação desde os 18, sem nunca ter ficado livre das crises. "
              "Em 4 sessões, um caso fora da curva, encontramos a origem do pânico, ainda na fase intrauterina. "
              "Tratamos, e ela ficou livre dele."},
    {"tema": "TOC", "quem": "Homem, 64 anos",
     "texto": "Convivia com o TOC desde os 14 anos, e o quadro tinha chegado a um nível que o impedia de levar uma vida normal. "
              "Foram 14 sessões até ele ficar livre do TOC."},
    {"tema": "Pânico e vícios", "quem": "Mulher, cerca de 35 anos",
     "texto": "Chegou com pânico, fumava, bebia cerveja com frequência e tinha medo de engravidar. "
              "Resolvemos o pânico em poucas sessões e depois trabalhamos os vícios e o medo. "
              "Hoje ela está livre dos vícios e é mãe de gêmeos."},
]

# Depoimentos reais e autorizados (até 3). Lista vazia = seção escondida.
# foto: nome do arquivo em fonte/fotos/ (só se autorizada) ou "" para usar a inicial.
DEPOIMENTOS = [
    # {"nome": "Maria S.", "tema": "Pânico", "texto": "Texto do depoimento.", "foto": ""},
]

DESCRICAO = (f"{PROFISSAO} em {CIDADE}/{UF} e online. Hipnose clínica, PNL e EFT para pânico, "
             "ansiedade, TOC, fobias, depressão e vícios. Agende sua consulta de avaliação pelo WhatsApp.")
# =====================================================================

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
FOTOS = os.path.join(AQUI, "fotos")
CIDADE_UF = f"{CIDADE}/{UF}"
esc = lambda s: html.escape(s, quote=True)

ICO_WA = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.4.8 3.2.6.5 0 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.3Z"/></svg>')
ICO_IG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg>')
ICO_PIN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg>')
ANEIS = ('<svg class="aneis" viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="50"/>'
         '<circle cx="200" cy="200" r="90"/><circle cx="200" cy="200" r="130"/><circle cx="200" cy="200" r="170"/></svg>')


def foto_b64(nome, largura_max=1000, qualidade=80):
    im = Image.open(os.path.join(FOTOS, nome)).convert("RGB")
    if im.width > largura_max:
        im = im.resize((largura_max, round(im.height * largura_max / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=qualidade, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def wa(msg):
    return f"https://wa.me/{WHATSAPP}?text=" + urllib.parse.quote(msg)


ICO_SETA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
ICO_FECHAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
ICO_AMPLIAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'


def bloco_local():
    """Devolve (galeria, bloco visual, classe da grade)."""
    if FOTOS_CONSULTORIO:
        n = len(FOTOS_CONSULTORIO)
        itens = []
        for k, (arq, legenda) in enumerate(FOTOS_CONSULTORIO):
            itens.append(
                f'<figure class="gal-item rv" style="--i:{k}"><button type="button" class="gal-abrir" data-idx="{k}" '
                f'aria-label="Ampliar foto {k + 1} de {n}: {esc(legenda)}"><img src="{foto_b64(arq, 1100, 72)}" '
                f'alt="{esc(legenda)}" loading="lazy"><span class="gal-lupa">{ICO_AMPLIAR}</span></button></figure>')
        galeria = (f'<div class="galeria n{min(n, 6)}" data-galeria><div class="gal-trilho carrossel" data-carrossel="galeria">'
                   + "".join(itens) +
                   f'</div><div class="gal-rodape"><span class="gal-contador" aria-hidden="true">1 / {n}</span>'
                   f'<div class="pontos" role="group" data-pontos="galeria" aria-label="Escolher foto do consultório"></div></div></div>')
        return galeria, "", " sem-visual"
    return "", f'<div class="local-visual rv" data-par>{ANEIS}<p>{esc(CIDADE)}, {UF}</p></div>', ""


def bloco_visor():
    if not FOTOS_CONSULTORIO:
        return ""
    return (f'<div class="visor" id="visor" role="dialog" aria-modal="true" aria-label="Fotos do consultório" hidden>'
            f'<figure class="visor-foto"><img alt=""><figcaption class="visor-legenda"></figcaption></figure>'
            f'<button type="button" class="visor-btn visor-fechar" aria-label="Fechar fotos">{ICO_FECHAR}</button>'
            f'<button type="button" class="visor-btn visor-ant" aria-label="Foto anterior">{ICO_SETA}</button>'
            f'<button type="button" class="visor-btn visor-prox" aria-label="Próxima foto">{ICO_SETA}</button>'
            f'<p class="visor-cont" aria-live="polite"></p></div>')


def bloco_fachada():
    if not FOTO_FACHADA:
        return ""
    arq, legenda = FOTO_FACHADA
    return f'<figure class="fachada"><img src="{foto_b64(arq, 900, 72)}" alt="{esc(legenda)}" loading="lazy"></figure>'


def maps_url():
    partes = [RUA, BAIRRO, CIDADE_UF, CEP] if RUA else [CIDADE_UF]
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(", ".join(x for x in partes if x))


def bloco_endereco():
    if RUA:
        linhas = ([ESPACO] if ESPACO else []) + [RUA, ", ".join(x for x in [BAIRRO, CIDADE_UF] if x)]
        if CEP:
            linhas.append(f"CEP {CEP}")
        mapa = maps_url()
        return ('<address class="endereco"><p>' + "<br>".join(esc(l) for l in linhas) + "</p></address>"
                f'<a class="btn btn--linha btn--mapa" data-maps href="{esc(mapa)}" target="_blank" rel="noopener">{ICO_PIN}Abrir no Google Maps</a>')
    onde = f"no {esc(ESPACO)}, em {esc(CIDADE_UF)}" if ESPACO else f"em {esc(CIDADE_UF)}"
    return (f"<p>Atendimento presencial {onde}. "
            "O endereço completo é informado no agendamento pelo WhatsApp.</p>")


def bloco_formacao():
    if not FORMACAO:
        return ""
    metade = (len(FORMACAO) + 1) // 2
    linhas = [FORMACAO[:metade], FORMACAO[metade:]]
    def trilho(itens, classe, dur):
        reais = "".join(f"<li>{esc(f)}</li>" for f in itens)
        dup = "".join(f'<li class="dup">{esc(f)}</li>' for f in itens)
        return f'<div class="mq-linha{classe}" style="--dur:{dur}s"><ul class="tags mq-trilho">{reais}{dup}</ul></div>'
    lista = "".join(f"<li>{esc(f)}</li>" for f in FORMACAO)
    return ('<div class="formacao rv"><h3>Formação e cursos</h3>'
            f'<ul class="sr">{lista}</ul>'
            '<div class="marquee" data-marquee aria-hidden="true">'
            + trilho(linhas[0], "", 48) + trilho(linhas[1], " mq-reversa", 54) +
            '</div></div>')


def bloco_relatos():
    if not RELATOS:
        return ""
    cartoes = "".join(
        f'<article class="cartao relato rv" style="--i:{k}"><span class="tecnica">{esc(r["tema"])}</span>'
        f'<p>{esc(r["texto"])}</p><footer>{esc(r["quem"])}</footer></article>'
        for k, r in enumerate(RELATOS))
    return ('<!-- 8. Relatos -->\n<section class="secao relatos" id="relatos" aria-labelledby="titulo-relatos" style="padding-top:0">'
            '<div class="wrap"><div class="cabeca"><h2 class="dupla" id="titulo-relatos">Histórias que acompanhei de perto</h2>'
            '<p class="intro rv">Alguns casos dos meus 4 anos de atendimento, contados sem identificar ninguém.</p></div>'
            f'<div class="grade-3 carrossel" data-carrossel="relatos">{cartoes}</div>'
            '<div class="pontos" role="group" data-pontos="relatos" aria-label="Escolher relato"></div>'
            '</div></section>')


def bloco_depoimentos():
    if not DEPOIMENTOS:
        return ""
    cartoes = []
    for i, d in enumerate(DEPOIMENTOS[:3]):
        if d.get("foto"):
            avatar = f'<img src="{foto_b64(d["foto"], 160)}" alt="">'
        else:
            avatar = esc(d["nome"].strip()[0].upper())
        cartoes.append(
            f'<figure class="cartao depo rv" style="--i:{i}"><blockquote>“{esc(d["texto"])}”</blockquote>'
            f'<figcaption><span class="avatar" aria-hidden="true">{avatar}</span>'
            f'<span><b>{esc(d["nome"])}</b><small>{esc(d["tema"])}</small></span></figcaption></figure>')
    n = len(cartoes)
    return (f'<!-- 8. Depoimentos -->\n<section class="secao" id="depoimentos" aria-labelledby="titulo-depo" style="padding-top:0">'
            f'<div class="wrap"><h2 class="dupla" id="titulo-depo">O que dizem as pessoas que passaram por aqui</h2>'
            f'<div class="depo-grade n{n}">{"".join(cartoes)}</div></div></section>')


def jsonld():
    endereco = {"@type": "PostalAddress", "addressLocality": CIDADE, "addressRegion": UF, "addressCountry": "BR"}
    if RUA:
        endereco["streetAddress"] = RUA
    if CEP:
        endereco["postalCode"] = CEP
    dados = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": f"{NOME_SITE} | {PROFISSAO}",
        "description": DESCRICAO,
        "address": endereco,
        "telephone": "+" + WHATSAPP,
        "areaServed": [CIDADE_UF, "Online"],
        "sameAs": [INSTAGRAM_URL],
        "founder": {"@type": "Person", "name": NOME_COMPLETO, "jobTitle": PROFISSAO},
    }
    if DOMINIO:
        dados["url"] = DOMINIO + "/"
        dados["image"] = DOMINIO + "/og-image.jpg"
    return json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")


def meta_url():
    if not DOMINIO:
        return "<!-- Preencha DOMINIO no build.py para gerar canonical e og:url -->"
    return (f'<link rel="canonical" href="{DOMINIO}/">\n'
            f'<meta property="og:url" content="{DOMINIO}/">')


def main():
    tpl = open(os.path.join(AQUI, "template.html"), encoding="utf-8").read()
    galeria, visual, classe_local = bloco_local()
    og = (DOMINIO + "/og-image.jpg?v=3") if DOMINIO else "og-image.jpg?v=3"
    trocas = {
        "{{NOME_SITE}}": esc(NOME_SITE),
        "{{NOME_COMPLETO}}": esc(NOME_COMPLETO),
        "{{PRIMEIRO_NOME}}": PRIMEIRO_NOME,
        "{{ARTIGO_DE}}": ARTIGO_DE,
        "{{PROFISSAO}}": esc(PROFISSAO),
        "{{PROFISSAO_MINUSCULA}}": esc(PROFISSAO[0].lower() + PROFISSAO[1:].lower()),
        "{{CIDADE_UF}}": esc(CIDADE_UF),
        "{{DESCRICAO}}": esc(DESCRICAO),
        "{{WHATSAPP}}": WHATSAPP,
        "{{WA_AGENDAR}}": esc(wa(f"Olá, {PRIMEIRO_NOME}! Vim pelo site e gostaria de agendar uma consulta de avaliação.")),
        "{{WA_DUVIDA}}": esc(wa(f"Olá, {PRIMEIRO_NOME}! Vim pelo site e tenho uma dúvida sobre a hipnoterapia.")),
        "{{INSTAGRAM_URL}}": esc(INSTAGRAM_URL),
        "{{OG_IMAGE}}": og,
        "{{META_URL}}": meta_url(),
        "{{JSONLD}}": jsonld(),
        "{{FOTO_HERO}}": foto_b64("hero.jpg"),
        "{{FOTO_SOBRE}}": foto_b64("quem-sou-eu.jpg", 800),
        "{{LOCAL_GALERIA}}": galeria,
        "{{LOCAL_VISUAL}}": visual,
        "{{LOCAL_CLASSE}}": classe_local,
        "{{VISOR}}": bloco_visor(),
        "{{RELATOS}}": bloco_relatos(),
        "{{ENDERECO_BLOCO}}": bloco_endereco(),
        "{{FACHADA}}": bloco_fachada(),
        "{{FORMACAO}}": bloco_formacao(),
        "{{DEPOIMENTOS}}": bloco_depoimentos(),
        "{{ICO_WA}}": ICO_WA,
        "{{ICO_IG}}": ICO_IG,
        "{{ICO_PIN}}": ICO_PIN,
        "{{MAPS_URL}}": esc(maps_url()),
    }
    for k, v in trocas.items():
        tpl = tpl.replace(k, v)
    sobra = [p for p in tpl.split("{{")[1:]]
    if sobra:
        raise SystemExit("Marcadores sem valor: " + ", ".join("{{" + s.split("}}")[0] + "}}" for s in sobra))
    destino = os.path.join(RAIZ, "index.html")
    open(destino, "w", encoding="utf-8").write(tpl)
    print(f"index.html gerado ({os.path.getsize(destino) // 1024} KB)")


if __name__ == "__main__":
    main()
