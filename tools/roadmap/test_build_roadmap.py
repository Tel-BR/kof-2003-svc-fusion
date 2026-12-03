"""Tests for the roadmap generator, on a tiny invented tracker tree."""
from pathlib import Path

import pytest

import build_roadmap as rb


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def wf_ticket(num: str, status: str, blocked: str = "[]", label: str = "grilling", assignee: str = "") -> str:
    return (
        f"---\nid: \"{num}\"\ntitle: \"Ticket {num}\"\nlabel: wayfinder:{label}\nmode: HITL\n"
        f"status: {status}\nassignee: {assignee}\nblocked_by: {blocked}\n---\n\n"
        f"## Question\n\nEnglish question {num}?\n\n_PT-BR: pergunta {num}?_\n"
    )


@pytest.fixture
def tree(tmp_path, monkeypatch):
    monkeypatch.setattr(rb, "ROOT", tmp_path)
    m = tmp_path / "docs" / "wayfinder" / "demo"
    write(m / "map.md", "---\nlabel: wayfinder:map\ntitle: \"Map: Demo / Mapa: Demonstração\"\nstatus: open\n---\n\n## Destination\n\nGo.\n\n_PT-BR: ir._\n")
    write(m / "tickets" / "01-first.md", wf_ticket("01", "closed"))
    write(m / "tickets" / "02-second.md", wf_ticket("02", "open", "[\"01\"]", label="research"))
    write(m / "tickets" / "03-third.md", wf_ticket("03", "open", "\n  - \"02\""))
    s = tmp_path / "docs" / "specs" / "feat"
    write(s / "spec.md", "---\ntitle: \"Feature\"\ntriage: ready-for-agent\n---\n\n## Problem Statement\n\nBroken.\n")
    write(s / "issues" / "01-a.md", "---\ntitle: \"A\"\ntriage: ready-for-agent\n---\n\n## What to build\n\nBuild A.\n\n## Acceptance criteria\n\n- [x] one\n- [ ] two\n\n_PT-BR_\n\n- [x] um\n- [ ] dois\n")
    write(s / "issues" / "02-b.md", "---\ntitle: \"B\"\ntriage: ready-for-agent\nstatus: closed\n---\n\n## Blocked by\n\n- [01 A](01-a.md)\n- [Demo ticket](../../../wayfinder/demo/tickets/01-first.md)\n")
    return tmp_path


def test_frontmatter_lists_and_quotes():
    fm, body = rb.parse_frontmatter("---\nid: \"08\"\nblocked_by: [01, '02']\nmore:\n  - a\n  - \"b\"\n---\nbody")
    assert fm == {"id": "08", "blocked_by": ["01", "02"], "more": ["a", "b"]}
    assert body == "body"


@pytest.mark.parametrize(
    "fm, accept, res, expected",
    [
        ({}, (3, 3), False, ("closed", True)),
        ({}, (1, 3), False, ("doing", True)),
        ({}, (0, 0), True, ("closed", True)),
        ({"triage": "wontfix", "status": "closed"}, (0, 2), False, ("wontfix", False)),
        ({"status": "open", "assignee": "codex"}, (0, 0), False, ("doing", False)),
        ({"status": "open"}, (0, 4), False, ("open", False)),
    ],
)
def test_derive_status(fm, accept, res, expected):
    assert rb.derive_status(fm, accept, res) == expected


def test_build_states_edges_and_prompts(tree):
    data = rb.build(tree)
    t = {x["id"]: x for x in data["tickets"]}
    assert t["w/demo/02"]["state"] == "ready"
    assert t["w/demo/03"]["state"] == "blocked"
    assert t["w/demo/01"]["blocks"] == ["w/demo/02", "s/feat/02"]
    assert t["w/demo/02"]["summary"] == "pergunta 02?"
    assert t["w/demo/02"]["prompt"].startswith("/research docs/wayfinder/demo/tickets/02-second.md\n")
    assert t["w/demo/03"]["prompt"].startswith("/wayfinder docs/wayfinder/demo/map.md\n")
    a = t["s/feat/01"]
    assert a["accept"] == [1, 2] and a["state"] == "doing" and a["inferred"]
    assert a["prompt"].startswith("/implement docs/specs/feat/issues/01-a.md\n")
    assert t["s/feat/02"]["blockedBy"] == ["s/feat/01", "w/demo/01"]
    groups = {g["id"]: g for g in data["groups"]}
    assert groups["w/demo"]["title"] == "Demonstração"
    assert groups["s/feat"]["status"] == "open"


def test_closed_ticket_with_open_blocker_is_flagged(tree):
    data = rb.build(tree)
    assert any(w.get("ticket") == "s/feat/02" for w in data["warnings"])


def test_render_escapes_script_close(tree):
    data = rb.build(tree)
    data["tickets"][0]["title"] = "</script><b>x"
    html = rb.render(data)
    assert "</script><b>x" not in html
    assert "/*__ROADMAP_DATA__*/" not in html


def test_every_open_prompt_points_to_the_parallel_protocol(tree):
    data = rb.build(tree)
    for t in data["tickets"]:
        if t["status"] in rb.DONE:
            assert t["prompt"] == ""
        else:
            assert t["prompt"].endswith(rb.PARALLEL_LINE)


def test_default_resources_and_declared_touches(tree):
    m = tree / "docs" / "wayfinder" / "demo" / "tickets"
    write(m / "04-touchy.md", wf_ticket("04", "open").replace("blocked_by: []", "blocked_by: []\ntouches: [rehearsal]"))
    data = rb.build(tree)
    t = {x["id"]: x for x in data["tickets"]}
    assert t["w/demo/02"]["resources"] == []  # research: throwaway branch
    assert t["w/demo/03"]["resources"] == ["map:demo"]
    assert t["s/feat/01"]["resources"] == ["spec:feat"]
    assert t["w/demo/04"]["resources"] == ["rehearsal"]


