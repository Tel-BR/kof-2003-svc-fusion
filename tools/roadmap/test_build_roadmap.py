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
    assert t["w/demo/02"]["prompt"] == "/research docs/wayfinder/demo/tickets/02-second.md"
    assert t["w/demo/03"]["prompt"].startswith("/wayfinder docs/wayfinder/demo/map.md\n")
    a = t["s/feat/01"]
    assert a["accept"] == [1, 2] and a["state"] == "doing" and a["inferred"]
    assert a["prompt"] == "/implement docs/specs/feat/issues/01-a.md"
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
