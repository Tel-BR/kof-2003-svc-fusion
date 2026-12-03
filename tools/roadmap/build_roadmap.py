#!/usr/bin/env python3
"""Build the roadmap dashboard from the local Markdown tracker.

Reads every wayfinder map (docs/wayfinder/<map>/map.md + tickets/*.md) and every
spec (docs/specs/<feature>/spec.md + issues/*.md), resolves blocking edges and
cross-references, and generates a self-contained HTML dashboard.

The Markdown files are the source of truth. Run from the repository root with
``python tools/roadmap/build_roadmap.py`` and open the generated ``ROADMAP.html``.
Git ignores this file and the copy under ``private/roadmap/``.

_PT-BR: gera o painel a partir dos tickets em Markdown. Abra o ``ROADMAP.html``
na raiz do repositório. Os dois arquivos gerados são ignorados pelo Git._
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = Path(__file__).with_name("template.html")
DEFAULT_OUT = ROOT / "private" / "roadmap" / "roadmap.html"
ROOT_OUT = ROOT / "ROADMAP.html"

FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---[ \t]*\r?\n?", re.S)
LINK_RE = re.compile(r"\]\(([^)\s#]+\.md)(?:#[^)]*)?\)")

KIND_LABEL = {
    "research": "Pesquisa",
    "grilling": "Decisão",
    "task": "Tarefa",
    "prototype": "Protótipo",
    "issue": "Implementação",
}
DONE = {"closed", "wontfix"}
PARALLEL_DOC = "docs/agents/parallel-work.md"
STALE_DAYS = 3  # a claim untouched for longer is shown as possibly abandoned
PARALLEL_LINE = (
    "Pode haver outro agente trabalhando ao mesmo tempo: antes de começar, "
    f"siga {PARALLEL_DOC}."
)

RESOURCE_LABEL = {
    "rehearsal": "Ensaio (candidato e Jogar-Ensaio.cmd)",
    "selection-build": "build aprovado da Seleção",
    "program-rom": "ROM de programa (P) e hooks em src/",
    "graphics-rom": "gráficos (C ROM, Espaço Acrescentado)",
    "sound-rom": "som (M1 e V)",
    "fix-layer": "camada fixa (S1) e HUD",
    "import-tools": "ferramentas de importação (tools/kof2003/import_slot)",
    "docs": "só documentação",
}


def res_label(resource: str) -> str:
    if resource.startswith("spec:"):
        return f"spec {resource[5:]} inteira"
    if resource.startswith("map:"):
        return f"mapa {resource[4:]} (um ticket por vez)"
    return RESOURCE_LABEL.get(resource, resource)


TRACK_DEFS = [
    {
        "id": "code",
        "name": "Código & ROM",
        "rule": "1 agente por subsistema",
        "desc": "Mexe na ROM MVS, hooks em C (src/), gráficos ou som. Exige compilação ou teste no emulador.",
    },
    {
        "id": "selection",
        "name": "Seleção & Ensaio",
        "rule": "1 agente por vez",
        "desc": "Mexe na grade de lutadores, no candidato do Ensaio (Jogar-Ensaio.cmd) ou no importador.",
    },
    {
        "id": "decisions",
        "name": "Decisões (Wayfinder)",
        "rule": "1 por mapa · você na conversa",
        "desc": "Mapas de decisão arquitetural. Precisa de você na conversa para responder às perguntas.",
    },
    {
        "id": "docs",
        "name": "Documentos & Pesquisa",
        "rule": "em paralelo",
        "desc": "Triagem, documentação e pesquisa. Não mexe em ROM nem executáveis; livre para rodar junto.",
    },
]


def track_of(t: dict) -> str:
    res = t.get("resources", [])
    if any(r in ("program-rom", "graphics-rom", "sound-rom", "fix-layer") for r in res):
        return "code"
    if any(r in ("rehearsal", "selection-build", "import-tools") for r in res) or "selection" in t.get("group", ""):
        return "selection"
    if "docs" in res or t.get("kind") == "research":
        return "docs"
    if t.get("source") == "wayfinder":
        return "decisions"
    if any("import" in r or "growth" in r for r in res):
        return "code"
    return "docs"


# --------------------------------------------------------------------------- parsing

def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Tiny YAML subset: `key: value`, inline lists `[a, b]` and block lists."""
    match = FM_RE.match(text)
    if not match:
        return {}, text
    data: dict = {}
    last_key = None
    for line in match.group(1).splitlines():
        item = re.match(r"^\s+-\s*(.*)$", line)
        if item and last_key:
            if not isinstance(data.get(last_key), list):
                data[last_key] = []
            data[last_key].append(unquote(item.group(1)))
            continue
        pair = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if not pair:
            continue
        key, raw = pair.group(1), pair.group(2).strip()
        last_key = key
        if raw.startswith("[") and raw.endswith("]"):
            data[key] = [unquote(x) for x in raw[1:-1].split(",") if x.strip()]
        else:
            data[key] = unquote(raw)
    return data, text[match.end():]


