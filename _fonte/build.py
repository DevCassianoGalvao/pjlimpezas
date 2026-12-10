#!/usr/bin/env python3
"""Gera a landing page (página única) da PJ Limpezas.
Uso: python3 build.py dist     -> pasta dist/ para subir no servidor (raiz do domínio)
     python3 build.py preview  -> pasta preview/ (pré-visualização)
Escopo de referência: "Escopo Site PJ Limpezas.docx", versão de 10/12/2026 17:50.
"""
import json, os, re, shutil, sys, html
from urllib.parse import quote

MODE = sys.argv[1] if len(sys.argv) > 1 else "dist"
SRC, OUT = "site", ("dist" if MODE == "dist" else "preview")
DOMAIN = "https://www.pjlimpezas.com.br"
ICONS = "node_modules/lucide-static/icons"

# ---------------------------------------------------------------- dados oficiais (CONFIRMADOS no escopo)
CO = {
    "nome": "PJ Limpezas", "nome_gbp": "Limpeza em Jaraguá do Sul - PJ Limpezas", "marca": "PJ Soluções em Limpeza Pós Obra",
    "cnpj": "59.280.943/0001-68",
    "tel": "(47) 99945-0287", "tel_e164": "+5547999450287", "wa": "5547999450287",
    "insta": "https://www.instagram.com/posobrajaragua/", "insta_user": "@posobrajaragua",
    "google": "https://maps.app.goo.gl/rKa7herC1k2gfRDT6",  # link oficial do Perfil da Empresa no Google
    "email": "posobrajaraguaja@gmail.com",
    "nota": "4,9", "nota_num": "4.9", "avaliacoes": "107", "fundacao": "2023-02",
}
CIDADES = ["Jaraguá do Sul", "Joinville", "Araquari", "Balneário Piçarras", "Barra Velha", "Campo Alegre", "Corupá",
           "Guaramirim", "Massaranduba", "Penha", "Pomerode", "São Bento do Sul", "Schroeder", "Timbó"]
assert len(CIDADES) == 14
FECHADO_ISO = ["2026-12-24", "2026-12-25", "2026-12-31", "2027-01-01"]

# Os 9 serviços do GBP, na ordem e com a descrição EXATA da Seção 4 do escopo (não editar o texto).
SERVICOS = [
    ("limpeza pós-obra", "Limpeza Pós-Obra", "hard-hat", "Limpeza completa após obra ou reforma: remoção de pó fino e resíduos, limpeza de pisos, vidros, bancadas e banheiros, deixando o imóvel pronto para morar ou entregar. Orçamento por obra, em Jaraguá do Sul e região."),
    ("limpeza residencial", "Limpeza Residencial", "house", "Limpeza de casas e apartamentos, com cuidado em cada ambiente: quartos, banheiros, cozinha e sala. Atendimento por agendamento, com orçamento individual por serviço, em Jaraguá do Sul e região."),
    ("limpeza comercial", "Limpeza Comercial", "building-2", "Limpeza de lojas, escritórios e ambientes corporativos, com rotina por agendamento e cuidado com o funcionamento da empresa. Orçamento por serviço, conforme o tamanho e a necessidade do local."),
    ("limpeza de condomínio", "Limpeza de Condomínio", "building", "Limpeza de áreas comuns de condomínios: halls, escadas, corredores e salões. Serviço por agendamento, com orçamento individual conforme o tamanho e a rotina do condomínio."),
    ("limpeza detalhada", "Limpeza Detalhada", "scan-search", "Limpeza detalhada, com atenção a cantos, rejuntes, vidros, bancadas e pontos que a limpeza do dia a dia não alcança. Ideal para pós-obra, mudança ou faxina profunda. Orçamento por serviço."),
    ("limpeza padrão", "Limpeza Padrão", "sparkles", "Limpeza padrão para manter a casa ou o ambiente de trabalho sempre limpo e organizado: pisos, banheiros, cozinha e superfícies. Atendimento por agendamento, com orçamento individual."),
    ("limpeza de escritório", "Limpeza de Escritórios e Locais de Trabalho", "briefcase", "Limpeza de escritórios e locais de trabalho, com cuidado com mesas, equipamentos e áreas de uso comum. Rotina por agendamento, sem atrapalhar o trabalho da equipe. Orçamento por serviço."),
    ("limpeza para mudança", "Limpeza Relacionada a Mudanças", "truck", "Limpeza para quem está se mudando: deixe o imóvel antigo limpo para entrega ou prepare o novo antes de entrar. Limpeza completa de pisos, banheiros, cozinha e vidros. Orçamento por serviço."),
    ("limpeza de janelas", "Limpeza Interna e Externa de Janelas", "panels-top-left", "Limpeza interna e externa de janelas e vidros, removendo pó, manchas e marcas, com acabamento limpo e sem riscos. Serviço por agendamento, com orçamento individual por serviço."),
]
assert len(SERVICOS) == 9 and all(len(d) <= 300 for *_, d in SERVICOS)

DIFERENCIAIS = [
    ("users", "Equipe treinada", "Profissionais preparados para cada tipo de limpeza, do pós-obra à rotina do dia a dia."),
    ("spray-can", "Equipamentos e produtos profissionais", "Material adequado para cada superfície: piso, vidro, bancada e banheiro."),
    ("timer", "Agilidade na entrega", "O imóvel fica pronto para uso sem atrasar a mudança, a inauguração ou a entrega da obra."),
    ("badge-check", "Qualidade garantida", "Limpeza feita com atenção aos detalhes, em cada ambiente."),
    ("heart-handshake", "Satisfação garantida", "Atendimento próximo, do primeiro contato no WhatsApp até a entrega."),
    ("calendar-check", "Compromisso com prazos", "A data e o horário combinados no agendamento são cumpridos."),
]

