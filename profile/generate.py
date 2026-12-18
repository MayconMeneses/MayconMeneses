"""Gera os SVGs do perfil e, quando há token, coleta as estatísticas do GitHub.

Execução local:
    python profile/generate.py

Para incluir dados de repositórios privados, configure METRICS_TOKEN no ambiente.
O script não grava nomes de repositórios privados nos SVGs.
"""
from datetime import datetime, timedelta, timezone, date
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
import json
import math
import os

ROOT = Path(__file__).parent
PROJECTS_DIR = ROOT / "projects"
BG = "#0b1020"
PANEL = "#111a2e"
PANEL_2 = "#17233b"
BORDER = "#263752"
TEXT = "#e7eefb"
MUTED = "#91a4c2"
PURPLE = "#8b7cff"
BLUE = "#38bdf8"
GREEN = "#4ade80"
ORANGE = "#fb923c"
PINK = "#f472b6"

def esc(value):
    return escape(str(value), quote=True)

def text(x, y, value, size=16, color=TEXT, weight=400, anchor="start", family="Arial, sans-serif"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(value)}</text>')

def svg(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img"><title>{esc(title)}</title>{body}</svg>')

def save(name, content):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def wrap(value, limit):
    words, lines, line = value.split(), [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if len(candidate) > limit and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines

def header():
    w, h = 1200, 300
    body = f"""
    <defs>
      <linearGradient id="accent" x1="0" x2="1">
        <stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/>
      </linearGradient>
      <radialGradient id="glow"><stop stop-color="{PURPLE}" stop-opacity=".24"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
      <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
        <path d="M28 0H0V28" fill="none" stroke="{BLUE}" stroke-opacity=".07"/>
      </pattern>
    </defs>
    <rect width="{w}" height="{h}" rx="16" fill="{BG}"/>
    <rect width="{w}" height="{h}" rx="16" fill="url(#grid)"/>
    <ellipse cx="170" cy="50" rx="360" ry="250" fill="url(#glow)"/>
    <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{BORDER}"/>
    <circle cx="52" cy="48" r="5" fill="{GREEN}">
      <animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    {text(68, 53, "~/maycon  ·  perfil profissional", 13, MUTED, 500, family="monospace")}
    {text(58, 145, "Maycon Meneses", 66, TEXT, 800)}
    <rect x="60" y="164" width="180" height="4" rx="2" fill="url(#accent)"/>
    {text(60, 205, "DESENVOLVEDOR FULL STACK JÚNIOR", 18, BLUE, 700, family="monospace")}
    {text(60, 242, "Sistemas web  ·  APIs  ·  Dados", 17, MUTED, 400)}
    <rect x="705" y="54" width="438" height="194" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
    <path d="M705 66a12 12 0 0 1 12-12h414a12 12 0 0 1 12 12v24H705z" fill="{PANEL_2}"/>
    <circle cx="726" cy="72" r="5" fill="#fb7185"/><circle cx="744" cy="72" r="5" fill="#fbbf24"/><circle cx="762" cy="72" r="5" fill="{GREEN}"/>
    {text(924, 77, "maycon.ts", 12, MUTED, 500, "middle", "monospace")}
    {text(735, 121, "const", 15, PURPLE, 700, family="monospace")}
    {text(790, 121, "maycon = {", 15, TEXT, 500, family="monospace")}
    {text(758, 153, "foco:", 14, BLUE, 600, family="monospace")}
    {text(824, 153, '"backend e full stack",', 14, GREEN, 500, family="monospace")}
    {text(758, 184, "stack:", 14, BLUE, 600, family="monospace")}
    {text(824, 184, '["TypeScript", "Go", "SQL"],', 14, GREEN, 500, family="monospace")}
    {text(758, 215, "fazendo:", 14, BLUE, 600, family="monospace")}
    {text(824, 215, '"projetos que resolvem problemas"', 13, GREEN, 500, family="monospace")}
    {text(735, 236, "};", 15, PURPLE, 700, family="monospace")}
    <rect x="60" y="270" width="1080" height="2" rx="1" fill="{BORDER}"/>
    <rect x="60" y="270" width="260" height="2" rx="1" fill="url(#accent)">
      <animate attributeName="x" values="60;880;60" dur="8s" repeatCount="indefinite"/>
    </rect>
    """
    save("header.svg", svg(w, h, body, "Maycon Meneses — Desenvolvedor Full Stack Júnior"))

def section(name, number, label):
    w, h = 880, 48
    body = f"""
    <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="9" fill="{PANEL}" stroke="{BORDER}"/>
    <rect x="0" y="10" width="4" height="28" rx="2" fill="{PURPLE}"/>
    {text(22, 30, number, 12, PURPLE, 700, family="monospace")}
    {text(66, 30, "$", 14, GREEN, 700, family="monospace")}
    {text(86, 30, label, 14, TEXT, 700, family="monospace")}
    {text(856, 30, name.upper(), 10, MUTED, 500, "end", "monospace")}
    """
    save(f"title-{name}.svg", svg(w, h, body, label))

def about():
    w, h = 1200, 475
    body = f"""
    <defs>
      <linearGradient id="about-accent" x1="0" x2="1"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
      <pattern id="about-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{BLUE}" stroke-opacity=".055"/></pattern>
      <radialGradient id="about-glow"><stop stop-color="{PURPLE}" stop-opacity=".18"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="{w}" height="{h}" rx="16" fill="{BG}"/><rect width="{w}" height="{h}" rx="16" fill="url(#about-grid)"/>
    <ellipse cx="95" cy="25" rx="500" ry="350" fill="url(#about-glow)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{BORDER}"/>
    <rect x="0" y="32" width="4" height="42" rx="2" fill="url(#about-accent)"/>
    {text(28, 43, "IDENTIDADE / PERFIL", 11, BLUE, 700, family="monospace")}
    {text(28, 83, "Do processo ao sistema.", 27, TEXT, 700)}
    <line x1="28" y1="105" x2="820" y2="105" stroke="{BORDER}"/>
    {text(28, 137, "Sou Desenvolvedor Full Stack Júnior e estudante de Análise e", 15, TEXT, 500)}
    {text(28, 160, "Desenvolvimento de Sistemas. Desenvolvo sistemas de gestão,", 15, TEXT, 500)}
    {text(28, 183, "aplicações web e desktop, APIs e ferramentas orientadas a dados,", 15, TEXT, 500)}
    {text(28, 204, "com modelagem, regras de negócio, implementação, testes e automação.", 13, GREEN, 600)}
    <line x1="28" y1="221" x2="820" y2="221" stroke="{BORDER}" stroke-opacity=".7"/>
    {text(28, 251, "Atuo no setor público desde 2016; fui Agente de Combate às", 14, TEXT, 500)}
    {text(28, 274, "Endemias até 2026. Em 2026, tornei-me Supervisor do Setor de", 14, TEXT, 500)}
    {text(28, 297, "Endemias de Croatá, coordenando 15 profissionais, organizando", 14, GREEN, 600)}
    {text(28, 320, "áreas e campanhas e acompanhando dados de campo.", 14, TEXT, 500)}
    {text(28, 343, "Essa trajetória fortalece minha visão de processos, análise de dados e liderança.", 13, MUTED, 500)}
    <rect x="850" y="32" width="322" height="410" rx="13" fill="{PANEL}" stroke="{BORDER}"/>
    <path d="M850 45a13 13 0 0 1 13-13h296a13 13 0 0 1 13 13v29H850z" fill="{PANEL_2}"/>
    <circle cx="872" cy="53" r="4" fill="#fb7185"/><circle cx="887" cy="53" r="4" fill="#fbbf24"/><circle cx="902" cy="53" r="4" fill="{GREEN}"/>
    {text(1011, 57, "FLUXO DE DESENVOLVIMENTO", 10, MUTED, 700, "middle", "monospace")}
    <path d="M888 127V357" stroke="{BORDER}" stroke-width="2" stroke-dasharray="4 6"/>
    <circle cx="888" cy="125" r="17" fill="{BLUE}" fill-opacity=".14" stroke="{BLUE}"/>{text(888, 131, "DB", 11, BLUE, 700, "middle", "monospace")}
    {text(919, 121, "DADOS", 12, BLUE, 700, family="monospace")}{text(919, 142, "Modelo e estrutura", 12, MUTED)}
    <circle cx="888" cy="207" r="17" fill="{PURPLE}" fill-opacity=".14" stroke="{PURPLE}"/>{text(888, 213, "API", 10, PURPLE, 700, "middle", "monospace")}
    {text(919, 203, "BACKEND", 12, PURPLE, 700, family="monospace")}{text(919, 224, "Regras e integrações", 12, MUTED)}
    <circle cx="888" cy="289" r="17" fill="{GREEN}" fill-opacity=".14" stroke="{GREEN}"/>{text(888, 295, "UI", 11, GREEN, 700, "middle", "monospace")}
    {text(919, 285, "INTERFACE", 12, GREEN, 700, family="monospace")}{text(919, 306, "Fluxos de uso", 12, MUTED)}
    <circle cx="888" cy="371" r="17" fill="{ORANGE}" fill-opacity=".14" stroke="{ORANGE}"/>{text(888, 377, "QA", 11, ORANGE, 700, "middle", "monospace")}
    {text(919, 367, "TESTES", 12, ORANGE, 700, family="monospace")}{text(919, 388, "Verificação e ajustes", 12, MUTED)}
    <rect x="28" y="451" width="1144" height="2" rx="1" fill="{BORDER}"/><rect x="28" y="451" width="235" height="2" rx="1" fill="url(#about-accent)"/>
    """
    save("about.svg", svg(w, h, body, "Sobre Maycon Meneses — desenvolvimento Full Stack e coordenação operacional"))

def project_card(slug, title, category, description, stack, status, color):
    w, h = 430, 270
    status_width = max(92, min(154, len(status) * 6.2 + 20))
    lines = wrap(description, 58)[:5]
    pieces = [
        f'<defs><linearGradient id="card-accent" x1="0" x2="1"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient><pattern id="card-grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{BLUE}" stroke-opacity=".035"/></pattern></defs>',
        f'<rect width="{w}" height="{h}" rx="12" fill="{PANEL}"/><rect width="{w}" height="{h}" rx="12" fill="url(#card-grid)"/>',
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="none" stroke="{BORDER}"/><rect x="1" y="1" width="4" height="{h-2}" rx="2" fill="url(#card-accent)"/>',
        text(22, 27, category.upper(), 9.5, color, 700, family="monospace"), text(22, 59, title, 22, TEXT, 700),
        f'<rect x="{w-status_width-18:.1f}" y="14" width="{status_width:.1f}" height="22" rx="11" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".45"/>',
        text(w-status_width/2-18, 29, status, 8.5, color, 700, "middle", "monospace"),
    ]
    for index, line in enumerate(lines):
        pieces.append(text(22, 86 + index * 14.3, line, 10.8, MUTED, 400))
    pieces.append(f'<line x1="22" y1="160" x2="{w-18}" y2="160" stroke="{BORDER}"/>')
    pieces.append(text(22, 177, "STACK / ENGENHARIA", 8.5, BLUE, 700, family="monospace"))
    x, chip_y = 22, 185
    for item in stack[:10]:
        chip_width = min(102, max(42, len(item) * 5.0 + 16))
        if x + chip_width > w - 18:
            x, chip_y = 22, chip_y + 25
        if chip_y > 236:
            break
        pieces.append(f'<rect x="{x:.1f}" y="{chip_y}" width="{chip_width:.1f}" height="19" rx="9.5" fill="{color}" fill-opacity=".09" stroke="{color}" stroke-opacity=".30"/>')
        pieces.append(text(x + chip_width/2, chip_y + 13, item, 8.1, color, 600, "middle", "monospace"))
        x += chip_width + 6
    save(f"projects/{slug}.svg", svg(w, h, "".join(pieces), f"{title} — {description}"))

PROJECTS = [
    ("comandiva", "Comandiva", "SaaS · Restaurantes",
     "Plataforma de gestão e pedidos com cardápio digital, mesas por QR Code, fluxo de cozinha, painel operacional e pagamentos Pix e cartão online.",
     ["React", "TypeScript", "Node.js", "Express", "tRPC", "Drizzle ORM", "MySQL/MariaDB", "Docker", "Object Storage S3"], "PUBLICADO", GREEN),
    ("dashboard", "Dashboard Universal", "Desktop · Dados",
     "Importa planilhas e arquivos geográficos, organiza dados em gráficos e mapas e gera relatórios em PDF. Também exporta painel compartilhável em HTML; mais de 140 testes automatizados com Vitest, verificações de tipos, lint e CI.",
     ["React", "TypeScript", "Vite", "Node.js", "Fastify", "SQLite", "Chart.js", "Leaflet", "Electron", "Vitest"], "PUBLICADO", BLUE),
    ("tecnocel", "TecnoCel", "SaaS · Assistência técnica",
     "Sistema multiempresa para lojas de celulares, em uso por cliente, com clientes, aparelhos, ordens de serviço, orçamentos, financeiro e garantias.",
     ["PHP 8.5", "Laravel 13", "PostgreSQL 18", "Node.js 24", "Docker", "Pest", "Larastan", "Pint"], "EM USO POR CLIENTE", GREEN),
    ("jarvis", "JARVIS", "Desktop · Assistente IA",
     "Assistente pessoal para Windows com provedores de LLMs, roteamento entre modelos, servidor MCP próprio, memória contextual com RAG, modelos locais e transcrição de voz com Whisper. Ações sensíveis no computador, e-mails ou código exigem aprovação humana.",
     ["Python", "SQLite", "MCP", "Claude Code", "Gemini", "Modelos locais", "faster-whisper", "Automação Windows"], "PROJETO PESSOAL", PINK),
    ("solarclub", "SolarClub", "SaaS · Energia solar",
     "SaaS comercial e operacional para integradoras solares, com clientes, oportunidades, propostas, documentos e projetos. Isolamento entre empresas no PostgreSQL com RLS e cobertura de testes.",
     ["Go / Chi", "PGX v5", "SQLC", "Goose", "River", "PostgreSQL 18", "Vue 3 / TypeScript", "OpenAPI / SSE", "Playwright / Vitest"], "EM DESENVOLVIMENTO", PURPLE),
    ("delivery", "Delivery", "Plataforma · Pedidos e entregas",
     "Plataforma multiempresa para estabelecimentos gerenciarem pedidos, entregadores e entregas, com recursos geográficos e planejamento de rotas.",
     ["Go", "PostgreSQL", "PostGIS", "Vue 3", "TypeScript", "Leaflet", "Docker", "Testes automatizados"], "EM DESENVOLVIMENTO", BLUE),
    ("agropulso", "AgroPulso", "PWA · Campo",
     "PWA de caderno digital de campo, com registros de atividades e funcionamento offline. Disponível para demonstração; validação em campo ainda pendente.",
     ["PWA", "TypeScript", "Offline-first", "SQLite"], "DEMONSTRAÇÃO", GREEN),
    ("reparo360", "Reparo360", "Gestão · Assistência técnica",
     "Sistema de gestão de assistência técnica com ordens de serviço, orçamentos, acompanhamento por QR Code e isolamento multiempresa. Em validação técnica.",
     ["React", "Fastify", "PostgreSQL", "RLS", "Multi-tenant", "QR Code"], "VALIDAÇÃO TÉCNICA", ORANGE),
    ("clinica-one", "Clínica One", "Sistema · Clínicas",
     "Projeto demonstrativo de gestão clínica, com permissões, auditoria e RLS. Integrações externas permanecem simuladas; não deve receber dados reais de pacientes.",
     ["React", "Fastify", "PostgreSQL", "RLS", "RBAC", "Auditoria"], "DEMONSTRAÇÃO", PURPLE),
    ("nebulance", "Nebulance", "Godot · Jogos",
     "Protótipo experimental de jogo desenvolvido com Godot.",
     ["Godot", "GDScript"], "PROTÓTIPO", PURPLE),
    ("portfolio", "Portfólio", "Web · Portfólio",
     "Site pessoal para apresentar projetos e informações profissionais.",
     ["React", "TypeScript", "Express"], "PUBLICADO", BLUE),
]

def gql(query, variables, token):
    payload = json.dumps({"query": query, "variables": variables}).encode()
    request = Request("https://api.github.com/graphql", data=payload, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "MayconMeneses-profile-generator",
    })
    with urlopen(request, timeout=45) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(str(result["errors"]))
    return result["data"]

def collect_metrics():
    token = os.getenv("METRICS_TOKEN")
    login = os.getenv("GH_USER", "MayconMeneses")
    if not token:
        return None
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=365)
    contribution_query = """
    query($login:String!, $from:DateTime!, $to:DateTime!) {
      user(login:$login) {
        contributionsCollection(from:$from, to:$to) {
          totalCommitContributions
          totalPullRequestContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }"""
    contributions = gql(contribution_query, {
        "login": login, "from": start.isoformat(), "to": now.isoformat()
    }, token)["user"]["contributionsCollection"]

    repositories_query = """
    query($login:String!, $cursor:String) {
      user(login:$login) {
        repositories(first:100, after:$cursor, ownerAffiliations:[OWNER], isFork:false) {
          pageInfo { hasNextPage endCursor }
          nodes {
            languages(first:10, orderBy:{field:SIZE, direction:DESC}) {
              edges { size node { name color } }
            }
          }
        }
      }
    }"""
    language_bytes = {}
    colors = {}
    repo_count = 0
    cursor = None
    while True:
        result = gql(repositories_query, {"login": login, "cursor": cursor}, token)
        page = result["user"]["repositories"]
        repo_count += len(page["nodes"])
        for repo in page["nodes"]:
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                language_bytes[name] = language_bytes.get(name, 0) + edge["size"]
                colors[name] = edge["node"]["color"] or MUTED
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    calendar = []
    for week in contributions["contributionCalendar"]["weeks"]:
        calendar.append([(d["date"], d["contributionCount"]) for d in week["contributionDays"]])
    total_bytes = sum(language_bytes.values()) or 1
    languages = sorted(
        [(name, colors[name], amount * 100 / total_bytes) for name, amount in language_bytes.items()],
        key=lambda item: item[2], reverse=True
    )
    return {
        "contributions": contributions["contributionCalendar"]["totalContributions"],
        "commits": contributions["totalCommitContributions"],
        "pull_requests": contributions["totalPullRequestContributions"],
        "repositories": repo_count,
        "calendar": calendar,
        "languages": languages,
    }