def as_list(value) -> list[str]:
    if isinstance(value, list):
        return [v for v in value if v]
    return [value] if value else []


def section(body: str, *names: str, level: str = "##") -> str:
    """Text under the first heading that starts with one of `names`."""
    for name in names:
        pat = re.compile(
            rf"^{level}[ \t]+{re.escape(name)}[^\n]*\n(.*?)(?=^#{{2,{len(level)}}}[ \t]|\Z)",
            re.S | re.M | re.I,
        )
        match = pat.search(body)
        if match:
            return match.group(1)
    return ""


def clean(text: str, limit: int = 0) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"(?m)^\s*[-*]\s+", "• ", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip().strip("_").strip()
    if limit and len(text) > limit:
        cut = text[:limit].rsplit(" ", 1)[0]
        text = cut.rstrip(",.;:") + "…"
    return text


def pt_inline(sec: str) -> str:
    """The `_PT-BR: ..._` paragraph inside a section, if any."""
    match = re.search(
        r"_PT-BR:?[ \t]*([^_\s].*?)_(?=[ \t]*(?:\[|\r?\n|\Z))", sec, re.S
    )
    return match.group(1) if match else ""


def first_paragraph(sec: str, min_len: int = 0) -> str:
    """First paragraph before any `_PT-BR` block; joins more until `min_len` chars."""
    english = re.split(r"_PT-BR", sec, maxsplit=1)[0]
    out: list[str] = []
    for para in re.split(r"\r?\n[ \t]*\r?\n", english):
        para = para.strip()
        if para and not para.startswith(("#", "<!--", "---")):
            out.append(para)
            if sum(len(p) for p in out) >= min_len:
                break
    return "\n\n".join(out)


def excerpt(body: str, en_names: tuple, pt_names: tuple, limit: int = 520) -> str:
    """Portuguese summary of a section, falling back to the English text."""
    if pt_names:
        pt_sec = section(body, *pt_names)
        if pt_sec.strip():
            return clean(first_paragraph(pt_sec) or pt_sec, limit)
    sec = section(body, *en_names)
    if not sec.strip():
        return ""
    return clean(pt_inline(sec) or first_paragraph(sec), limit)


def resolution(body: str) -> str:
    pt = section(body, "Resolução", "Resolucao", level="###") or section(
        body, "Resolução", "Resolucao"
    )
    if pt.strip():
        return clean(first_paragraph(pt, 240) or pt, 700)
    sec = ""
    for lvl in ("##", "###"):
        match = re.search(
            rf"^{lvl}[ \t][^\n]*Resolution[^\n]*\n(.*?)(?=^#{{2,{len(lvl)}}}[ \t]|\Z)",
            body,
            re.S | re.M,
        )
        if match:
            sec = match.group(1)
            break
    if not sec.strip():
        return ""
    return clean(pt_inline(sec) or first_paragraph(sec, 240), 700)


