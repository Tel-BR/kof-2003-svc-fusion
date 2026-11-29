#!/usr/bin/env python3
"""Build the roadmap dashboard from the local Markdown tracker.

Reads every wayfinder map (docs/wayfinder/<map>/map.md + tickets/*.md) and every
spec (docs/specs/<feature>/spec.md + issues/*.md), resolves blocking edges and
cross-references, and writes one self-contained HTML file (no network needed).

The Markdown files stay the only source of truth: the HTML is generated output
and lives under private/ (git-ignored). Run it through Abrir-Roadmap.cmd.

_PT-BR: gera o painel do roadmap a partir dos tickets em Markdown. Os .md continuam
sendo a única fonte; o HTML é saída gerada e fica em private/, ignorado pelo git._
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = Path(__file__).with_name("template.html")
DEFAULT_OUT = ROOT / "private" / "roadmap" / "roadmap.html"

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
    """Pointer prompt in the AGENTS.md style: skill + path, nothing the repo carries."""
    if t["status"] in DONE:
        return ""
    path = t["path"]
    if t["source"] == "wayfinder":
        if t["kind"] == "research":
            return f"/research {path}"
        return f"/wayfinder {t['groupPath']}\nResolver o ticket {t['num']}: {path}"
    triage = t.get("triage", "")
    if triage in ("needs-info", "needs-triage"):
        return f"/triage {path}"
    if triage == "ready-for-human":
        return (
            f"/implement {path}\n"
            "É ready-for-human: faça o que for de agente e me guie, passo a passo, "
            "no que só eu posso fazer."
        )
    return f"/implement {path}"


def group_prompt(g: dict, tickets: list[dict]) -> str:
    if g["status"] in DONE:
        return ""
    open_ = [t for t in tickets if t["status"] not in DONE]
    if g["type"] == "map":
        if open_:
            return f"/wayfinder {g['path']}"
        return f"/to-spec {g['path']}"
    if not tickets:
        return f"/to-tickets {g['path']}"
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


def build(root: Path = ROOT) -> dict:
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
        t["prompt"] = ticket_prompt(t)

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
    return {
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    data = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(data), encoding="utf-8")
    c = {s: sum(1 for t in data["tickets"] if t["state"] == s) for s in ("ready", "doing", "blocked", "closed", "wontfix")}
    print(
        f"Roadmap: {len(data['groups'])} grupos, {len(data['tickets'])} tickets "
        f"({c['ready']} prontos, {c['doing']} em andamento, {c['blocked']} bloqueados, "
        f"{c['closed']} fechados, {c['wontfix']} descartados), {len(data['warnings'])} avisos."
    )
    print(f"Gerado em {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