def stats_card(data):
    w, h = 880, 150
    if not data:
        body = (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
                + text(28, 54, "As estatísticas automáticas estão prontas.", 18, TEXT, 700)
                + text(28, 88, "Dados de contribuições e linguagens aparecem após configurar o token do workflow.", 14, MUTED))
        return svg(w, h, body, "Estatísticas do GitHub — aguardando token")
    items = [
        (str(data["contributions"]), "CONTRIBUIÇÕES · 12 MESES", BLUE),
        (str(data["commits"]), "COMMITS", PURPLE),
        (str(data["pull_requests"]), "PULL REQUESTS", GREEN),
        (str(data["repositories"]), "REPOSITÓRIOS", ORANGE),
    ]
    parts = [f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>']
    for i, (number, label, color) in enumerate(items):
        x = 25 + i * 215
        parts.append(f'<rect x="{x}" y="20" width="30" height="4" rx="2" fill="{color}"/>')
        parts.append(text(x, 80, number, 38, TEXT, 700))
        parts.append(text(x, 111, label, 10, color, 700, family="monospace"))
    return svg(w, h, "".join(parts), "Resumo de atividade no GitHub")

LANGUAGE_ICON_FILES = {
    "TypeScript": "typescript.svg",
    "HTML": "html.svg",
    "HTML5": "html.svg",
    "Python": "python.svg",
    "PHP": "php.svg",
    "JavaScript": "javascript.svg",
    "Go": "go.svg",
    "GDScript": "godot.svg",  # símbolo do Godot; não há ícone Devicon específico para GDScript
    "Godot": "godot.svg",
    "Vue": "vue.svg",
    "Vue.js": "vue.svg",
    "Java": "java.svg",
    "C": "c.svg",
}


def language_icon_markup(name, x, y, size):
    """Incorpora o SVG do ícone ao card, sem depender de imagens externas."""
    filename = LANGUAGE_ICON_FILES.get(name)
    icon_path = ROOT / "icons" / filename if filename else None

    if icon_path and icon_path.exists():
        raw = icon_path.read_text(encoding="utf-8").strip()
        close = raw.find(">")
        end = raw.rfind("</svg>")
        if raw.startswith("<svg") and close > 0 and end > close:
            opening = raw[:close + 1]
            opening = opening.replace(
                "<svg",
                f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}"',
                1,
            )
            return opening + raw[close + 1:end] + "</svg>"

    # Ícone neutro para linguagens ainda sem um SVG próprio na pasta.
    cx, cy = x + size / 2, y + size / 2
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size/2:.1f}" '
        f'fill="{PANEL_2}" stroke="{BORDER}"/>'
        + text(cx, cy + 7, "</>", 19, BLUE, 700, "middle", "monospace")
    )