def acceptance(body: str) -> tuple[int, int]:
    sec = section(body, "Acceptance criteria", "Critérios de aceite")
    english = re.split(r"_PT-BR", sec, maxsplit=1)[0]
    done = len(re.findall(r"(?m)^\s*[-*] \[[xX]\]", english))
    todo = len(re.findall(r"(?m)^\s*[-*] \[ \]", english))
    return done, done + todo


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def resolve_link(src: Path, target: str) -> str | None:
    try:
        return rel((src.parent / target).resolve())
    except ValueError:
        return None


# --------------------------------------------------------------------------- status

def derive_status(fm: dict, accept: tuple[int, int], has_resolution: bool) -> tuple[str, bool]:
    """Return (status, inferred). Status is open, doing, closed or wontfix.

    Spec issues written before the `status:` field existed carry no status, so it is
    inferred from the acceptance checkboxes (all ticked = closed) and flagged.
    """
    triage = str(fm.get("triage", "")).strip().lower()
    status = str(fm.get("status", "")).strip().lower()
    assignee = str(fm.get("assignee", "")).strip()
    done, total = accept
    if triage == "wontfix":
        return "wontfix", False
    if status == "closed":
        return "closed", False
    inferred = not status
    if inferred:
        if total and done == total:
            return "closed", True
        if has_resolution and not total:
            return "closed", True
    if assignee or (total and 0 < done < total):
        return "doing", inferred
    return "open", inferred


# --------------------------------------------------------------------------- prompts

def ticket_prompt(t: dict) -> str:
    """Pointer prompt in the AGENTS.md style: skill + path, nothing the repo carries.

    Every prompt ends with the parallel-work pointer, because the owner may start any
    ticket while another agent is running.
    """
    if t["status"] in DONE:
        return ""
    path = t["path"]
    if t["source"] == "wayfinder":
        if t["kind"] == "research":
            head = f"/research {path}"
        else:
            head = f"/wayfinder {t['groupPath']}\nResolver o ticket {t['num']}: {path}"
    else:
        triage = t.get("triage", "")
        if triage in ("needs-info", "needs-triage"):
            head = f"/triage {path}"
        elif triage == "ready-for-human":
            head = (
                f"/implement {path}\n"
                "É ready-for-human: faça o que for de agente e me guie, passo a passo, "
                "no que só eu posso fazer."
            )
        else:
            head = f"/implement {path}"

    mode_desc = (
        "Interativo (HITL - acompanhe a conversa para responder a perguntas e decisões)"
        if needs_owner(t)
        else "Autônomo (AFK - o agente executa e valida de ponta a ponta)"
    )
    res_list = t.get("resources", [])
    res_desc = ", ".join(res_label(r) for r in res_list) if res_list else "nenhum (pesquisa livre)"

    context = (
        f"\nTarefa: {t.get('title', '')}\n"
        f"Modo de execução: {mode_desc}\n"
        f"Recursos compartilhados: {res_desc}\n\n"
        "Protocolo em paralelo:\n"
        f"1. Antes de iniciar, confira quem mais está ativo: python tools/roadmap/build_roadmap.py --agora {t.get('id', path)}\n"
        "2. Registre claim no ticket (campo `assignee:` no frontmatter).\n"
        "3. Isole o trabalho conforme docs/agents/parallel-work.md e faça commit apenas dos seus arquivos.\n"
    )
    return f"{head}\n{context}\n{PARALLEL_LINE}"


# --------------------------------------------------------------------------- parallel work

def resources_of(t: dict) -> list[str]:
    """Shared resources a ticket holds while it runs (see docs/agents/parallel-work.md).

    Declared `touches:` wins. Otherwise: research runs on a throwaway branch and holds
    nothing; other wayfinder tickets hold their map (one per map at a time); spec
    issues hold their whole spec.
    """
    if t["touches"]:
        return sorted(set(t["touches"]))
    if t["kind"] == "research":
        return []
    slug = t["group"].split("/", 1)[1]
    return [f"{'map' if t['source'] == 'wayfinder' else 'spec'}:{slug}"]


def needs_owner(t: dict) -> bool:
    return t.get("mode") == "HITL" or t.get("triage") == "ready-for-human"


