#!/usr/bin/env python3
"""course_state.py — state tooling for course-forge workspaces (schema course-forge/1).

Standard library only. Run with `python -I course_state.py <command> <workspace> [options]`.
See course-init/references/data-model.md for the file formats.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

SCHEMA = "course-forge/1"
INTERVALS = {1: 1, 2: 3, 3: 7, 4: 21}
MAX_INTERVAL = 60
ITEM_STATUSES = {"not_started", "in_progress", "done", "skipped_proved", "blocked"}
GATE_STATUSES = {"not_started", "in_progress", "passed", "failed"}
UNIT_ID = re.compile(r"^(C\d{2}|CP|E\d{2})$")
LESSON_ID = re.compile(r"^(C\d{2}|CP|E\d{2})-L\d{2}[a-z]?$")
CONCEPT_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+(-[a-z0-9]+)*)+$")
MD_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

try:
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles
except Exception:  # pragma: no cover
    pass


# ---------------------------------------------------------------- io helpers
def load_json(path: Path, default=None):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def today(args) -> dt.date:
    return dt.date.fromisoformat(args.date) if getattr(args, "date", None) else dt.date.today()


class Workspace:
    def __init__(self, root: Path):
        self.root = root.resolve()
        if not (self.root / "course.json").exists():
            sys.exit(f"error: {self.root} has no course.json — not a course-forge workspace")
        self.course = load_json(self.root / "course.json")
        self.roadmap = load_json(self.root / "roadmap.json", {"units": [], "phases": [], "electives": []})
        self.syllabi: dict[str, tuple[Path, dict]] = {}
        units_dir = self.root / "units"
        if units_dir.exists():
            for p in sorted(units_dir.glob("*/syllabus.json")):
                data = load_json(p)
                self.syllabi[data.get("unit", p.parent.name.split("-")[0])] = (p, data)
        self.progress_path = self.root / "progress" / "progress.json"
        self.knowledge_path = self.root / "progress" / "knowledge.json"

    # ordered list of units following phases, then roadmap order
    def unit_order(self) -> list[str]:
        order: list[str] = []
        for ph in self.roadmap.get("phases", []):
            for u in ph.get("units", []):
                if u not in order:
                    order.append(u)
        for u in self.roadmap.get("units", []):
            if u["id"] not in order:
                order.append(u["id"])
        for u in self.syllabi:
            if u not in order:
                order.append(u)
        return order

    def unit(self, uid: str) -> dict | None:
        for u in self.roadmap.get("units", []) + self.roadmap.get("electives", []):
            if u.get("id") == uid:
                return u
        return None

    def lessons(self, uid: str) -> list[dict]:
        if uid not in self.syllabi:
            return []
        _, syl = self.syllabi[uid]
        return [l for m in syl.get("modules", []) for l in m.get("lessons", [])]

    def all_concepts(self) -> dict[str, tuple[str, dict]]:
        out: dict[str, tuple[str, dict]] = {}
        for uid, (_, syl) in self.syllabi.items():
            for cid, c in syl.get("concepts", {}).items():
                out.setdefault(cid, (uid, c))
        return out

    def concept_lesson(self) -> dict[str, str]:
        """concept id -> first lesson that teaches it"""
        out: dict[str, str] = {}
        for uid in self.unit_order():
            for l in self.lessons(uid):
                for c in l.get("concepts", []):
                    out.setdefault(c, l["id"])
        return out

    def gate_id(self, uid: str) -> str:
        if uid in self.syllabi:
            return self.syllabi[uid][1].get("gate", {}).get("id", f"GATE-{uid}")
        return f"GATE-{uid}"

    def gate_issues(self, items: dict) -> list[tuple[str, str, str]]:
        """(unit, gate id, problem) for gates that should block progress: failed gates,
        and gates still open although every lesson of the unit is done."""
        out = []
        for uid in self.unit_order():
            gid = self.gate_id(uid)
            st = items.get(gid, {}).get("status")
            if st == "failed":
                out.append((uid, gid, "failed"))
                continue
            ls = self.lessons(uid)
            if ls and st in ("not_started", "in_progress") and all(
                    items.get(l["id"], {}).get("status") in ("done", "skipped_proved") for l in ls):
                out.append((uid, gid, "pending"))
        return out

    def progress(self) -> dict:
        return load_json(self.progress_path, {"schema": SCHEMA, "learner": {}, "current": {}, "items": {}})

    def knowledge(self) -> dict:
        return load_json(self.knowledge_path, {"schema": SCHEMA, "concepts": {}})


# ---------------------------------------------------------------- validate
def iter_md_links(text: str):
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        for m in MD_LINK.finditer(line):
            yield m.group(1)


def cmd_validate(ws: Workspace, args) -> int:
    errors: list[str] = []
    warns: list[str] = []
    E, W = errors.append, warns.append

    c = ws.course
    for key in ("schema", "id", "title", "language", "goal"):
        if key not in c:
            E(f"course.json: missing '{key}'")
    if c.get("schema") != SCHEMA:
        W(f"course.json: schema is {c.get('schema')!r}, expected {SCHEMA!r}")

    # roadmap
    unit_ids: set[str] = set()
    for u in ws.roadmap.get("units", []) + ws.roadmap.get("electives", []):
        uid = u.get("id", "?")
        if not UNIT_ID.match(uid):
            E(f"roadmap.json: bad unit id {uid!r}")
        if uid in unit_ids:
            E(f"roadmap.json: duplicate unit id {uid}")
        unit_ids.add(uid)
    for u in ws.roadmap.get("units", []) + ws.roadmap.get("electives", []):
        for d in u.get("depends_on", []):
            if d not in unit_ids:
                E(f"roadmap.json: {u.get('id')} depends_on unknown unit {d}")
    for ph in ws.roadmap.get("phases", []):
        for uid in ph.get("units", []):
            if uid not in unit_ids:
                E(f"roadmap.json: phase {ph.get('id')} lists unknown unit {uid}")
    # dependency cycles
    graph = {u["id"]: u.get("depends_on", []) for u in ws.roadmap.get("units", []) + ws.roadmap.get("electives", []) if "id" in u}
    state: dict[str, int] = {}

    def visit(n, stack):
        if state.get(n) == 1:
            E(f"roadmap.json: dependency cycle {' -> '.join(stack + [n])}")
            return
        if state.get(n) == 2:
            return
        state[n] = 1
        for d in graph.get(n, []):
            visit(d, stack + [n])
        state[n] = 2

    for n in graph:
        visit(n, [])

    # syllabi
    defined: dict[str, str] = {}
    for uid, (path, syl) in ws.syllabi.items():
        rel = path.relative_to(ws.root)
        for cid in syl.get("concepts", {}):
            if not CONCEPT_ID.match(cid):
                E(f"{rel}: bad concept id {cid!r} (lowercase kebab, dotted, ≥2 parts)")
            if cid in defined and defined[cid] != uid:
                E(f"{rel}: concept {cid} already defined in {defined[cid]}")
            defined[cid] = uid
    lesson_ids: set[str] = set()
    taught: set[str] = set()
    for uid, (path, syl) in ws.syllabi.items():
        rel = path.relative_to(ws.root)
        if unit_ids and uid not in unit_ids:
            W(f"{rel}: unit {uid} not in roadmap.json")
        for m in syl.get("modules", []):
            if not str(m.get("id", "")).startswith(uid + "-M"):
                E(f"{rel}: module id {m.get('id')!r} should start with {uid}-M")
            for l in m.get("lessons", []):
                lid = l.get("id", "?")
                if not LESSON_ID.match(lid) or not lid.startswith(uid + "-"):
                    E(f"{rel}: bad lesson id {lid!r}")
                if lid in lesson_ids:
                    E(f"{rel}: duplicate lesson id {lid}")
                lesson_ids.add(lid)
                if not l.get("objectives"):
                    W(f"{rel}: {lid} has no objectives")
                for cid in l.get("concepts", []):
                    taught.add(cid)
                    if cid not in defined:
                        E(f"{rel}: {lid} teaches undefined concept {cid}")
                for cid in l.get("prerequisites", []):
                    if cid not in defined:
                        W(f"{rel}: {lid} prerequisite {cid} not defined in any syllabus yet")
                f = l.get("file")
                if f and l.get("status", "planned") != "planned":
                    fp = path.parent / f
                    if not fp.exists():
                        E(f"{rel}: {lid} status {l.get('status')} but file {f} is missing")
                    else:
                        head = fp.read_text(encoding="utf-8")[:600]
                        if f"id: {lid}" not in head:
                            E(f"{f}: frontmatter id does not match {lid}")
                        ms = re.search(r"^status:\s*(\w+)", head, re.M)
                        if ms and ms.group(1) != l.get("status"):
                            W(f"{f}: frontmatter status {ms.group(1)} != syllabus status {l.get('status')} (syllabus wins)")
                v = l.get("visual", "none")
                if v not in ("none", "recommended") and not (path.parent / v).exists():
                    E(f"{rel}: {lid} visual {v} is missing")
    for cid, uid in defined.items():
        if cid not in taught:
            W(f"concept {cid} (defined in {uid}) is not taught by any lesson")

    # front-matter concepts of capstone increments and exercise sets must exist
    fm_files = list((ws.root / "capstone" / "increments").glob("*.md")) + list((ws.root / "units").glob("*/exercises/*.md"))
    for fp in fm_files:
        m = re.search(r"^concepts:\s*\[(.*?)\]", fp.read_text(encoding="utf-8")[:1500], re.M)
        if not m:
            continue
        for cid in [c.strip().strip("'\"") for c in m.group(1).split(",") if c.strip()]:
            if cid not in defined:
                W(f"{fp.relative_to(ws.root)}: concept {cid} is not defined in any syllabus")

    # progress
    prog = ws.progress()
    for iid, it in prog.get("items", {}).items():
        st = it.get("status")
        allowed = GATE_STATUSES if it.get("type") == "gate" else ITEM_STATUSES
        if st not in allowed:
            E(f"progress.json: {iid} has invalid status {st!r}")
        if st == "skipped_proved" and not it.get("evidence"):
            E(f"progress.json: {iid} is skipped_proved without evidence")
    know = ws.knowledge()
    for cid, k in know.get("concepts", {}).items():
        if defined and cid not in defined:
            W(f"knowledge.json: {cid} is not defined in any syllabus")
        if not isinstance(k.get("mastery", 0), int) or not 0 <= k.get("mastery", 0) <= 4:
            E(f"knowledge.json: {cid} mastery out of range")
        conf = k.get("confidence")
        if conf is not None and (not isinstance(conf, int) or not 1 <= conf <= 5):
            E(f"knowledge.json: {cid} confidence must be null or 1–5")

    # markdown links (links to files a syllabus declares but that are not written yet are only warnings)
    declared: set[Path] = set()
    for uid, (path, syl) in ws.syllabi.items():
        for m in syl.get("modules", []):
            if m.get("exercises"):
                declared.add((path.parent / m["exercises"]).resolve())
                declared.add((path.parent / m["exercises"].replace("exercises/", "solutions/", 1)).resolve())
            for l in m.get("lessons", []):
                for key in ("file", "exercises"):
                    if l.get(key):
                        declared.add((path.parent / l[key]).resolve())
                if l.get("exercises"):
                    declared.add((path.parent / l["exercises"].replace("exercises/", "solutions/", 1)).resolve())
        if isinstance(syl.get("capstone_increment"), str):
            declared.add((ws.root / syl["capstone_increment"]).resolve())
    for md in ws.root.rglob("*.md"):
        relmd = md.relative_to(ws.root)
        if relmd.parts and relmd.parts[0] in ("_sources",):
            continue
        text = md.read_text(encoding="utf-8")
        for target in iter_md_links(text):
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            t = target.split("#", 1)[0]
            if not t or "{{" in t:
                continue
            dest = (md.parent / t).resolve()
            if not dest.exists():
                if dest in declared:
                    W(f"{relmd}: link to not-yet-written {target} (declared in a syllabus)")
                else:
                    E(f"{relmd}: broken link -> {target}")

    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    n_lessons = sum(len(ws.lessons(u)) for u in ws.syllabi)
    print(f"{'FAIL' if errors else 'OK'}: {len(ws.roadmap.get('units', []))} units, {len(ws.syllabi)} syllabi, "
          f"{n_lessons} lessons, {len(defined)} concepts — {len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


# ---------------------------------------------------------------- knowledge ops
def due(know: dict, day: dt.date) -> list[tuple[str, dict]]:
    out = []
    for cid, k in know.get("concepts", {}).items():
        nr = k.get("next_review")
        if nr and dt.date.fromisoformat(nr) <= day:
            out.append((cid, k))
    out.sort(key=lambda x: (x[1].get("next_review"), x[1].get("mastery", 0)))
    return out


def cmd_review_queue(ws: Workspace, args) -> int:
    day = today(args)
    items = due(ws.knowledge(), day)
    names = ws.all_concepts()
    where = ws.concept_lesson()
    if not items:
        print(f"No concepts due for review on {day}.")
        return 0
    print(f"{len(items)} concept(s) due on {day}:")
    for cid, k in items:
        title = names.get(cid, ("", {}))[1].get("title", "")
        print(f"- {cid} ({title}) mastery={k.get('mastery')} due={k.get('next_review')} lesson={where.get(cid, '?')}")
    return 0


def add_misconception(k: dict, note: str, day: dt.date) -> None:
    for m in k.setdefault("misconceptions", []):
        if m["note"].strip().lower() == note.strip().lower():
            m["count"] = m.get("count", 1) + 1
            m["last"] = day.isoformat()
            return
    k["misconceptions"].append({"note": note, "count": 1, "last": day.isoformat()})


def cmd_record(ws: Workspace, args) -> int:
    day = today(args)
    know = ws.knowledge()
    k = know.setdefault("concepts", {}).setdefault(args.concept, {
        "mastery": 0, "confidence": None, "last_reviewed": None, "next_review": None,
        "interval_days": 0, "misconceptions": [], "evidence": []})
    before = int(k.get("mastery", 0))
    if args.confidence is not None and not 1 <= int(args.confidence) <= 5:
        sys.exit("error: confidence must be 1–5")
    if args.source == "self":
        # self-assessment is not evidence: it may set confidence, never mastery or the review schedule
        if args.mastery is not None or args.failed_review:
            sys.exit("error: --source self may only set --confidence (mastery needs evidence)")
        if args.confidence is not None:
            k["confidence"] = int(args.confidence)
        k.setdefault("evidence", []).append({
            "date": day.isoformat(), "source": "self", "ref": args.ref,
            "result": args.result or f"confidence {k.get('confidence')}", "mastery_after": before})
        save_json(ws.knowledge_path, know)
        print(f"{args.concept}: confidence {k.get('confidence')} (mastery {before} unchanged)")
        return 0
    if args.mastery is None and not args.failed_review:
        # log-only: keep mastery and review schedule (e.g. a misconception noticed mid-lesson)
        if args.confidence is not None:
            k["confidence"] = int(args.confidence)
        k.setdefault("evidence", []).append({
            "date": day.isoformat(), "source": args.source, "ref": args.ref,
            "result": args.result or "", "mastery_after": before})
        if args.misconception:
            add_misconception(k, args.misconception, day)
        save_json(ws.knowledge_path, know)
        print(f"{args.concept}: logged (mastery {before}, next review {k.get('next_review')} unchanged)")
        return 0
    if args.failed_review:
        after = max(before - 1, 1) if before >= 1 else 0
        interval = 1
    else:
        after = before if args.mastery is None else int(args.mastery)
        if not 0 <= after <= 4:
            sys.exit("error: mastery must be 0–4")
        if after == before and k.get("interval_days"):
            interval = min(int(k["interval_days"]) * 2, MAX_INTERVAL)
        else:
            interval = INTERVALS.get(after, 1)
    k["mastery"] = after
    if args.confidence is not None:
        k["confidence"] = int(args.confidence)
    k["last_reviewed"] = day.isoformat()
    k["interval_days"] = interval
    k["next_review"] = (day + dt.timedelta(days=interval)).isoformat() if after > 0 else None
    k.setdefault("evidence", []).append({
        "date": day.isoformat(), "source": args.source, "ref": args.ref,
        "result": args.result or "", "mastery_after": after})
    if args.misconception:
        add_misconception(k, args.misconception, day)
    save_json(ws.knowledge_path, know)
    print(f"{args.concept}: mastery {before} -> {after}, next review {k['next_review']}")
    return 0


def cmd_set_status(ws: Workspace, args) -> int:
    day = today(args).isoformat()
    prog = ws.progress()
    it = prog.setdefault("items", {}).setdefault(args.item, {"type": guess_type(args.item), "status": "not_started"})
    allowed = GATE_STATUSES if it.get("type") == "gate" else ITEM_STATUSES
    if args.status not in allowed:
        sys.exit(f"error: status must be one of {sorted(allowed)}")
    if args.status == "skipped_proved" and not (args.evidence or it.get("evidence")):
        sys.exit("error: skipped_proved needs --evidence (diagnostic result)")
    if args.status == "in_progress" and not it.get("started"):
        it["started"] = day
    if args.status in ("done", "passed", "skipped_proved"):
        it["completed"] = day
        it.setdefault("started", day)
    it["status"] = args.status
    if args.score is not None:
        it["score"] = float(args.score)
    if args.evidence:
        it.setdefault("evidence", []).append(args.evidence)
    if it.get("type") == "lesson" and args.status == "in_progress":
        prog.setdefault("current", {}).update({"unit": args.item.split("-")[0], "lesson": args.item})
    save_json(ws.progress_path, prog)
    print(f"{args.item}: {args.status}")
    return 0


def guess_type(item: str) -> str:
    if item.startswith("GATE-"):
        return "gate"
    if item.startswith("CAP-"):
        return "increment"
    if item.endswith("-EX"):
        return "exercise"
    if LESSON_ID.match(item):
        return "lesson"
    return "other"


def cmd_init_progress(ws: Workspace, args) -> int:
    prog = ws.progress()
    prog.setdefault("schema", SCHEMA)
    learner = prog.setdefault("learner", {})
    learner.setdefault("name", "")
    learner.setdefault("started", today(args).isoformat())
    items = prog.setdefault("items", {})
    added = 0

    def add(iid, typ):
        nonlocal added
        if iid not in items:
            items[iid] = {"type": typ, "status": "not_started"}
            added += 1

    for uid in ws.unit_order():
        if uid not in ws.syllabi:
            continue
        _, syl = ws.syllabi[uid]
        for m in syl.get("modules", []):
            for l in m.get("lessons", []):
                add(l["id"], "lesson")
                if l.get("exercises"):
                    add(l["id"] + "-EX", "exercise")
            if m.get("exercises"):
                add(m["id"] + "-EX", "exercise")
        if syl.get("capstone_increment"):
            add(f"CAP-{uid}", "increment")
        add(syl.get("gate", {}).get("id", f"GATE-{uid}"), "gate")
    save_json(ws.progress_path, prog)
    if not ws.knowledge_path.exists():
        save_json(ws.knowledge_path, {"schema": SCHEMA, "concepts": {}})
    (ws.root / "progress" / "journal").mkdir(parents=True, exist_ok=True)
    print(f"progress initialised: {added} new item(s), {len(items)} total")
    return 0


# ---------------------------------------------------------------- next / dashboard
def next_lesson(ws: Workspace):
    prog = ws.progress().get("items", {})
    know = ws.knowledge().get("concepts", {})
    where = ws.concept_lesson()
    for uid in ws.unit_order():
        for l in ws.lessons(uid):
            st = prog.get(l["id"], {}).get("status", "not_started")
            if st in ("done", "skipped_proved"):
                continue
            weak = []
            for cid in l.get("prerequisites", []):
                m = int(know.get(cid, {}).get("mastery", 0))
                src = where.get(cid)
                src_done = prog.get(src, {}).get("status") in ("done", "skipped_proved") if src else True
                if m < 2 and (src is None or src_done or src != l["id"]):
                    weak.append((cid, m, src))
            return uid, l, st, weak
    return None


def cmd_next(ws: Workspace, args) -> int:
    nxt = next_lesson(ws)
    items = ws.progress().get("items", {})
    for uid, gid, problem in ws.gate_issues(items):
        print(f"Gate {gid} ({uid}) is {problem} — {'plan remediation via course-adapt' if problem == 'failed' else 'attempt the gate'}")
    if not nxt:
        units_wo = [u for u in ws.unit_order() if u not in ws.syllabi and not u.startswith("E")]
        if units_wo:
            print(f"All written lessons done. Next unit without syllabus: {units_wo[0]} → run course-syllabus.")
        else:
            print("Nothing left — consider electives or course-adapt.")
        return 0
    uid, l, st, weak = nxt
    order = ws.unit_order()
    skipped = [u for u in order[:order.index(uid)] if u not in ws.syllabi and not u.startswith("E") and u != "CP"]
    if skipped:
        print(f"Note: earlier unit(s) without a syllabus: {', '.join(skipped)} — write them (course-syllabus) or prove them (diagnostic).")
    print(f"Next: {l['id']} — {l.get('title')} ({st}) file={l.get('file')} status={l.get('status', 'planned')}")
    if l.get("status", "planned") == "planned":
        print("  lesson file not written yet → run course-lesson first")
    for cid, m, src in weak:
        print(f"  weak prerequisite: {cid} mastery={m} (taught in {src or 'not yet in any syllabus'}) → review before starting")
    blockers = gate_blockers(ws, uid)
    for dep, gid, st in blockers:
        print(f"  gate {gid} of prerequisite unit {dep} is {st} → pass it (or run course-adapt) before starting {uid}")
    due_n = len(due(ws.knowledge(), today(args)))
    if due_n:
        print(f"  {due_n} concept(s) due for review — do those first (review-queue)")
    return 0


def gate_blockers(ws: Workspace, uid: str) -> list[tuple[str, str, str]]:
    """Prerequisite units (depends_on) whose gate is not passed."""
    items = ws.progress().get("items", {})
    out = []
    for dep in (ws.unit(uid) or {}).get("depends_on", []):
        gid = ws.gate_id(dep)
        st = items.get(gid, {}).get("status", "not_started")
        if st != "passed" and items.get(gid) is not None:
            out.append((dep, gid, st))
    return out


def bar(frac: float, width: int = 20) -> str:
    n = round(frac * width)
    return "█" * n + "░" * (width - n)


def cmd_dashboard(ws: Workspace, args) -> int:
    day = today(args)
    prog = ws.progress()
    items = prog.get("items", {})
    know = ws.knowledge().get("concepts", {})
    names = ws.all_concepts()
    lines = [f"# Dashboard — {ws.course.get('title')}", "",
             f"> Generated by `course_state.py dashboard` on {day.isoformat()}. Do not edit by hand.", ""]

    total = done = 0
    rows = []
    for uid in ws.unit_order():
        u = ws.unit(uid) or {}
        if u.get("status") == "backlog":
            continue
        ls = ws.lessons(uid)
        d = sum(1 for l in ls if items.get(l["id"], {}).get("status") in ("done", "skipped_proved"))
        total += len(ls)
        done += d
        gate = items.get(ws.gate_id(uid), {}).get("status", "—")
        cap = items.get(f"CAP-{uid}", {}).get("status", "—")
        frac = d / len(ls) if ls else 0
        syl = "✓" if uid in ws.syllabi else "—"
        rows.append(f"| {uid} | {u.get('title', '')} | {syl} | {bar(frac, 10)} {d}/{len(ls)} | {cap} | {gate} |")
    overall = done / total if total else 0
    lines += ["## Overview", "",
              f"- Lessons: **{done}/{total}** {bar(overall)} {overall:.0%} (of lessons written into syllabi)",
              f"- Concepts tracked: {len(know)} / {len(names)} defined",
              f"- Current: {prog.get('current', {}).get('lesson', '—')}", ""]
    lines += ["## Units", "", "| Unit | Title | Syllabus | Lessons | Capstone | Gate |", "|---|---|---|---|---|---|", *rows, ""]

    hist = {i: 0 for i in range(5)}
    for k in know.values():
        hist[int(k.get("mastery", 0))] += 1
    if know:
        lines += ["## Mastery", "", "```mermaid", "pie showData title Concepts by mastery level"]
        for lvl, n in hist.items():
            if n:
                lines.append(f'  "{lvl}" : {n}')
        lines += ["```", ""]

    d_items = due(ws.knowledge(), day)
    lines += ["## Due for review", ""]
    lines += [f"- `{cid}` {names.get(cid, ('', {}))[1].get('title', '')} — mastery {k.get('mastery')}, due {k.get('next_review')}"
              for cid, k in d_items] or ["- none"]
    lines.append("")

    weak = sorted(((cid, k) for cid, k in know.items() if int(k.get("mastery", 0)) <= 1), key=lambda x: x[0])
    gaps = [(cid, k) for cid, k in know.items()
            if k.get("confidence") and int(k["confidence"]) - 1 > int(k.get("mastery", 0))]
    mis = sorted(((cid, m) for cid, k in know.items() for m in k.get("misconceptions", []) if m.get("count", 1) >= 2),
                 key=lambda x: -x[1]["count"])
    lines += ["## Signals for course-adapt", ""]
    lines += [f"- Weak (mastery ≤ 1): `{cid}`" for cid, _ in weak[:10]] or ["- Weak: none"]
    lines += [f"- Over-confident: `{cid}` confidence {k['confidence']} vs mastery {k.get('mastery')}" for cid, k in gaps[:10]]
    lines += [f"- Repeated misconception ×{m['count']}: `{cid}` — {m['note']}" for cid, m in mis[:10]]
    lines += [f"- Gate {problem}: `{gid}` ({uid})" for uid, gid, problem in ws.gate_issues(items)]
    lines.append("")

    nxt = next_lesson(ws)
    lines += ["## Next", ""]
    if nxt:
        uid, l, st, w = nxt
        lines.append(f"- **{l['id']} — {l.get('title')}** ({st})")
        lines += [f"  - review first: `{cid}` (mastery {m})" for cid, m, _ in w]
        lines += [f"  - blocked by gate `{gid}` of {dep} ({gst})" for dep, gid, gst in gate_blockers(ws, uid)]
    else:
        lines.append("- Write the next syllabus (course-syllabus) or pick an elective.")
    lines.append("")
    out = ws.root / "progress" / "DASHBOARD.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote {out.relative_to(ws.root)} — {done}/{total} lessons, {len(d_items)} due")
    return 0


# ---------------------------------------------------------------- main
def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("workspace", type=Path)
        sp.add_argument("--date", help="override today (YYYY-MM-DD)")
        return sp

    common(sub.add_parser("validate"))
    common(sub.add_parser("dashboard"))
    common(sub.add_parser("review-queue"))
    common(sub.add_parser("next"))
    common(sub.add_parser("init-progress"))
    r = common(sub.add_parser("record"))
    r.add_argument("--concept", required=True)
    r.add_argument("--mastery", type=int)
    r.add_argument("--confidence", type=int)
    r.add_argument("--source", required=True, choices=["teach", "exercise", "quiz", "capstone", "diagnostic", "review", "gate", "self"])
    r.add_argument("--ref", required=True)
    r.add_argument("--result")
    r.add_argument("--misconception")
    r.add_argument("--failed-review", action="store_true")
    s = common(sub.add_parser("set-status"))
    s.add_argument("--item", required=True)
    s.add_argument("--status", required=True)
    s.add_argument("--score")
    s.add_argument("--evidence")

    args = p.parse_args(argv)
    ws = Workspace(args.workspace)
    handler = {
        "validate": cmd_validate, "dashboard": cmd_dashboard, "review-queue": cmd_review_queue,
        "record": cmd_record, "set-status": cmd_set_status, "next": cmd_next, "init-progress": cmd_init_progress,
    }[args.cmd]
    return handler(ws, args)


if __name__ == "__main__":
    sys.exit(main())