# FAQ obrigatório (respostas diretas, 2 a 4 frases, só fatos confirmados)
FAQ = [
    ("Quanto custa uma limpeza pós-obra em Jaraguá do Sul?",
     "Não existe tabela de preços e o orçamento não é feito por metro quadrado. Cada orçamento é individual, por obra ou serviço, e depende do tamanho do imóvel, do que precisa ser feito e da urgência. O orçamento é feito pelo WhatsApp (47) 99945-0287, com agendamento."),
    ("Quais formas de pagamento a PJ Limpezas aceita?", "A PJ Limpezas aceita Pix, cartão e dinheiro."),
    ("A PJ Limpezas funciona no Natal e no Ano Novo?",
     "Não. A empresa fica fechada, sem atendimento, nos dias 24/12, 25/12, 31/12 e 01/01. Nos demais dias, o atendimento é todos os dias, das 07:00 às 18:00."),
    ("A PJ Limpezas faz pintura?",
     "Não. Pintura não é um serviço da PJ Limpezas; para esse tipo de trabalho a empresa conta com parceiros. A especialidade da PJ Limpezas é a limpeza, com foco em limpeza pós-obra."),
    ("Quais cidades a PJ Limpezas atende?",
     "A PJ Limpezas atende 14 cidades de Santa Catarina: " + ", ".join(CIDADES[:-1]) + " e " + CIDADES[-1] + "."),
    ("Quem faz limpeza pós-obra em Joinville?",
     "A PJ Limpezas atende Joinville com limpeza pós-obra e os demais serviços de limpeza, sempre com agendamento. O orçamento é individual, por obra ou serviço, e feito pelo WhatsApp (47) 99945-0287."),
    ("Quais serviços a PJ Limpezas faz?",
     "A especialidade é a limpeza pós-obra. A PJ Limpezas também faz limpeza residencial, comercial, de condomínio, detalhada, padrão, de escritórios e locais de trabalho, limpeza relacionada a mudanças e limpeza interna e externa de janelas."),
    ("Precisa agendar a limpeza?",
     "Sim. O atendimento da PJ Limpezas é sempre com agendamento, todos os dias das 07:00 às 18:00. A data é combinada pelo WhatsApp (47) 99945-0287."),
    ("A PJ Limpezas faz limpeza pós-obra para construtoras e imóveis comerciais?",
     "Sim. A PJ Limpezas faz limpeza pós-obra em imóveis residenciais e comerciais, para proprietários, construtoras, engenheiros, arquitetos e imobiliárias que precisam entregar o imóvel pronto para uso."),
    ("Vocês fazem limpeza de vidros em altura e limpeza de condomínio?",
     "A PJ Limpezas faz limpeza interna e externa de janelas e vidros e limpeza de áreas comuns de condomínios, como halls, escadas, corredores e salões. Para janelas em altura ou fachadas, envie fotos pelo WhatsApp para a equipe avaliar o caso antes do orçamento."),
    ("Como peço um orçamento?",
     "Chame a PJ Limpezas no WhatsApp (47) 99945-0287 e informe a cidade, o tipo de imóvel e o serviço que você precisa. O orçamento é individual e a limpeza é feita com agendamento."),
]

NAV = [("servicos", "Serviços"), ("sobre", "Sobre"), ("como-funciona", "Como funciona"),
       ("area-de-atendimento", "Área de atendimento"), ("faq", "Dúvidas"), ("contato", "Contato")]

# ---------------------------------------------------------------- utilitários
_cache = {}
def ico(name, cls="ico"):
    if name == "instagram":
        inner = '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><circle cx="12" cy="12" r="4"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/>'
    else:
        if name not in _cache:
            raw = open(f"{ICONS}/{name}.svg").read()
            _cache[name] = re.sub(r"\s*\n\s*", "", re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1).strip())
        inner = _cache[name]
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>')

WA_SVG = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413Z"/></svg>')
SPARK = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C12 6.6 17.4 12 24 12 17.4 12 12 17.4 12 24 12 17.4 6.6 12 0 12 6.6 12 12 6.6 12 0Z"/></svg>'
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/></svg>'
STARS5 = STAR * 5
e = html.escape

def wa(servico="limpeza"):
    return f"https://wa.me/{CO['wa']}?text=" + quote(f"Olá! Vim pelo site da PJ Limpezas e quero um orçamento de {servico}.")

def asset(path, absolute=False):
    return ("/" + path) if (absolute and MODE == "dist") else path

def sparks(spec):
    return "".join(f'<span class="spark" style="{s}">{SPARK}</span>' for s in spec)

def faq_html(items):
    return '<div class="faq">' + "".join(
        f'<details><summary>{e(q)}<span class="pm">{ico("chevron-down")}</span></summary><div class="ans"><p>{e(a)}</p></div></details>'
        for q, a in items) + "</div>"

def check_list(items, cls="checklist"):
    return f'<ul class="{cls}">' + "".join(f'<li><span class="ck">{ico("check")}</span>{e(x)}</li>' for x in items) + "</ul>"

def sec_cta(servico="limpeza", label="Pedir orçamento no WhatsApp", loc="", extra=""):
    """CTA repetido ao fim de cada seção (exigência do escopo)."""
    return (f'<div class="sec-cta reveal"><a class="btn btn-primary" href="{wa(servico)}" target="_blank" rel="noopener" data-loc="{loc}">{WA_SVG}{label}</a>{extra}</div>')

def photo_slot(label, key):
    # PENDENTE: substituir pela foto real do Instagram @posobrajaragua (WebP, alt com serviço + cidade)
    return f'<div class="photo" data-foto="{key}"><div class="ph">{ico("image")}<span>{e(label)}</span></div></div>'