def languages_card(data):
    w, h = 880, 176
    parts = [f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>']
    parts.append(text(24, 29, "LINGUAGENS MAIS PRESENTES NOS REPOSITÓRIOS", 11, PURPLE, 700, family="monospace"))

    if not data or not data["languages"]:
        parts.append(text(24, 88, "Aguardando acesso aos dados de linguagens dos repositórios.", 14, MUTED))
        return svg(w, h, "".join(parts), "Linguagens dos repositórios")

    selected = data["languages"][:8]
    bar_x, bar_y, bar_w = 24, 43, 832
    parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="9" rx="4.5" fill="{BORDER}"/>')
    current_x = bar_x
    for name, color, pct in selected:
        segment = bar_w * pct / 100
        parts.append(
            f'<rect x="{current_x:.1f}" y="{bar_y}" width="{segment:.1f}" height="9" fill="{color}"/>'
        )
        current_x += segment

    cell_width = bar_w / len(selected)
    icon_size = 44
    icon_y = 65
    for index, (name, color, pct) in enumerate(selected):
        center_x = bar_x + cell_width * (index + 0.5)
        parts.append(language_icon_markup(name, center_x - icon_size / 2, icon_y, icon_size))
        parts.append(text(center_x, 132, name, 12, TEXT, 600, "middle"))
        parts.append(text(center_x, 153, f"{pct:.1f}%", 11, MUTED, 500, "middle", "monospace"))

    return svg(w, h, "".join(parts), "Linguagens mais presentes nos repositórios públicos e privados")

TECH_ICON_FILES = {
    "TypeScript": "typescript.svg",
    "JavaScript": "javascript.svg",
    "Node.js": "nodejs.svg",
    "React": "react.svg",
    "Fastify": "fastify.svg",
    "Express": "express.svg",
    "SQL": "sql.svg",
    "PostgreSQL": "postgresql.svg",
    "SQLite": "sqlite.svg",
    "Docker": "docker.svg",
    "Go": "go.svg",
    "Vue 3": "vue.svg",
    "Python": "python.svg",
    "PHP": "php.svg",
    "Laravel": "laravel.svg",
    "Electron": "electron.svg",
    "Chart.js": "chartjs.svg",
    "Leaflet": "leaflet.svg",
    "Playwright": "playwright.svg",
    "Vitest": "vitest.svg",
}


def technology_icon_markup(name, x, y, size):
    """Incorpora o logo SVG local para não depender de CDN no README."""
    filename = TECH_ICON_FILES.get(name)
    icon_path = ROOT / "icons" / filename if filename else None
    if icon_path and icon_path.exists():
        raw = icon_path.read_text(encoding="utf-8").strip()
        close = raw.find(">")
        end = raw.rfind("</svg>")
        if raw.startswith("<svg") and close > 0 and end > close:
            opening = raw[:close + 1]
            opening = opening.replace(
                "<svg",
                f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}"',
                1,
            )
            return opening + raw[close + 1:end] + "</svg>"
    cx, cy = x + size / 2, y + size / 2
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size/2:.1f}" '
        f'fill="{PANEL_2}" stroke="{BORDER}"/>'
        + text(cx, cy + 6, "</>", 16, BLUE, 700, "middle", "monospace")
    )