def worktrees() -> list[dict]:
    found: list[dict] = []
    current: dict = {}
    for line in git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            current = {"path": line[9:].strip()}
            found.append(current)
        elif line.startswith("branch "):
            current["branch"] = line[7:].strip().replace("refs/heads/", "")
        elif line.startswith("prunable"):
            current["prunable"] = True
    return found


def collect_claims(tickets: list[dict]) -> None:
    """Attach `claims` to every open ticket: who has it, in which checkout or worktree.

    A claim is an `assignee:` on a ticket that is not closed. The main checkout's copy is
    already parsed; every other worktree that exists on this disk is read directly, so a
    claim saved in a worktree is visible before it is merged.
    """
    now = dt.datetime.now().timestamp()
    main = ROOT.resolve()
    open_tickets = [t for t in tickets if t["status"] not in DONE]
    for t in tickets:
        t["claims"] = []
    def age(file: Path) -> float:
        return round((now - file.stat().st_mtime) / 86400, 1)

    for t in open_tickets:
        if t["assignee"]:
            t["claims"].append({
                "assignee": t["assignee"], "where": "checkout principal", "branch": "",
                "days": age(ROOT / t["path"]),
            })
    for wt in worktrees():
        path = Path(wt["path"])
        try:
            if wt.get("prunable") or not path.exists() or path.resolve() == main:
                continue
        except OSError:
            continue
        try:
            where = path.resolve().relative_to(main).as_posix()
        except ValueError:
            where = path.as_posix()
        for t in open_tickets:
            copy = path / t["path"]
            if not copy.exists():
                continue
            fm, _ = parse_frontmatter(copy.read_text(encoding="utf-8", errors="replace"))
            assignee = str(fm.get("assignee", "")).strip().strip('"')
            # A worktree cut from an older commit carries the same claim as the main
            # checkout; only a different assignee there is news.
            if assignee and assignee != t["assignee"] and str(fm.get("status", "")).lower() != "closed":
                t["claims"].append({
                    "assignee": assignee,
                    "where": where,
                    "branch": wt.get("branch", ""),
                    "days": age(copy),
                })


def plan_parallel(tickets: list[dict], group_rank: dict[str, int]) -> dict:
    """Which actionable tickets can run together now, and which wait for a resource.

    Greedy: claimed tickets first (they already hold their resources), then tickets in
    progress, then ready ones, in dashboard order. Tickets that need the owner are not
    exclusive of each other; they are listed under `owner` so the owner can pace them.
    """
    for t in tickets:
        t["conflicts"] = []
        t["parallelWith"] = []
    cands = [t for t in tickets if t["state"] in ("ready", "doing")]
    for t in cands:
        for o in cands:
            if o is t:
                continue
            shared = sorted(set(t["resources"]) & set(o["resources"]))
            if shared:
                t["conflicts"].append({"id": o["id"], "shared": shared})
            else:
                t["parallelWith"].append(o["id"])
    order = sorted(
        cands,
        key=lambda t: (
            0 if t["claims"] else 1,
            0 if t["state"] == "doing" else 1,
            group_rank.get(t["group"], 99),
            t["num"],
        ),
    )
    taken: dict[str, str] = {}
    run: list[str] = []
    wait: list[dict] = []
    for t in order:
        clash = next((r for r in t["resources"] if r in taken), None)
        if clash:
            wait.append({"id": t["id"], "after": taken[clash], "resource": clash})
            continue
        for r in t["resources"]:
            taken[r] = t["id"]
        run.append(t["id"])
    by_id = {t["id"]: t for t in cands}
    owner = [i for i in run if by_id[i]["needsOwner"]]

    # Suggested parallel combo:
    combo = []
    seen_tracks = set()
    for tid in run:
        cand = by_id[tid]
        if not cand["needsOwner"]:
            trk = cand.get("track", "code")
            if trk not in seen_tracks:
                seen_tracks.add(trk)
                combo.append({
                    "id": tid,
                    "slot": chr(65 + len([c for c in combo if c["slot"] != "você"])),
                    "kind": "auto",
                })
    for tid in run:
        cand = by_id[tid]
        if cand["needsOwner"]:
            combo.append({"id": tid, "slot": "você", "kind": "interactive"})
            break

    return {"run": run, "owner": owner, "wait": wait, "combo": combo}