def test_plan_puts_same_resource_tickets_in_line(tree):
    s = tree / "docs" / "specs" / "feat" / "issues"
    write(s / "03-c.md", "---\ntitle: \"C\"\ntriage: ready-for-agent\nstatus: open\n---\n\n## What to build\n\nC.\n")
    data = rb.build(tree)
    plan = data["plan"]
    # 01 (doing) and 03 (ready) share spec:feat; research 02 holds nothing and runs too.
    assert "s/feat/01" in plan["run"] and "w/demo/02" in plan["run"]
    assert {"id": "s/feat/03", "after": "s/feat/01", "resource": "spec:feat"} in plan["wait"]
    t = {x["id"]: x for x in data["tickets"]}
    assert {"id": "s/feat/01", "shared": ["spec:feat"]} in t["s/feat/03"]["conflicts"]
    assert "w/demo/02" in t["s/feat/03"]["parallelWith"]


def test_live_report_verdicts(tree):
    s = tree / "docs" / "specs" / "feat" / "issues"
    write(s / "03-c.md", "---\ntitle: \"C\"\ntriage: ready-for-agent\nstatus: open\nassignee: codex\n---\n\n## What to build\n\nC.\n")
    write(s / "04-d.md", "---\ntitle: \"D\"\ntriage: ready-for-agent\nstatus: open\ntouches: [docs]\n---\n\n## What to build\n\nD.\n")
    data = rb.build(tree)
    _, verdict = rb.report_now(data, "docs/specs/feat/issues/01-a.md")
    assert verdict == "CONFLITO"  # codex holds spec:feat through 03
    text, verdict = rb.report_now(data, "s/feat/04")
    assert verdict == "LIVRE"
    assert "codex em checkout principal" in text
    _, verdict = rb.report_now(data, "nao/existe.md")
    assert verdict == "DESCONHECIDO"


def test_tracks_and_combo(tree):
    data = rb.build(tree)
    assert "tracks" in data and len(data["tracks"]) >= 4
    t = {x["id"]: x for x in data["tickets"]}
    assert t["w/demo/02"]["track"] == "docs"  # research
    assert t["w/demo/03"]["track"] == "decisions"  # wayfinder map ticket
    assert t["s/feat/01"]["track"] in ("code", "docs", "selection")
    combo = data["plan"]["combo"]
    assert isinstance(combo, list)
    assert any(c["slot"] == "você" for c in combo)


def test_prompt_context_and_mode(tree):
    data = rb.build(tree)
    t = {x["id"]: x for x in data["tickets"]}
    p02 = t["w/demo/02"]["prompt"]
    assert "Modo de execução:" in p02
    assert "Protocolo em paralelo:" in p02
    assert p02.endswith(rb.PARALLEL_LINE)


def test_main_generates_root_html(tree, monkeypatch):
    monkeypatch.setattr(rb, "ROOT_OUT", tree / "ROADMAP.html")
    monkeypatch.setattr(rb, "DEFAULT_OUT", tree / "private" / "roadmap" / "roadmap.html")
    monkeypatch.setattr("sys.argv", ["build_roadmap.py", "-q"])
    rc = rb.main()
    assert rc == 0
    assert (tree / "private" / "roadmap" / "roadmap.html").exists()
    assert (tree / "ROADMAP.html").exists()


def test_live_report_warns_when_criteria_are_already_ticked(tree):
    data = rb.build(tree)
    text, verdict = rb.report_now(data, "s/feat/01")  # 1 of 2 criteria ticked
    assert verdict == "LIVRE"  # the warning never changes the resource verdict
    assert "critérios de aceite: 1 de 2 já marcados" in text
    assert "Aviso:" in text
    assert "## Comments" in text


def test_live_report_says_ready_to_close_when_every_criterion_is_ticked(tree):
    s = tree / "docs" / "specs" / "feat" / "issues"
    write(s / "05-e.md", "---\ntitle: \"E\"\ntriage: ready-for-agent\nstatus: open\ntouches: [docs]\n---\n\n## Acceptance criteria\n\n- [x] one\n- [x] two\n- [x] three\n")
    data = rb.build(tree)
    text, verdict = rb.report_now(data, "s/feat/05")
    assert verdict == "LIVRE"
    assert "critérios de aceite: 3 de 3 já marcados" in text
    assert "pronto para fechar" in text


def test_live_report_has_no_warning_when_nothing_is_ticked(tree):
    s = tree / "docs" / "specs" / "feat" / "issues"
    write(s / "06-f.md", "---\ntitle: \"F\"\ntriage: ready-for-agent\nstatus: open\ntouches: [docs]\n---\n\n## Acceptance criteria\n\n- [ ] one\n- [ ] two\n")
    data = rb.build(tree)
    text, _ = rb.report_now(data, "s/feat/06")
    assert "critérios de aceite: 0 de 2 já marcados" in text
    assert "Aviso:" not in text


def test_live_report_does_not_warn_on_a_closed_ticket(tree):
    s = tree / "docs" / "specs" / "feat" / "issues"
    write(s / "07-g.md", "---\ntitle: \"G\"\ntriage: ready-for-agent\nstatus: closed\ntouches: [docs]\n---\n\n## Acceptance criteria\n\n- [x] one\n- [x] two\n")
    data = rb.build(tree)
    text, verdict = rb.report_now(data, "s/feat/07")
    assert verdict == "CONFLITO"  # already closed
    assert "Aviso:" not in text
    assert "pronto para fechar" not in text