def technology_card():
    """Painel de stack agrupado por área, com logotipos e chips tecnológicos."""
    w, h = 880, 570
    groups = [
        ("FRONTEND", ["TypeScript", "JavaScript", "React", "Vue 3", "Vite", "HTML", "CSS"]),
        ("BACKEND & APIs", ["Node.js", "Go", "PHP", "Laravel", "Fastify", "Express", "tRPC"]),
        ("DADOS", ["PostgreSQL", "MySQL/MariaDB", "SQLite", "PostGIS", "Drizzle ORM", "SQLC"]),
        ("TESTES & QUALIDADE", ["Vitest", "Playwright", "Pest", "Larastan", "Pint", "GitHub Actions"]),
        ("INFRA & APPS", ["Docker", "Docker Compose", "Electron", "PWA"]),
    ]
    parts = [
        f'<defs><linearGradient id="stack-accent" x1="0" x2="1"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient><pattern id="stack-grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="{BLUE}" stroke-opacity=".035"/></pattern></defs>',
        f'<rect width="{w}" height="{h}" rx="14" fill="{PANEL}"/><rect width="{w}" height="{h}" rx="14" fill="url(#stack-grid)"/>',
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="none" stroke="{BORDER}"/>',
        text(24, 30, "MAPA TECNOLÓGICO / STACK DOS PROJETOS", 11, PURPLE, 700, family="monospace"),
        text(24, 49, "Experiência prática em projetos próprios · profundidade varia por tecnologia", 11, MUTED),
    ]
    accents = [PURPLE, BLUE, GREEN, ORANGE, PURPLE]
    for index, (title, items) in enumerate(groups):
        y = 62 + index * 99
        parts.extend([
            f'<rect x="18" y="{y}" width="844" height="89" rx="10" fill="{PANEL_2}" stroke="{BORDER}"/>',
            f'<rect x="18" y="{y+1}" width="3" height="87" rx="1.5" fill="{accents[index]}"/>',
            text(34, y+27, title, 10, accents[index], 700, family="monospace"),
            text(34, y+48, f"{len(items):02d} TECNOLOGIAS", 8, MUTED, 500, family="monospace"),
            f'<line x1="156" y1="{y+14}" x2="156" y2="{y+75}" stroke="{BORDER}"/>',
        ])
        x, chip_y = 170, y + 28
        for name in items:
            chip_width = max(66, min(126, len(name) * 5.4 + 38))
            if x + chip_width > 850:
                x, chip_y = 170, y + 59
            parts.append(f'<rect x="{x}" y="{chip_y-17}" width="{chip_width}" height="34" rx="8" fill="{PANEL}" stroke="{BORDER}"/>')
            parts.append(technology_icon_markup(name, x+7, chip_y-11, 22))
            parts.append(text(x+35, chip_y+4, name, 8.5, TEXT, 600))
            x += chip_width + 7
    return svg(w, h, "".join(parts), "Tecnologias por área — frontend, backend, dados, qualidade e infraestrutura")