def group_prompt(g: dict, tickets: list[dict]) -> str:
    if g["status"] in DONE:
        return ""
    open_ = [t for t in tickets if t["status"] not in DONE]
    if g["type"] == "map":
        if open_:
            return f"/wayfinder {g['path']}\n{PARALLEL_LINE}"
        return f"/to-spec {g['path']}\n{PARALLEL_LINE}"
    if not tickets:
        return f"/to-tickets {g['path']}\n{PARALLEL_LINE}"
    ready = [t for t in open_ if t["state"] == "ready"] or open_
    return ticket_prompt(ready[0]) if ready else ""


# --------------------------------------------------------------------------- model

def short_title(title: str) -> str:
    title = re.sub(r"^(Map|Mapa):\s*", "", title)
    if " / " in title:
        title = title.split(" / ", 1)[1]
        title = re.sub(r"^(Map|Mapa):\s*", "", title)
    return title.strip()


def git(*args: str) -> str:
    try:
        out = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=30,
        )
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def last_touched() -> dict[str, int]:
    """Latest commit time (unix) for every tracker file, from one git log pass."""
    stamps: dict[str, int] = {}
    current = 0
    for line in git("log", "--format=@%ct", "--name-only", "--", "docs/wayfinder", "docs/specs").splitlines():
        if line.startswith("@"):
            current = int(line[1:] or 0)
        elif line.strip() and line not in stamps:
            stamps[line.strip()] = current
    return stamps


def number_of(path: Path) -> str:
    match = re.match(r"^(\d+)", path.stem)
    return match.group(1) if match else path.stem


def load_ticket(path: Path, group: dict) -> dict:
    text = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    wayfinder = group["type"] == "map"
    if wayfinder:
        kind = str(fm.get("label", "")).split(":")[-1] or "task"
        summary = excerpt(body, ("Question",), ("Pergunta",))
    else:
        kind = "issue"
        summary = excerpt(body, ("What to build", "The blocker", "Problem", "Goal"), ("O que construir",))
    res = resolution(body)
    accept = acceptance(body)
    status, inferred = derive_status(fm, accept, bool(res))
    num = str(fm.get("id") or number_of(path)).zfill(2) if wayfinder else number_of(path)
    title = str(fm.get("title") or path.stem)
    title = re.sub(rf"^{re.escape(num)}\s+", "", title)
    return {
        "id": f"{group['id']}/{num}",
        "num": num,
        "group": group["id"],
        "groupPath": group["path"],
        "source": "wayfinder" if wayfinder else "spec",
        "path": rel(path),
        "title": title,
        "kind": kind,
        "kindLabel": KIND_LABEL.get(kind, kind.capitalize()),
        "mode": str(fm.get("mode", "")),
        "triage": str(fm.get("triage", "")),
        "assignee": str(fm.get("assignee", "")).strip().strip('"'),
        "status": status,
        "inferred": inferred,
        "accept": list(accept),
        "summary": summary,
        "resolution": res,
        "research": str(fm.get("research", "")),
        "touches": as_list(fm.get("touches")),
        "_blocked_ids": [x.zfill(2) for x in as_list(fm.get("blocked_by"))] if wayfinder else [],
        "_blocked_links": [
            resolve_link(path, l) for l in LINK_RE.findall(section(body, "Blocked by"))
        ] if not wayfinder else [],
        "_links": [resolve_link(path, l) for l in LINK_RE.findall(body)],
    }