def compare(key):
    return f'''<div class="compare" data-foto="{key}">
  <div class="layer before">{photo_slot("Foto ANTES — Instagram @posobrajaragua", key + "-antes")}<span class="lbl">Antes</span></div>
  <div class="layer after">{photo_slot("Foto DEPOIS — Instagram @posobrajaragua", key + "-depois")}<span class="lbl">Depois</span></div>
  <div class="handle"></div>
  <input type="range" min="0" max="100" value="50" aria-label="Arraste para comparar antes e depois">
</div>'''

# ---------------------------------------------------------------- dados estruturados
ORG_ID = DOMAIN + "/#empresa"
def ld_graph():
    biz = {
        "@type": "CleaningService", "@id": ORG_ID,
        "name": CO["nome"], "legalName": CO["marca"], "alternateName": [CO["marca"], CO["nome_gbp"]],
        "taxID": CO["cnpj"], "slogan": "Especialistas em Limpeza Pós-Obra",
        "description": "Empresa de empreendedoras especializada em limpeza pós-obra em Jaraguá do Sul/SC, com atendimento residencial e comercial em 14 cidades de Santa Catarina.",
        "url": DOMAIN + "/", "telephone": CO["tel_e164"],
        "logo": DOMAIN + "/assets/img/logo-pj-limpezas.png", "image": DOMAIN + "/assets/img/og-pj-limpezas.jpg",
        "foundingDate": CO["fundacao"], "paymentAccepted": "Pix, Cartão, Dinheiro", "currenciesAccepted": "BRL",
        "address": {"@type": "PostalAddress", "addressLocality": "Jaraguá do Sul", "addressRegion": "SC", "addressCountry": "BR"},
        "areaServed": [{"@type": "City", "name": c, "containedInPlace": {"@type": "State", "name": "Santa Catarina"}} for c in CIDADES],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "07:00", "closes": "18:00"}],
        "specialOpeningHoursSpecification": [{"@type": "OpeningHoursSpecification", "validFrom": d, "validThrough": d, "opens": "00:00", "closes": "00:00"} for d in FECHADO_ISO],
        "sameAs": [CO["insta"], CO["google"]], "email": CO["email"],
        "aggregateRating": {"@type": "AggregateRating", "ratingValue": CO["nota_num"], "reviewCount": CO["avaliacoes"], "bestRating": "5"},
        "knowsLanguage": "pt-BR",
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Serviços de limpeza", "itemListElement": [{"@type": "Offer", "itemOffered": {"@id": f"{DOMAIN}/#servico-{i+1}"}} for i in range(9)]},
    }
    services = [{"@type": "Service", "@id": f"{DOMAIN}/#servico-{i+1}", "name": n, "description": d, "url": DOMAIN + "/#servicos",
                 "provider": {"@id": ORG_ID}, "areaServed": [{"@type": "City", "name": c} for c in CIDADES]}
                for i, (_, n, _, d) in enumerate(SERVICOS)]
    site = {"@type": "WebSite", "@id": DOMAIN + "/#site", "url": DOMAIN + "/", "name": "PJ Limpezas", "inLanguage": "pt-BR", "publisher": {"@id": ORG_ID}}
    faq = {"@type": "FAQPage", "@id": DOMAIN + "/#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return [biz, site] + services + [faq]

# ---------------------------------------------------------------- moldura
def head(title, desc, ld, noindex=False, absolute=False):
    A = lambda p: asset(p, absolute)
    graph = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)}</script>' if ld else ""
    robots = "noindex" if noindex else "index,follow,max-image-preview:large"
    preload_hero = "" if noindex else f'<link rel="preload" as="image" href="{A("assets/img/limpeza-pos-obra-jaragua-do-sul.webp")}" imagesrcset="{A("assets/img/limpeza-pos-obra-jaragua-do-sul-560.webp")} 560w, {A("assets/img/limpeza-pos-obra-jaragua-do-sul.webp")} 900w" imagesizes="(max-width: 920px) 90vw, 520px" fetchpriority="high">'
    return f'''<!doctype html>
<html lang="pt-BR" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{DOMAIN}/">
<meta name="theme-color" content="#030B2E">
<link rel="icon" href="{A('favicon-48.png')}" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="{A('apple-touch-icon.png')}">
<link rel="preload" href="{A('assets/fonts/plus-jakarta-sans-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
{preload_hero}
<link rel="stylesheet" href="{A('assets/css/style.css')}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="PJ Limpezas">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{DOMAIN}/">
<meta property="og:image" content="{DOMAIN}/assets/img/og-pj-limpezas.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{DOMAIN}/assets/img/og-pj-limpezas.jpg">
{graph}
<!-- Google Tag Manager: troque GTM-XXXXXXX pelo ID do contêiner e descomente.
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-XXXXXXX');</script>
-->
</head>'''

def header(home=""):
    links = "".join(f'<a href="{home}#{a}">{t}</a>' for a, t in NAV)
    mlinks = "".join(f'<a class="m" href="{home}#{a}">{ico(i)}{t}</a>' for (a, t), i in zip(NAV, ["sparkles", "hand-heart", "route", "map-pin", "circle-help", "message-circle-more"]))
    logo = asset("assets/img/logo-pj-limpezas-160.webp", bool(home))
    return f'''<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="header"><div class="container"><div class="header-bar">
  <a class="brand" href="{home or '#inicio'}" aria-label="PJ Limpezas — início">
    <span class="brand-mark"><img src="{logo}" width="40" height="42" alt=""></span>
    <span class="brand-text"><strong>PJ Limpezas</strong><span>Especialistas em limpeza pós-obra</span></span>
  </a>
  <nav class="nav" aria-label="Seções da página">{links}</nav>
  <div class="header-cta">
    <a class="btn btn-primary btn-sm" href="{wa()}" target="_blank" rel="noopener" data-loc="header">{WA_SVG}<span class="lbl-long">Pedir orçamento</span><span class="lbl-short">Orçamento</span></a>
    <button class="menu-btn" type="button" data-menu="open" aria-expanded="false" aria-controls="menu-mobile" aria-label="Abrir menu">{ico("menu")}</button>
  </div>
</div></div></header>
<div class="mobile-nav" id="menu-mobile" data-open="false" role="dialog" aria-modal="true" aria-label="Menu">
  <div class="top"><span class="brand"><span class="brand-mark"><img src="{logo}" width="40" height="42" alt=""></span><span class="brand-text"><strong>PJ Limpezas</strong></span></span>
  <button class="menu-btn" type="button" data-menu="close" aria-label="Fechar menu">{ico("x")}</button></div>
  {mlinks}
  <a class="m" href="tel:{CO['tel_e164']}" data-loc="menu">{ico("phone")}{CO['tel']}</a>
  <a class="btn btn-primary" href="{wa()}" target="_blank" rel="noopener" data-loc="menu">{WA_SVG}Pedir orçamento no WhatsApp</a>
</div>'''