def ai_panel():
    """Painel visual de IA generativa, integrações, agentes e ML aplicado."""
    w, h = 1200, 650
    parts = [
        f"""<defs>
          <linearGradient id="ai-accent" x1="0" x2="1"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
          <pattern id="ai-grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{BLUE}" stroke-opacity=".05"/></pattern>
          <radialGradient id="ai-glow"><stop stop-color="{PURPLE}" stop-opacity=".16"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
        </defs>
        <rect width="{w}" height="{h}" rx="16" fill="{BG}"/><rect width="{w}" height="{h}" rx="16" fill="url(#ai-grid)"/>
        <ellipse cx="210" cy="35" rx="510" ry="250" fill="url(#ai-glow)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{BORDER}"/>""",
        text(28, 40, "IA GENERATIVA / ENGENHARIA DE IA", 11, BLUE, 700, family="monospace"),
        text(28, 82, "IA como ferramenta de engenharia.", 29, TEXT, 700),
        text(28, 110, "Desenvolvimento assistido e integração de modelos em aplicações próprias.", 15, MUTED),
    ]
    def chip(x, y, label, color):
        width = max(64, len(label) * 6.0 + 18)
        return (
            f'<rect x="{x}" y="{y}" width="{width:.0f}" height="23" rx="11.5" fill="{color}" fill-opacity=".10" stroke="{color}" stroke-opacity=".42"/>'
            + text(x + width/2, y + 15.5, label, 8.5, color, 700, "middle", "monospace"),
            width
        )
    parts.extend([
        f'<rect x="28" y="132" width="1144" height="140" rx="13" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<rect x="28" y="145" width="4" height="112" rx="2" fill="url(#ai-accent)"/>',
        text(54, 166, "NO CICLO DE DESENVOLVIMENTO", 11, PURPLE, 700, family="monospace"),
        text(54, 198, "IA generativa e agentes apoiam requisitos, exploração de soluções e planejamento técnico,", 14, TEXT, 500),
        text(54, 222, "implementação, depuração, refatoração, testes e documentação.", 14, TEXT, 500),
        text(54, 252, "As sugestões são revisadas e validadas antes de entrar no código.", 13, GREEN, 600),
        f'<line x1="900" y1="151" x2="900" y2="253" stroke="{BORDER}"/>',
        text(930, 173, "FERRAMENTAS DE APOIO", 10, MUTED, 700, family="monospace"),
    ])
    x = 930
    for label, color in [("CHATGPT", GREEN), ("CLAUDE CODE", PURPLE), ("GEMINI", BLUE)]:
        markup, width = chip(x, 188, label, color)
        parts.append(markup)
        x += width + 4
    parts.append(text(930, 237, "Análise · implementação · revisão", 10, MUTED))
    parts.extend([
        f'<rect x="28" y="292" width="560" height="190" rx="13" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<rect x="28" y="305" width="4" height="164" rx="2" fill="{PURPLE}"/>',
        text(52, 323, "ASSISTENTE PESSOAL / IA MULTIMODEL", 10, PURPLE, 700, family="monospace"),
        text(52, 357, "JARVIS", 24, TEXT, 700),
        text(52, 386, "Roteamento de provedores LLM, servidor MCP próprio, recuperação", 12.5, MUTED),
        text(52, 407, "com RAG e embeddings, modelos locais e voz com faster-whisper.", 12.5, MUTED),
        f'<rect x="612" y="292" width="560" height="190" rx="13" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<rect x="612" y="305" width="4" height="164" rx="2" fill="{BLUE}"/>',
        text(636, 323, "ASSISTENTE OPERACIONAL / PRODUTO", 10, BLUE, 700, family="monospace"),
        text(636, 357, "Comandiva", 24, TEXT, 700),
        text(636, 386, "API da Anthropic no Painel Master para consultar dados", 12.5, MUTED),
        text(636, 407, "operacionais selecionados, com acesso somente leitura.", 12.5, MUTED),
    ])
    x = 52
    for label, color in [("LLMs", PURPLE), ("MCP", BLUE), ("RAG", GREEN), ("EMBEDDINGS", PURPLE), ("MODELOS LOCAIS", BLUE), ("WHISPER", GREEN)]:
        markup, width = chip(x, 444, label, color)
        parts.append(markup)
        x += width + 6
    x = 636
    for label, color in [("ANTHROPIC API", BLUE), ("SOMENTE LEITURA", GREEN), ("DADOS OPERACIONAIS", PURPLE)]:
        markup, width = chip(x, 444, label, color)
        parts.append(markup)
        x += width + 7
    parts.extend([
        f'<rect x="28" y="500" width="1144" height="126" rx="13" fill="{PANEL}" stroke="{BORDER}"/>',
        text(52, 530, "MACHINE LEARNING APLICADO", 11, ORANGE, 700, family="monospace"),
        f'<line x1="390" y1="544" x2="390" y2="610" stroke="{BORDER}"/>',
        f'<line x1="760" y1="544" x2="760" y2="610" stroke="{BORDER}"/>',
        text(52, 566, "MINILM", 14, BLUE, 700, family="monospace"),
        text(52, 590, "Embeddings multilíngues e similaridade semântica.", 11.5, TEXT),
        text(418, 566, "WHISPER", 14, PURPLE, 700, family="monospace"),
        text(418, 590, "Reconhecimento de fala e transcrição local.", 11.5, TEXT),
        text(790, 562, "MODELOS PRÉ-TREINADOS", 10, ORANGE, 700, family="monospace"),
        text(790, 584, "Integração, inferência e avaliação em aplicações;", 10.5, MUTED),
        text(790, 603, "sem declarar treinamento ou fine-tuning próprios.", 10.5, MUTED),
    ])
    save("ai.svg", svg(w, h, "".join(parts), "IA generativa, agentes, LLMs, MCP, RAG e Machine Learning aplicado"))