def load_group(kind: str, folder: Path) -> tuple[dict, list[dict]] | None:
    doc = folder / ("map.md" if kind == "map" else "spec.md")
    child_dir = folder / ("tickets" if kind == "map" else "issues")
    if not doc.exists() and not child_dir.exists():
        return None
    fm, body = parse_frontmatter(doc.read_text(encoding="utf-8")) if doc.exists() else ({}, "")
    group = {
        "id": f"{'w' if kind == 'map' else 's'}/{folder.name}",
        "slug": folder.name,
        "type": kind,
        "path": rel(doc) if doc.exists() else rel(folder),
        "title": short_title(str(fm.get("title") or folder.name)),
        "fmStatus": str(fm.get("status", "")).lower(),
        "triage": str(fm.get("triage", "")),
        "summary": excerpt(body, ("Destination",), ()) if kind == "map"
        else excerpt(body, ("Problem Statement", "Problem"), (), 420),
        "decisions": len(re.findall(r"(?m)^\s*-\s*\[", section(body, "Decisions so far"))),
        "_links": [resolve_link(doc, l) for l in LINK_RE.findall(body)] if doc.exists() else [],
    }
    tickets = [load_ticket(p, group) for p in sorted(child_dir.glob("*.md"))] if child_dir.exists() else []
    return group, tickets


def build(root: Path | None = None) -> dict:
    if root is None:
        root = ROOT
    groups: list[dict] = []
    tickets: list[dict] = []
    for kind, base in (("map", root / "docs" / "wayfinder"), ("spec", root / "docs" / "specs")):
        if not base.exists():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            loaded = load_group(kind, folder)
            if loaded:
                groups.append(loaded[0])
                tickets.extend(loaded[1])

    by_id = {t["id"]: t for t in tickets}
    by_path = {t["path"]: t for t in tickets}
    group_by_path = {g["path"]: g for g in groups}
    stamps = last_touched()
    warnings: list[dict] = []

    # Blocking edges -----------------------------------------------------------
    for t in tickets:
        blockers = []
        for bid in t.pop("_blocked_ids"):
            target = f"{t['group']}/{bid}"
            if target in by_id:
                blockers.append(target)
            else:
                warnings.append({"ticket": t["id"], "text": f"blocked_by cita {bid}, que não existe neste mapa."})
        for link in t.pop("_blocked_links"):
            if link in by_path:
                blockers.append(by_path[link]["id"])
        t["blockedBy"] = list(dict.fromkeys(blockers))
        t["blocks"] = []
        t["updated"] = stamps.get(t["path"], 0)
    for t in tickets:
        for b in t["blockedBy"]:
            by_id[b]["blocks"].append(t["id"])

    # Mentions (links that are not blocking edges) -------------------------------
    for t in tickets:
        seen = set(t["blockedBy"]) | {t["id"]}
        mentions = []
        for link in t.pop("_links"):
            other = by_path.get(link)
            if other and other["id"] not in seen:
                mentions.append(other["id"])
                seen.add(other["id"])
        t["mentions"] = mentions
        t["mentionedBy"] = []
    for t in tickets:
        for m in t["mentions"]:
            by_id[m]["mentionedBy"].append(t["id"])

    # Derived state: ready (frontier), doing, blocked, closed, wontfix ------------
    for t in tickets:
        open_blockers = [b for b in t["blockedBy"] if by_id[b]["status"] not in DONE]
        if t["status"] in DONE:
            t["state"] = t["status"]
            if t["status"] == "closed" and open_blockers:
                nums = ", ".join(by_id[b]["num"] for b in open_blockers)
                warnings.append({"ticket": t["id"], "text": f"Fechado, mas depende de {nums} que segue aberto no arquivo."})
        elif t["status"] == "doing":
            t["state"] = "doing"
        else:
            t["state"] = "blocked" if open_blockers else "ready"
        t["openBlockers"] = open_blockers
        if t["inferred"]:
            t["note"] = "Sem campo status: estado inferido pelos critérios de aceite."
        t["resources"] = resources_of(t)
        t["needsOwner"] = needs_owner(t)
        t["track"] = track_of(t)
        t["trackName"] = next((x["name"] for x in TRACK_DEFS if x["id"] == t["track"]), t["track"])
        t["prompt"] = ticket_prompt(t)

    # Live claims in the main checkout and every worktree ------------------------
    collect_claims(tickets)
    for t in tickets:
        if t["claims"] and t["state"] == "ready":
            t["state"] = "doing"
        owners = {c["assignee"] for c in t["claims"]}
        if len(owners) > 1:
            warnings.append({"ticket": t["id"], "text": "Assumido por mais de um agente: " + ", ".join(sorted(owners)) + "."})

    # Groups ---------------------------------------------------------------------
    for g in groups:
        mine = [t for t in tickets if t["group"] == g["id"]]
        g["tickets"] = [t["id"] for t in mine]
        counts = {s: 0 for s in ("ready", "doing", "blocked", "closed", "wontfix")}
        for t in mine:
            counts[t["state"]] += 1
        g["counts"] = counts
        if g["fmStatus"] in ("open", "closed"):
            g["status"] = g["fmStatus"]
        elif g["triage"] == "wontfix":
            g["status"] = "wontfix"
        else:
            g["status"] = "closed" if mine and all(t["status"] in DONE for t in mine) else "open"
        g["updated"] = max([stamps.get(g["path"], 0)] + [t["updated"] for t in mine])
        related = {}
        for link in g.pop("_links"):
            if link in by_path:
                gid = by_path[link]["group"]
            elif link in group_by_path:
                gid = group_by_path[link]["id"]
            else:
                continue
            if gid != g["id"]:
                related[gid] = related.get(gid, 0) + 1
        g["related"] = sorted(related, key=lambda k: -related[k])
        g["prompt"] = group_prompt(g, mine)
        if g["type"] == "spec" and g["status"] == "open" and mine and not g["prompt"]:
            g["note"] = "Todas as issues estão fechadas, mas a spec segue com status: open."
            warnings.append({"group": g["id"], "text": g["note"]})
        del g["fmStatus"]

    groups.sort(key=lambda g: (g["status"] in DONE, -g["updated"]))
    plan = plan_parallel(tickets, {g["id"]: i for i, g in enumerate(groups)})
    return {
        "plan": plan,
        "tracks": TRACK_DEFS,
        "generated": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "head": git("rev-parse", "--short", "HEAD").strip(),
        "branch": git("branch", "--show-current").strip(),
        "root": ROOT.as_posix(),
        "groups": groups,
        "tickets": tickets,
        "warnings": warnings,
    }