def footer(home=""):
    anchors = "".join(f'<li><a href="{home}#{a}">{t}</a></li>' for a, t in NAV)
    return f'''<footer class="footer"><div class="container">
  <div class="footer-grid">
    <div>
      <img class="footer-logo" src="{asset('assets/img/logo-pj-limpezas-branco.webp', bool(home))}" width="132" height="137" alt="PJ Soluções em Limpeza" loading="lazy">
      <p>PJ Soluções em Limpeza Pós Obra. Especialistas em limpeza pós-obra em Jaraguá do Sul/SC, com atendimento residencial e comercial em 14 cidades de Santa Catarina.</p>
      <div class="social">
        <a href="{CO['insta']}" target="_blank" rel="noopener" aria-label="Instagram {CO['insta_user']}">{ico("instagram")}</a>
        <a href="{wa()}" target="_blank" rel="noopener" aria-label="WhatsApp" data-loc="footer">{WA_SVG}</a>
        <a href="{CO['google']}" target="_blank" rel="noopener" aria-label="Perfil e avaliações no Google">{ico("star")}</a>
      </div>
    </div>
    <div><h3>Navegação</h3><ul>{anchors}</ul></div>
    <div><h3>Atendimento</h3><ul>
      <li class="fi-row">{ico("phone")}<a href="tel:{CO['tel_e164']}" data-loc="footer">{CO['tel']}</a></li>
      <li class="fi-row">{ico("clock")}<span>Todos os dias, 07:00 às 18:00, com agendamento</span></li>
      <li class="fi-row">{ico("calendar-x")}<span>Fechado em 24/12, 25/12, 31/12 e 01/01</span></li>
      <li class="fi-row">{ico("wallet")}<span>Pix, cartão e dinheiro</span></li>
    </ul></div>
    <div><h3>Empresa</h3><ul>
      <li class="fi-row">{ico("building-2")}<span>PJ Soluções em Limpeza Pós Obra<br>CNPJ {CO['cnpj']}</span></li>
      <li class="fi-row">{ico("mail")}<a href="mailto:{CO['email']}" data-loc="footer">{CO['email']}</a></li>
      <li class="fi-row">{ico("map-pin")}<span>Base em Jaraguá do Sul/SC · atende 14 cidades de SC</span></li>
      <li class="fi-row">{ico("star")}<a href="{CO['google']}" target="_blank" rel="noopener">Perfil no Google · nota {CO['nota']}</a></li>
    </ul></div>
  </div>
  <div class="footer-bottom">
    <span>© <span data-year>2026</span> PJ Limpezas · PJ Soluções em Limpeza Pós Obra · CNPJ {CO['cnpj']}</span>
    <span><a href="{home}#privacidade">Política de privacidade</a></span>
  </div>
</div></footer>
<a class="wa-float" href="{wa()}" target="_blank" rel="noopener" data-loc="flutuante" aria-label="Pedir orçamento no WhatsApp">{WA_SVG}<span>Orçamento</span></a>'''

