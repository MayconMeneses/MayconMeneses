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
    {text(68, 53, "~/maycon  ·  github profile", 13, MUTED, 500, family="monospace")}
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
    w, h = 880, 230
    body = f"""
    <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
    {text(28, 46, "Gosto de pegar um problema real e construir a solução por partes:", 18, TEXT, 600)}
    {text(28, 75, "modelagem dos dados, API, interface e testes.", 18, TEXT, 600)}
    <line x1="28" y1="101" x2="852" y2="101" stroke="{BORDER}"/>
    <circle cx="36" cy="132" r="4" fill="{BLUE}"/>
    {text(54, 137, "FORMAÇÃO", 11, BLUE, 700, family="monospace")}
    {text(190, 137, "Análise e Desenvolvimento de Sistemas · UniFatecie", 15, TEXT)}
    <circle cx="36" cy="166" r="4" fill="{PURPLE}"/>
    {text(54, 171, "FOCO", 11, PURPLE, 700, family="monospace")}
    {text(190, 171, "Backend, aplicações web e bancos relacionais", 15, TEXT)}
    <circle cx="36" cy="200" r="4" fill="{GREEN}"/>
    {text(54, 205, "BUSCANDO", 11, GREEN, 700, family="monospace")}
    {text(190, 205, "Oportunidade Júnior em desenvolvimento", 15, TEXT)}
    """
    save("about.svg", svg(w, h, body, "Sobre Maycon"))

def project_card(slug, title, category, description, stack, status, color):
    w, h = 430, 190
    status_width = max(92, len(status) * 7 + 24)
    lines = wrap(description, 49)[:3]
    pieces = [
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        f'<rect x="1" y="1" width="4" height="{h-2}" rx="2" fill="{color}"/>',
        text(22, 28, category.upper(), 10, color, 700, family="monospace"),
        text(22, 61, title, 23, TEXT, 700),
        f'<rect x="{w-status_width-18}" y="15" width="{status_width}" height="22" rx="11" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".45"/>',
        text(w-status_width/2-18, 30, status, 9, color, 700, "middle", "monospace"),
    ]
    for index, line in enumerate(lines):
        pieces.append(text(22, 93 + index * 20, line, 13, MUTED, 400))
    # Chips compactos, sem deixar a linha ultrapassar a largura do card.
    x = 22
    for item in stack:
        chip_w = len(item) * 6.3 + 20
        if x + chip_w > w - 18:
            break
        pieces.append(f'<rect x="{x}" y="153" width="{chip_w:.0f}" height="22" rx="11" fill="{color}" fill-opacity=".09" stroke="{color}" stroke-opacity=".28"/>')
        pieces.append(text(x + chip_w/2, 168, item, 10, color, 600, "middle", "monospace"))
        x += chip_w + 7
    save(f"projects/{slug}.svg", svg(w, h, "".join(pieces), f"{title} — {description}"))

PROJECTS = [
    ("comandiva", "Comandiva", "SaaS · Restaurantes",
     "Cardápio digital, pedidos, painel de operação, fila da cozinha e mesas com QR Code.",
     ["React", "TypeScript", "Node.js"], "PUBLICADO", GREEN),
    ("dashboard", "Dashboard Universal", "Desktop · Dados",
     "Importa planilhas e arquivos geográficos e transforma os dados em gráficos, mapas e relatórios.",
     ["React", "Electron", "SQLite"], "PUBLICADO", BLUE),
    ("agropulso", "AgroPulso", "PWA · Campo",
     "Caderno digital para registros de safras, atividades, despesas e colheitas, inclusive offline.",
     ["PWA", "TypeScript", "SQLite"], "DEMO", GREEN),
    ("reparo360", "Reparo360", "Gestão · Assistência técnica",
     "Ordens de serviço, orçamentos, acompanhamento por QR Code e controle multiempresa.",
     ["React", "Fastify", "PostgreSQL"], "EM DESENVOLVIMENTO", ORANGE),
    ("clinica-one", "Clínica One", "Sistema · Clínicas",
     "Projeto demonstrativo para gestão clínica, com permissões, auditoria e isolamento entre empresas.",
     ["React", "Fastify", "PostgreSQL"], "DEMONSTRAÇÃO", PURPLE),
    ("delivery", "Delivery", "Backend · Rotas",
     "Gestão de entregas com API em Go, interface Vue e planejamento de rotas.",
     ["Go", "Vue 3", "PostGIS"], "EM DESENVOLVIMENTO", BLUE),
    ("jarvis", "JARVIS", "Desktop · Assistente",
     "Assistente pessoal para Windows, com Python, SQLite, voz e integração com IA.",
     ["Python", "SQLite", "IA"], "PROJETO PESSOAL", PINK),
    ("nebulance", "Nebulance", "Godot · Jogos",
     "Protótipo de jogo em Godot, ainda na fase de experimentação e graybox.",
     ["Godot", "GDScript"], "PROTÓTIPO", PURPLE),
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
    section("atividade", "04", "Atividade")
    section("formacao", "05", "Formação")
    section("contato", "06", "Contato")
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
    save("contributions-3d.svg", contributions_3d(data))
    print("Arquivos do perfil gerados.")

if __name__ == "__main__":
    main()