def render(data: dict, template: Path = TEMPLATE) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("</", "<\\/")
    return template.read_text(encoding="utf-8").replace("/*__ROADMAP_DATA__*/null", payload)


# --------------------------------------------------------------------------- live check

def find_ticket(data: dict, ref: str) -> dict | None:
    ref = ref.strip().strip('"').replace("\\", "/")
    for t in data["tickets"]:
        if t["id"] == ref:
            return t
    path = Path(ref)
    if path.is_absolute():
        try:
            ref = path.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            pass
    while ref.startswith("./"):
        ref = ref[2:]
    for t in data["tickets"]:
        if t["path"] == ref or t["path"].endswith("/" + ref):
            return t
    return None


def describe_claim(c: dict) -> str:
    where = c["where"] + (f" (branch {c['branch']})" if c.get("branch") else "")
    days = c.get("days")
    age = f", arquivo mexido há {days} dia(s)" if days is not None else ""
    stale = " (claim antigo: confirme com o dono se ainda está ativo)" if days is not None and days > STALE_DAYS else ""
    return f"{c['assignee']} em {where}{age}{stale}"


def ticked_criteria_notice(t: dict) -> list[str]:
    """Lines about acceptance criteria already ticked, usually by Sibling reconciliation
    (docs/agents/issue-tracker.md). See step 1 of docs/agents/parallel-work.md."""
    done, total = t["accept"]
    if not total or t["status"] in DONE:
        return []
    out = [f"  critérios de aceite: {done} de {total} já marcados"]
    if done:
        out += [
            "  Aviso: há critérios já marcados (Sibling reconciliation). Leia os ## Comments do ticket",
            "  e a Resolution dos tickets que o bloqueavam, diga ao dono quais critérios já estão cumpridos",
            "  e com que evidência, e pergunte se fecha o ticket com essa evidência ou faz só o que falta.",
            "  Espere a resposta antes de começar.",
        ]
    if done == total:
        out.append("  Todos os critérios estão marcados: o ticket parece pronto para fechar. Confirme com o dono.")
    return out