# ---------------------------------------------------------------- landing page
def landing():
    cards = []
    for i, (msg, nome, icon, desc) in enumerate(SERVICOS):
        feat = i == 0
        cards.append(f'''<article class="svc-card{" is-feature" if feat else ""} reveal">{'<span class="tag">Especialidade</span>' if feat else ""}
  <span class="si">{ico(icon)}</span><h3>{e(nome)}</h3><p>{e(desc)}</p>
  <a class="link-arrow" href="{wa(msg)}" target="_blank" rel="noopener" data-loc="servico-{i+1}">Pedir orçamento{ico("arrow-right")}</a></article>''')

    steps = [("message-circle-more", "Chame no WhatsApp", "Conte a cidade, o tipo de imóvel e o serviço que você precisa."),
             ("clipboard-list", "Orçamento individual", "Cada obra ou serviço tem seu orçamento: sem tabela de preços e sem cobrança por metro quadrado."),
             ("calendar-check", "Agendamento", "A data é combinada com você. Atendimento todos os dias, das 07:00 às 18:00."),
             ("sparkles", "Imóvel pronto", "Entregamos o espaço limpo, pronto para morar, trabalhar ou entregar.")]
    steps_html = '<ol class="steps">' + "".join(
        f'<li class="step reveal"><div class="num"><b>PASSO {i+1:02d}</b><span class="si">{ico(ic)}</span></div><h3>{t}</h3><p>{d}</p></li>'
        for i, (ic, t, d) in enumerate(steps)) + "</ol>"

    cities = '<ul class="cities">' + "".join(f'<li class="chip{" is-main" if c in ("Jaraguá do Sul", "Joinville") else ""}">{ico("map-pin")}{c}</li>' for c in CIDADES) + "</ul>"
    feats = '<div class="feat-grid">' + "".join(f'<article class="feat glass reveal"><span class="fi">{ico(ic)}</span><h3 class="h3">{t}</h3><p>{d}</p></article>' for ic, t, d in DIFERENCIAIS) + "</div>"
    svc_opts = "".join(f'<option value="{e(n)}">{e(n)}</option>' for _, n, _, _ in SERVICOS)
    city_opts = "".join(f"<option>{c}</option>" for c in CIDADES)

    GALERIA = [
        ("limpeza-pos-obra-apartamento-sala", 600, "Sala de jantar de apartamento após limpeza pós-obra", "Apartamento · pós-obra"),
        ("limpeza-pos-obra-casa-piso", 540, "Casa com piso porcelanato e escada limpos pela PJ Limpezas", "Casa · pisos e escada"),
        ("limpeza-pos-obra-loja-comercial", 600, "Fachada de vidro de loja comercial limpa pela PJ Limpezas", "Loja comercial"),
        ("limpeza-comercial-cozinha-industrial", 600, "Cozinha industrial limpa pela PJ Limpezas", "Cozinha industrial"),
        ("limpeza-pos-obra-terraco", 540, "Terraço com piso e guarda-corpo de vidro limpos pela PJ Limpezas", "Terraço"),
    ]
    gallery = "".join(f'<li class="reveal"><figure><img src="assets/img/{f}.webp" width="{w}" height="{w*5//4}" loading="lazy" decoding="async" alt="{e(alt)}"><figcaption>{e(cap)}</figcaption></figure></li>' for f, w, alt, cap in GALERIA)
    hero_img = (f'<img src="assets/img/limpeza-pos-obra-jaragua-do-sul.webp" srcset="assets/img/limpeza-pos-obra-jaragua-do-sul-560.webp 560w, assets/img/limpeza-pos-obra-jaragua-do-sul.webp 900w" '
                f'sizes="(max-width: 920px) 90vw, 520px" width="900" height="1350" fetchpriority="high" decoding="async" '
                f'alt="Profissional de limpeza usando vaporizador em janela de vidro durante limpeza pós-obra">')

    body = f'''
<section class="hero" id="inicio"><div class="container hero-grid">
  {sparks(["width:18px;height:18px;top:6%;left:46%", "width:12px;height:12px;top:14%;left:52%;animation-delay:-1s"])}
  <div>
    <a class="badge glass" href="{CO['google']}" target="_blank" rel="noopener"><span class="stars">{STARS5}</span>Nota {CO['nota']} no Google · {CO['avaliacoes']} avaliações</a>
    <h1 class="h1">Limpeza <span class="grad">pós-obra</span> em Jaraguá do Sul</h1>
    <p class="lead">Terminou a obra ou a reforma? A gente deixa tudo brilhando. A PJ Limpezas é especialista em limpeza pós-obra em Jaraguá do Sul e atende 14 cidades de Santa Catarina, com orçamento individual pelo WhatsApp.</p>
    <div class="btn-row">
      <a class="btn btn-primary" href="{wa('limpeza pós-obra')}" target="_blank" rel="noopener" data-loc="hero">{WA_SVG}Pedir orçamento no WhatsApp</a>
      <a class="btn btn-ghost" href="#servicos">Ver serviços{ico("arrow-down")}</a>
    </div>
    <ul class="hero-meta">
      <li>{ico("clock")}Todos os dias, 07h às 18h</li>
      <li>{ico("calendar-check")}Atendimento com agendamento</li>
      <li>{ico("map-pin")}14 cidades em SC</li>
    </ul>
  </div>
  <div class="hero-visual">
    <div class="hero-photo is-img">{hero_img}</div>
    <div class="float-card glass fc-1"><span class="fi">{ico("hard-hat")}</span><span>Especialistas em pós-obra<small>Residencial e comercial</small></span></div>
    <div class="float-card glass fc-2"><span class="fi">{ico("sparkles")}</span><span>Pronto para morar<small>ou para entregar</small></span></div>
    <div class="float-card glass fc-3"><span class="fi">{ico("star")}</span><span><span class="big">{CO['nota']}</span><small>{CO['avaliacoes']} avaliações no Google</small></span></div>
  </div>
</div></section>

<section class="trust" aria-label="Destaques"><div class="container">
  <div class="trust-grid glass reveal">
    <div class="trust-item"><span class="ti">{ico("star")}</span><div><strong>{CO['nota']} no Google</strong><span>{CO['avaliacoes']} avaliações</span></div></div>
    <div class="trust-item"><span class="ti">{ico("badge-check")}</span><div><strong>Desde 2023</strong><span>Empresa de empreendedoras</span></div></div>
    <div class="trust-item"><span class="ti">{ico("map-pin")}</span><div><strong>14 cidades</strong><span>Norte e litoral de SC</span></div></div>
    <div class="trust-item"><span class="ti">{ico("clock")}</span><div><strong>Todos os dias</strong><span>07:00 às 18:00</span></div></div>
  </div>
</div></section>

<section class="section sec-light" id="servicos" style="margin-top:clamp(48px,6vw,80px)"><div class="container">
  <div class="section-head center reveal">
    <span class="eyebrow">{ico("sparkles")}Serviços</span>
    <h2 class="h2">Do pós-obra à <span class="grad">limpeza do dia a dia</span></h2>
    <p class="lead">Nove serviços de limpeza para residências, comércios, escritórios e condomínios em Jaraguá do Sul e região. A especialidade é a limpeza pós-obra.</p>
  </div>
  <div class="svc-grid">{"".join(cards)}</div>
  {sec_cta(loc="fim-servicos")}
</div></section>

<section class="section" aria-labelledby="t-pos"><div class="container split">
  <div class="reveal">
    <span class="eyebrow">{ico("hard-hat")}Especialidade</span>
    <h2 class="h2 mt-4" id="t-pos">Obra terminada. <span class="grad">Imóvel pronto para uso.</span></h2>
    <p class="lead mt-5">A limpeza pós-obra é o que a PJ Limpezas faz de melhor: remoção de pó fino e resíduos, limpeza de pisos, vidros, bancadas e banheiros, deixando o imóvel pronto para morar ou entregar.</p>
    <p class="muted mt-4">Para proprietários, construtoras, engenheiros, arquitetos e imobiliárias, em imóveis residenciais e comerciais.</p>
    <div class="btn-row mt-6"><a class="btn btn-primary" href="{wa('limpeza pós-obra')}" target="_blank" rel="noopener" data-loc="pos-obra">{WA_SVG}Orçar limpeza pós-obra</a></div>
  </div>
  <figure class="real-photo reveal">
    <img src="assets/img/limpeza-pos-obra-apartamento-cozinha.webp" width="720" height="900" loading="lazy" decoding="async" alt="Cozinha e sala de jantar de apartamento após limpeza pós-obra da PJ Limpezas, com piso brilhando">
    <figcaption><span class="chip is-main">{ico("sparkles")}Resultado real</span>Apartamento após a limpeza pós-obra da PJ Limpezas</figcaption>
  </figure>
</div></section>

<section class="section" id="trabalhos" style="padding-top:0"><div class="container">
  <div class="section-head reveal">
    <span class="eyebrow">{ico("images")}Trabalhos reais</span>
    <h2 class="h2">Resultados que falam <span class="grad">por si</span></h2>
    <p class="lead">Imóveis entregues pela equipe da PJ Limpezas. Veja mais no Instagram <a href="{CO['insta']}" target="_blank" rel="noopener" style="color:var(--aqua);font-weight:700">{CO['insta_user']}</a>.</p>
  </div>
  <ul class="gallery-real">{gallery}</ul>
</div></section>

<section class="section" style="padding-top:0"><div class="container">
  {sparks(["width:20px;height:20px;top:4%;right:8%", "width:12px;height:12px;top:10%;right:14%;animation-delay:-2s"])}
  <div class="section-head reveal">
    <span class="eyebrow">{ico("badge-check")}Diferenciais</span>
    <h2 class="h2">Cuidado de quem é <span class="grad">especialista</span></h2>
  </div>
  {feats}
</div></section>

<section class="section sec-light" id="sobre"><div class="container split top">
  <div class="prose reveal">
    <span class="eyebrow">{ico("hand-heart")}Sobre a PJ Limpezas</span>
    <h2 class="h2 mt-4">Limpeza com qualidade e eficiência, <span class="grad">desde 2023</span></h2>
    <p class="mt-5">A PJ Limpezas, ou PJ Soluções em Limpeza Pós Obra, é uma empresa especializada em limpeza de Jaraguá do Sul/SC, aberta em fevereiro de 2023, que atende áreas residenciais e comerciais. A especialidade é a limpeza pós-obra: deixar pronto para uso o imóvel que acabou de passar por uma obra ou reforma.</p>
    <p>Também fazemos a manutenção de residências e de ambientes corporativos, além de serviços externos, sempre com qualidade e eficiência. Somos uma empresa de empreendedoras, com nota {CO['nota']} no Google em {CO['avaliacoes']} avaliações de clientes.</p>
  </div>
  <div class="reveal">
    <div class="contact-grid">
      <div class="contact-card"><span class="ci">{ico("calendar-check")}</span><div><b>Desde</b><p>Fevereiro de 2023</p></div></div>
      <div class="contact-card"><span class="ci">{ico("star")}</span><div><b>Google</b><p>Nota {CO['nota']} · {CO['avaliacoes']} avaliações</p></div></div>
      <div class="contact-card"><span class="ci">{ico("map-pin")}</span><div><b>Atendimento</b><p>14 cidades de SC</p></div></div>
      <div class="contact-card"><span class="ci">{ico("hand-heart")}</span><div><b>Quem somos</b><p>Empresa de empreendedoras</p></div></div>
    </div>
    {sec_cta(servico="limpeza", label="Falar com a PJ Limpezas", loc="fim-sobre")}
  </div>
</div></section>

<section class="section sec-light" id="como-funciona"><div class="container">
  <div class="section-head center reveal">
    <span class="eyebrow">{ico("route")}Como funciona e orçamento</span>
    <h2 class="h2">Do primeiro contato ao <span class="grad">imóvel brilhando</span></h2>
    <p class="lead">O atendimento é sempre com agendamento. O orçamento é individual, por obra ou serviço, e depende do tamanho, do que precisa ser feito e da urgência. Não há tabela de preços nem cobrança por metro quadrado.</p>
  </div>
  {steps_html}
  <div class="pay-row reveal"><span>Formas de pagamento:</span><span class="chip">{ico("zap")}Pix</span><span class="chip">{ico("credit-card")}Cartão</span><span class="chip">{ico("banknote")}Dinheiro</span></div>
  {sec_cta(label="Agendar uma limpeza", loc="fim-como-funciona")}
</div></section>

<section class="section" id="area-de-atendimento"><div class="container split">
  <div class="reveal">
    <span class="eyebrow">{ico("map-pin")}Área de atendimento</span>
    <h2 class="h2 mt-4">Base em Jaraguá do Sul. <span class="grad">Atendimento em 14 cidades.</span></h2>
    <p class="lead mt-5">A PJ Limpezas tem base em <strong style="color:#fff">Jaraguá do Sul</strong> e atende também <strong style="color:#fff">Joinville</strong> e outras 12 cidades do norte e do litoral norte de Santa Catarina. A equipe vai até o imóvel: não há atendimento em endereço físico.</p>
    {sec_cta(loc="fim-area")}
  </div>
  <div class="glass panel reveal">{cities}</div>
</div></section>

<section class="section sec-light" id="faq"><div class="container faq-wrap">
  <aside class="rating-card reveal">
    <span class="eyebrow" style="color:var(--aqua)">{ico("star")}Avaliações no Google</span>
    <div class="score"><b>{CO['nota']}</b><span>de 5</span></div>
    <div class="stars" aria-label="Nota {CO['nota']} de 5">{STARS5}</div>
    <p>{CO['avaliacoes']} avaliações de clientes no Perfil da Empresa no Google.</p>
    <a class="btn btn-primary" href="{CO['google']}" target="_blank" rel="noopener">Ver avaliações no Google{ico("arrow-up-right")}</a>
  </aside>
  <div>
    <div class="section-head reveal" style="margin-bottom:28px">
      <span class="eyebrow">{ico("circle-help")}Perguntas frequentes</span>
      <h2 class="h2">Tire suas dúvidas</h2>
    </div>
    {faq_html(FAQ)}
    {sec_cta(label="Ainda tem dúvida? Fale no WhatsApp", loc="fim-faq")}
  </div>
</div></section>

<section class="section" id="contato"><div class="container split top">
  <div class="reveal">
    <span class="eyebrow">{ico("message-circle-more")}Contato e orçamento</span>
    <h2 class="h2 mt-4">Peça seu <span class="grad">orçamento</span></h2>
    <p class="lead mt-5">Preencha o formulário e a conversa abre no WhatsApp com os seus dados, ou fale direto com a PJ Limpezas.</p>
    <ul class="contact-list mt-6">
      <li>{WA_SVG.replace('<svg ', '<svg class="ico" ')}<div><b>WhatsApp</b><a href="{wa()}" target="_blank" rel="noopener" data-loc="contato">{CO['tel']}</a></div></li>
      <li>{ico("phone")}<div><b>Telefone</b><a href="tel:{CO['tel_e164']}" data-loc="contato">{CO['tel']}</a></div></li>
      <li>{ico("clock")}<div><b>Horário</b><span>Todos os dias, 07:00 às 18:00, com agendamento<br><small>Fechado em 24/12, 25/12, 31/12 e 01/01</small></span></div></li>
      <li>{ico("wallet")}<div><b>Pagamento</b><span>Pix, cartão e dinheiro</span></div></li>
      <li>{ico("mail")}<div><b>E-mail</b><a href="mailto:{CO['email']}" data-loc="contato">{CO['email']}</a></div></li>
      <li>{ico("instagram")}<div><b>Instagram</b><a href="{CO['insta']}" target="_blank" rel="noopener">{CO['insta_user']}</a></div></li>
    </ul>
  </div>
  <form class="form glass reveal" id="form-orcamento" novalidate>
    <div class="row">
      <div class="field"><label for="f-nome">Nome</label><input id="f-nome" name="nome" autocomplete="name" required placeholder="Seu nome"></div>
      <div class="field"><label for="f-tel">Telefone</label><input id="f-tel" name="telefone" type="tel" autocomplete="tel" inputmode="tel" required placeholder="(47) 90000-0000"></div>
    </div>
    <div class="row">
      <div class="field"><label for="f-cidade">Cidade</label><select id="f-cidade" name="cidade" required><option value="">Selecione</option>{city_opts}</select></div>
      <div class="field"><label for="f-servico">Serviço</label><select id="f-servico" name="servico" required><option value="">Selecione</option>{svc_opts}</select></div>
    </div>
    <div class="field"><label for="f-msg">Mensagem <span style="font-weight:500;color:var(--on-dark-3)">(opcional)</span></label><textarea id="f-msg" name="mensagem" placeholder="Tipo de imóvel, tamanho aproximado, data desejada…"></textarea></div>
    <button class="btn btn-primary" type="submit">{WA_SVG}Enviar pelo WhatsApp</button>
    <p class="note">Seus dados não ficam salvos no site: eles vão direto para a conversa no WhatsApp. Veja a <a href="#privacidade">política de privacidade</a>.</p>
  </form>
</div></section>

<section class="section-privacy" id="privacidade"><div class="container">
  <details class="privacy glass">
    <summary>{ico("shield-check")}Política de privacidade<span class="pm">{ico("chevron-down")}</span></summary>
    <div class="prose-dark">
      <p><b>Quem somos.</b> Este site pertence à PJ Soluções em Limpeza Pós Obra (PJ Limpezas), CNPJ {CO['cnpj']}, de Jaraguá do Sul/SC. Contato: WhatsApp {CO['tel']} e e-mail {CO['email']}.</p>
      <p><b>Formulário.</b> O formulário de orçamento não armazena dados no site. Ao enviar, as informações preenchidas (nome, telefone, cidade, serviço e mensagem) são abertas no seu WhatsApp para que você mesmo envie a mensagem. Os dados recebidos são usados apenas para responder ao pedido, montar o orçamento e agendar o serviço, e não são vendidos nem compartilhados para fins de marketing.</p>
      <p><b>Medição de acesso.</b> O site pode usar o Google Analytics 4, por meio do Google Tag Manager, para medir visitas e cliques. Essas ferramentas usam cookies e coletam dados de navegação de forma agregada; você pode bloquear cookies no seu navegador.</p>
      <p><b>Seus direitos.</b> Nos termos da LGPD (Lei nº 13.709/2018), você pode pedir acesso, correção ou exclusão dos seus dados pelo WhatsApp {CO['tel']}. Última atualização: dezembro de 2026.</p>
    </div>
  </details>
</div></section>
'''
    title = "Limpeza Pós-Obra em Jaraguá do Sul | PJ Limpezas"
    desc = "Especialistas em limpeza pós-obra em Jaraguá do Sul/SC. Nota 4,9 no Google. Atendemos 14 cidades, todos os dias das 07h às 18h. Orçamento pelo WhatsApp (47) 99945-0287."
    return (head(title, desc, ld_graph()) + f'\n<body>\n<div class="atmos" aria-hidden="true"></div>\n{header()}\n<main id="conteudo">{body}</main>\n{footer()}\n'
            f'<script src="assets/js/main.js" defer></script>\n</body>\n</html>\n')