def contributions_3d(data):
    w, h = 880, 285
    parts = [f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>']
    parts.append(text(24, 32, "CONTRIBUIÇÕES DIÁRIAS · ÚLTIMOS 12 MESES", 11, BLUE, 700, family="monospace"))
    if not data:
        parts.append(text(24, 84, "O calendário aparece após configurar o acesso à API do GitHub.", 14, MUTED))
        return svg(w, h, "".join(parts), "Calendário de contribuições em 3D")
    days = [(day, count) for week in data["calendar"] for day, count in week]
    maximum = max([count for _, count in days] + [1])
    weeks = data["calendar"]
    colors = ["#1c2940", "#31517a", "#426fc0", "#6d66d9", "#a78bfa"]
    # Cada dia é desenhado como um pequeno bloco isométrico.
    for week_index, week in enumerate(weeks):
        for day_index, (day, count) in enumerate(week):
            x = 28 + week_index * 15 + day_index * 2.6
            base_y = 105 + day_index * 8 - week_index * 1.25
            height = 2 if count == 0 else 3 + 28 * math.sqrt(count / maximum)
            level = 0 if count == 0 else min(4, 1 + int(4 * count / maximum))
            color = colors[level]
            shade = colors[max(0, level-1)]
            # face frontal, face lateral e topo
            front = f"{x},{base_y} {x+8},{base_y+4} {x+8},{base_y+4-height} {x},{base_y-height}"
            side = f"{x+8},{base_y+4} {x+11},{base_y} {x+11},{base_y-height-4} {x+8},{base_y+4-height}"
            top = f"{x},{base_y-height} {x+3},{base_y-height-4} {x+11},{base_y-height-4} {x+8},{base_y-height}"
            parts.append(f'<polygon points="{front}" fill="{shade}"/>')
            parts.append(f'<polygon points="{side}" fill="{colors[max(0,level-1)]}"/>')
            parts.append(f'<polygon points="{top}" fill="{color}"><title>{day}: {count} contribuições</title></polygon>')
    parts.append(text(24, 263, "Cada bloco representa um dia; a altura acompanha o número de contribuições.", 10, MUTED))
    return svg(w, h, "".join(parts), "Calendário de contribuições em 3D")

def main():
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    header()
    section("sobre", "01", "Sobre")
    section("projetos", "02", "Projetos")
    section("stack", "03", "Tecnologias")
    section("ia", "04", "IA aplicada")
    section("formacao", "05", "Experiência e formação")
    section("atividade", "06", "Atividade")
    section("contato", "07", "Contato")
    about()
    for project in PROJECTS:
        project_card(*project)

    data = None
    try:
        data = collect_metrics()
    except Exception as error:
        print(f"Não foi possível consultar as estatísticas: {error}")
    save("stats.svg", stats_card(data))
    save("languages.svg", languages_card(data))
    save("stack.svg", technology_card())
    ai_panel()
    save("contributions-3d.svg", contributions_3d(data))
    print("Arquivos do perfil gerados.")

if __name__ == "__main__":
    main()
