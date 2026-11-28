#!/usr/bin/env python3
"""Measure the researcher benchmark: sessions, tokens, time, web use, KB, outputs."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path.home() / "temp"
LOGS = Path("/tmp/opencode/bench-logs")
TOPICS = {
    "passkeys": ROOT / "passkeys-webauthn",
    "microplastics": ROOT / "microplastics-cardiovascular",
    "swiss": ROOT / "swiss-desserts",
    "relationship": ROOT / "relationship-satisfaction",
    "retail": ROOT / "retail-trader-risk",
}


def sessions_from_json(path: Path) -> tuple[set[str], set[str]]:
    """Return (session ids seen, child session ids discovered in subagent calls)."""
    seen: set[str] = set()
    children: set[str] = set()
    if not path.exists():
        return seen, children
    for line in path.read_text(errors="ignore").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        sid = e.get("sessionID")
        if sid:
            seen.add(sid)
        part = e.get("part", {})
        if e.get("type") == "tool_use" and part.get("tool") == "subagent":
            state = part.get("state", {}) or {}
            md = state.get("metadata", {}) or {}
            child = (md.get("metadata", {}) or {}).get("sessionID") or md.get("sessionID")
            if child:
                children.add(child)
    return seen, children


def export_session(sid: str, outdir: Path) -> dict | None:
    outdir.mkdir(parents=True, exist_ok=True)
    p = outdir / f"session-{sid}.json"
    if not p.exists() or p.stat().st_size < 10:
        r = subprocess.run(
            ["opencode", "session", "export", sid],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(f"  export failed {sid}: {r.stderr.strip()[:160]}")
            return None
        p.write_text(r.stdout)
    try:
        return json.loads(p.read_text())
    except json.JSONDecodeError:
        return None


def tool_calls(data: dict) -> list[tuple[str, dict]]:
    calls = []
    for m in data.get("messages", []):
        if m.get("type") != "assistant":
            continue
        for c in m.get("content", []):
            if c.get("type") != "tool":
                continue
            name = c.get("name") or c.get("tool")
            state = c.get("state", {}) or {}
            calls.append((name, state.get("input", {}) or {}))
    return calls


def child_ids(data: dict) -> set[str]:
    out: set[str] = set()
    for name, inp in tool_calls(data):
        if name != "subagent":
            continue
        # metadata is not in tool_calls(); inspect raw messages instead below
    for m in data.get("messages", []):
        if m.get("type") != "assistant":
            continue
        for c in m.get("content", []):
            if c.get("type") != "tool" or (c.get("name") or c.get("tool")) != "subagent":
                continue
            state = c.get("state", {}) or {}
            md = state.get("metadata", {}) or {}
            sid = (md.get("metadata", {}) or {}).get("sessionID") or md.get("sessionID")
            if sid:
                out.add(sid)
    return out


def wall_times(topic: str) -> float:
    total = 0.0
    for d in (LOGS / topic, TOPICS[topic]):
        for p in d.glob("*.err"):
            for m in re.findall(r"WALL=([0-9.]+)", p.read_text(errors="ignore")):
                total += float(m)
    return total


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, _, v = line.partition(":")
            out[k.strip()] = v.strip().strip('"')
    return out


def analyse_topic(key: str, parent_sid: str) -> dict:
    topic_dir = TOPICS[key]
    outdir = LOGS / key
    # collect all json logs for session ids and child ids
    seen: set[str] = {parent_sid}
    children: set[str] = set()
    for p in list(outdir.glob("*.json")) + list(topic_dir.glob("*.json")):
        if p.name.startswith("session-"):
            continue
        s, c = sessions_from_json(p)
        seen |= s
        children |= c

    # expand child sessions from exports too
    queue = list(children)
    exports: dict[str, dict] = {}
    while queue:
        sid = queue.pop()
        if sid in exports:
            continue
        data = export_session(sid, outdir)
        if not data:
            continue
        exports[sid] = data
        for c in child_ids(data):
            if c not in exports and c not in queue:
                queue.append(c)

    all_sids = {parent_sid} | set(exports)
    parent = export_session(parent_sid, outdir)
    if parent:
        # parent may be missing from exports dict if not requested
        exports[parent_sid] = parent
        for c in child_ids(parent):
            if c not in exports:
                data = export_session(c, outdir)
                if data:
                    exports[c] = data
    all_sids |= set(exports)

    tokens = {"input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0}
    cost = 0.0
    session_rows = []
    for sid, data in exports.items():
        info = data.get("info", {}) or {}
        t = info.get("tokens", {}) or {}
        cache = t.get("cache", {}) or {}
        row = {
            "sid": sid,
            "tokens": t,
            "cost": info.get("cost", 0) or 0,
            "time": info.get("time", {}) or {},
            "title": info.get("title", ""),
        }
        session_rows.append(row)
        tokens["input"] += t.get("input", 0) or 0
        tokens["output"] += t.get("output", 0) or 0
        tokens["reasoning"] += t.get("reasoning", 0) or 0
        tokens["cache_read"] += cache.get("read", 0) or 0
        tokens["cache_write"] += cache.get("write", 0) or 0
        cost += info.get("cost", 0) or 0

    # tools across all sessions
    searches: list[str] = []
    fetches: list[str] = []
    tool_counts: dict[str, int] = {}
    for data in exports.values():
        for name, inp in tool_calls(data):
            tool_counts[name] = tool_counts.get(name, 0) + 1
            if name == "websearch":
                q = inp.get("query")
                if q:
                    searches.append(q)
            elif name == "webfetch":
                u = inp.get("url")
                if u:
                    fetches.append(u)

    domains = sorted({urlparse(u).netloc.lower() for u in fetches if urlparse(u).netloc})

    # KB
    kb_indexes = list(topic_dir.rglob("knowledge-base/index.md"))
    kb = {}
    if kb_indexes:
        kbd = kb_indexes[0].parent
        notes = [p for p in (kbd / "sources").glob("*.md") if p.name != "index.md"]
        raw = [p for p in (kbd / "sources" / "raw").glob("*") if p.is_file()] if (kbd / "sources" / "raw").exists() else []
        aspects = [p for p in kbd.glob("*.md") if p.name not in {"index.md", "questions.md"}]
        note_meta = [frontmatter(p.read_text(errors="ignore")) for p in notes]
        publishers = sorted({m.get("publisher", "") for m in note_meta if m.get("publisher")})
        rounds = 0
        qp = kbd / "questions.md"
        if qp.exists():
            rounds = len(re.findall(r"^###\s+Round", qp.read_text(errors="ignore"), re.M))
        kb = {
            "dir": str(kbd),
            "index_words": len(kbd.joinpath("index.md").read_text(errors="ignore").split()),
            "notes": len(notes),
            "aspects": len(aspects),
            "raw_files": len(raw),
            "note_publishers": len(publishers),
            "top_publishers": publishers[:12],
            "rounds": rounds,
            "grades": {g: sum(1 for m in note_meta if m.get("grade") == g)
                       for g in ["A", "B", "C", "D", "-"]},
            "questions_exists": qp.exists(),
            "source_index_exists": (kbd / "sources" / "index.md").exists(),
        }

    # outputs
    outdirs = list(topic_dir.rglob("output"))
    outputs = []
    pdf_pages = {}
    for od in outdirs:
        for p in od.rglob("*"):
            if p.is_file():
                outputs.append(str(p.relative_to(topic_dir)))
                if p.suffix == ".pdf":
                    try:
                        r = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True)
                        m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
                        if m:
                            pdf_pages[p.name] = int(m.group(1))
                    except FileNotFoundError:
                        pass
    verdicts = {}
    for p in topic_dir.rglob("output/*.review.md"):
        text = p.read_text(errors="ignore")
        m = re.search(r"##\s*Verdict\s*\n+\s*(PASS WITH FIXES|PASS|FAIL|BLOCKED)", text)
        verdicts[p.name] = m.group(1) if m else "unparsed"

    parent_info = exports.get(parent_sid, {}).get("info", {}) or {}
    pt = parent_info.get("time", {}) or {}
    parent_span = round((pt.get("idle", 0) - pt.get("created", 0)) / 1000, 1) if pt else 0
    return {
        "topic": key,
        "parent_span_seconds": parent_span,
        "parent": parent_sid,
        "sessions": len(exports),
        "session_rows": session_rows,
        "tokens": tokens,
        "tokens_total": sum(tokens.values()),
        "cost": cost,
        "wall_seconds": round(wall_times(key), 1),
        "searches": len(searches),
        "unique_searches": len(set(searches)),
        "fetches": len(fetches),
        "fetch_domains": len(domains),
        "domains": domains,
        "tool_counts": tool_counts,
        "kb": kb,
        "outputs": outputs,
        "pdf_pages": pdf_pages,
        "verdicts": verdicts,
    }


def main() -> int:
    parents = {
        "passkeys": "ses_ddd47c839ffekz1SWAQGhAte9v",
        "microplastics": "ses_ddd4509e2ffe3uXpBLDMlD32GG",
        "swiss": "ses_ddd4242f0ffeLYwm2SHi73KjU0",
        "relationship": "ses_ddd3fcbaeffeXEY6bFGsBYt8Vf",
        "retail": "ses_ddd3dba9effes0Y8ia6H0vhaak",
    }
    results = []
    for key, sid in parents.items():
        print(f"measuring {key} ...", file=sys.stderr)
        results.append(analyse_topic(key, sid))
    out = LOGS / "results.json"
    out.write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