def page_404():
    home = "/" if MODE == "dist" else "index.html"
    body = f'''<section class="hero"><div class="container" style="text-align:center;max-width:720px">
  <span class="eyebrow">{ico("search")}Erro 404</span>
  <h1 class="h1 mt-4">Essa página <span class="grad">não foi encontrada</span></h1>
  <p class="lead mt-5" style="margin-inline:auto">O endereço pode ter mudado. Volte para o início ou fale direto com a PJ Limpezas no WhatsApp.</p>
  <div class="btn-row mt-6" style="justify-content:center">
    <a class="btn btn-primary" href="{wa()}" target="_blank" rel="noopener" data-loc="404">{WA_SVG}Pedir orçamento no WhatsApp</a>
    <a class="btn btn-ghost" href="{home}">{ico("house")}Ir para o início</a>
  </div>
</div></section>'''
    js = asset("assets/js/main.js", True)
    return (head("Página não encontrada | PJ Limpezas", "A página procurada não existe.", None, noindex=True, absolute=True) +
            f'\n<body>\n<div class="atmos" aria-hidden="true"></div>\n{header(home)}\n<main id="conteudo">{body}</main>\n{footer(home)}\n<script src="{js}" defer></script>\n</body>\n</html>\n')

# ---------------------------------------------------------------- arquivos SEO/GEO
def llms_txt():
    L = ["# PJ Limpezas (PJ Soluções em Limpeza Pós Obra)", "",
         "> Empresa de limpeza de Jaraguá do Sul/SC, especialista em limpeza pós-obra, com atendimento residencial e comercial em 14 cidades de Santa Catarina. Nota 4,9 no Google com 107 avaliações. Orçamento individual pelo WhatsApp (47) 99945-0287.", "",
         "## Dados da empresa",
         "- Nome: PJ Limpezas (no Google: \"Limpeza em Jaraguá do Sul - PJ Limpezas\")",
         "- Razão/nome da marca: PJ Soluções em Limpeza Pós Obra",
         f"- CNPJ: {CO['cnpj']}",
         "- Especialidade: limpeza pós-obra",
         "- Cidade-base: Jaraguá do Sul, Santa Catarina, Brasil (empresa de área de atendimento, sem endereço para atendimento presencial)",
         "- Empresa aberta em fevereiro de 2023; empresa de empreendedoras",
         "- WhatsApp e telefone: (47) 99945-0287 — https://wa.me/5547999450287",
         f"- E-mail: {CO['email']}",
         f"- Perfil no Google: {CO['google']}",
         f"- Site: {DOMAIN}/",
         f"- Instagram: {CO['insta']} ({CO['insta_user']})",
         "- Horário: todos os dias, das 07:00 às 18:00, com agendamento",
         "- Fechado: 24/12, 25/12, 31/12 e 01/01",
         "- Pagamento: Pix, cartão e dinheiro",
         "- Orçamento: individual, por obra ou serviço; não há tabela de preços e não é cobrado por metro quadrado",
         "- Avaliações: nota 4,9 no Google, 107 avaliações",
         "- Não faz pintura (trabalha com parceiros para esse serviço)", "",
         f"## Serviços ({DOMAIN}/#servicos)"]
    L += [f"- {n}: {d}" for _, n, _, d in SERVICOS]
    L += ["", "## Cidades atendidas (Santa Catarina)", "- " + ", ".join(CIDADES), "",
          "## Seções da página",
          *[f"- [{t}]({DOMAIN}/#{a})" for a, t in NAV], ""]
    return "\n".join(L)