def report_now(data: dict, ref: str | None = None) -> tuple[str, str | None]:
    """Live text report for agents: who is active, what can run together, and a verdict
    for the caller's ticket (LIVRE or CONFLITO). See docs/agents/parallel-work.md."""
    tickets = {t["id"]: t for t in data["tickets"]}
    active = [t for t in data["tickets"] if t["claims"]]
    out = ["Ativos agora (tickets abertos com assignee, no checkout principal e nas worktrees):"]
    if not active:
        out.append("  nenhum")
    for t in active:
        out.append(f"  - {t['id']}  {t['title']}")
        for c in t["claims"]:
            out.append(f"      {describe_claim(c)}")
        out.append("      recursos: " + (", ".join(res_label(r) for r in t["resources"]) or "nenhum"))
    plan = data["plan"]
    out += ["", "Podem rodar juntos agora:"]
    for i in plan["run"]:
        flag = " (precisa do dono)" if tickets[i]["needsOwner"] else ""
        out.append(f"  - {i}  {tickets[i]['title']}{flag}")
    if plan["wait"]:
        out.append("Esperam a vez:")
        for w in plan["wait"]:
            out.append(f"  - {w['id']}: {res_label(w['resource'])} está com {w['after']}")
    verdict = None
    if ref:
        out.append("")
        t = find_ticket(data, ref)
        if not t:
            out.append(f"Ticket não encontrado: {ref}")
            return "\n".join(out), "DESCONHECIDO"
        out.append(f"Seu ticket: {t['id']}  {t['title']}")
        out.append("  recursos: " + (", ".join(res_label(r) for r in t["resources"]) or "nenhum"))
        problems = []
        if t["status"] in DONE:
            problems.append("o ticket já está fechado")
        for c in t["claims"]:
            problems.append(f"já tem assignee: {describe_claim(c)}. Se não for você, pare.")
        if t["openBlockers"]:
            problems.append("ainda depende de " + ", ".join(t2 for t2 in t["openBlockers"]))
        for o in active:
            if o["id"] == t["id"]:
                continue
            shared = sorted(set(o["resources"]) & set(t["resources"]))
            if shared:
                who = "; ".join(describe_claim(c) for c in o["claims"])
                problems.append(f"{o['id']} ({who}) está usando " + ", ".join(res_label(r) for r in shared))
        verdict = "CONFLITO" if problems else "LIVRE"
        out.append(f"Veredito: {verdict}")
        out += [f"  - {p}" for p in problems]
        if verdict == "LIVRE":
            out.append("  Faça o claim (assignee no ticket) agora, antes de qualquer outra coisa.")
        else:
            out.append("  Não comece: diga ao dono o que está acima e pergunte se deve esperar ou seguir.")
        out += ticked_criteria_notice(t)
    return "\n".join(out), verdict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--agora", nargs="?", const="", metavar="TICKET",
        help="relatório ao vivo de quem está trabalhando; com um ticket, diz se ele está LIVRE ou em CONFLITO",
    )
    parser.add_argument("-q", "--quiet", action="store_true", help="não imprime o resumo (usado pelo hook)")
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    data = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    html_content = render(data)
    args.out.write_text(html_content, encoding="utf-8")
    if args.out.resolve() != ROOT_OUT.resolve():
        try:
            ROOT_OUT.write_text(html_content, encoding="utf-8")
        except OSError:
            pass
    if args.agora is not None:
        text, _ = report_now(data, args.agora or None)
        print(text)
        return 0
    if args.quiet:
        return 0
    c = {s: sum(1 for t in data["tickets"] if t["state"] == s) for s in ("ready", "doing", "blocked", "closed", "wontfix")}
    print(
        f"Roadmap: {len(data['groups'])} grupos, {len(data['tickets'])} tickets "
        f"({c['ready']} prontos, {c['doing']} em andamento, {c['blocked']} bloqueados, "
        f"{c['closed']} fechados, {c['wontfix']} descartados), {len(data['warnings'])} avisos."
    )
    print(f"Gerado em {args.out} e {ROOT_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