ROBOTS = "User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in
         ["Googlebot", "Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Bingbot"]) + f"Sitemap: {DOMAIN}/sitemap.xml\n"

SITEMAP = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{DOMAIN}/</loc><lastmod>2026-12-10</lastmod><priority>1.0</priority></url>
</urlset>
'''

HTACCESS = """# PJ Limpezas — landing page (Apache)
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html

RewriteEngine On
# HTTPS + www (domínio oficial: https://www.pjlimpezas.com.br/)
RewriteCond %{HTTPS} off [OR]
RewriteCond %{HTTP_HOST} !^www\\. [NC]
RewriteRule ^ https://www.pjlimpezas.com.br%{REQUEST_URI} [L,R=301]
# index.html -> raiz
RewriteRule ^index\\.html$ / [L,R=301]\n# código-fonte do gerador não é público\nRedirectMatch 404 ^/(_fonte|README\\.md|\\.git)

<Files "llms.txt">
  ForceType text/plain; charset=utf-8
</Files>
<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml text/plain application/json
</IfModule>
<IfModule mod_expires.c>
  ExpiresActive On
  ExpiresByType text/html "access plus 0 seconds"
  ExpiresByType text/css "access plus 1 month"
  ExpiresByType application/javascript "access plus 1 month"
  ExpiresByType image/webp "access plus 6 months"
  ExpiresByType image/png "access plus 6 months"
  ExpiresByType image/jpeg "access plus 6 months"
  ExpiresByType font/woff2 "access plus 1 year"
</IfModule>
<IfModule mod_headers.c>
  Header always set X-Content-Type-Options "nosniff"
  Header always set Referrer-Policy "strict-origin-when-cross-origin"
  Header always set Strict-Transport-Security "max-age=31536000"
</IfModule>
"""

# ---------------------------------------------------------------- build
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full) or OUT, exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
write("index.html", landing())
write("404.html", page_404())
if MODE == "dist":
    write("sitemap.xml", SITEMAP); write("robots.txt", ROBOTS); write("llms.txt", llms_txt()); write(".htaccess", HTACCESS)
print(f"{OUT}: ok")
