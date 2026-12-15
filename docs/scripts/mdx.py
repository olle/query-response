#!/usr/bin/env python3
"""Index and extract/link/embed sections from Query/Response markdown docs.

Sections are identified by headings (slugged) and by explicit markers:
  <!-- mark: name --> ... <!-- /mark: name -->

Refs are "path#id" (e.g. docs/introduction.md#the-problem) or just "#id"/"id"
when unambiguous across the indexed docs.

Include directive (a line by itself) is replaced by the referenced content:
  <!-- include: docs/introduction.md#the-problem -->
  <!-- include: docs/introduction.md#the-problem | lines=3 ellipsis=… -->
  <!-- include: docs/introduction.md#the-problem | paragraphs=1 ellipsis=… -->
  <!-- include: docs/introduction.md#the-problem | heading=0 -->
  <!-- include: docs/introduction.md#the-problem | level=+1 -->

Filters (all optional, applied in order): heading (0 drops leading heading),
level (+/-N shifts heading levels), lines/paragraphs (truncate), ellipsis (appended
when truncated).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Tuple

MARK_START = re.compile(r"<!--\s*mark:\s*([A-Za-z0-9][A-Za-z0-9._:-]*)\s*-->")
MARK_END = re.compile(r"<!--\s*/mark:\s*([A-Za-z0-9][A-Za-z0-9._:-]*)\s*-->")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)(?:\s+#+\s*)?$")
INCLUDE = re.compile(r"^<!--\s*include:\s*(.+?)\s*-->$")
FENCE = re.compile(r"^(```|~~~)")


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[`*_~\[\]()]", "", text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "section"


@dataclass
class Section:
    ref: str
    file: str
    id: str
    kind: str  # heading | mark
    title: str
    level: int  # 0 for marks
    line_start: int  # 1-based, inclusive
    line_end: int  # 1-based, inclusive
    text: str

    def to_index(self) -> dict:
        d = asdict(self)
        # keep text out of the compact index; show command reads source
        d.pop("text", None)
        return d


def read_lines(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def parse_sections(path: str) -> List[Section]:
    lines = read_lines(path)
    sections: List[Section] = []
    used_slugs: Dict[str, int] = {}

    # collect headings first (skip fenced code blocks)
    headings: List[Tuple[int, int, str, str]] = []  # (line_idx, level, title, slug)
    in_fence = False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            base = slugify(title)
            n = used_slugs.get(base, 0) + 1
            used_slugs[base] = n
            slug = base if n == 1 else f"{base}-{n}"
            headings.append((i, level, title, slug))

    # build heading sections with extent: until next heading of same or higher level
    for idx, (line_i, level, title, slug) in enumerate(headings):
        end = len(lines)  # exclusive
        for j in range(idx + 1, len(headings)):
            next_i, next_level, _, _ = headings[j]
            if next_level <= level:
                end = next_i
                break
        text = "\n".join(lines[line_i:end]).rstrip() + "\n"
        sections.append(Section(
            ref=f"{path}#{slug}", file=path, id=slug, kind="heading",
            title=title, level=level, line_start=line_i + 1, line_end=end, text=text,
        ))

    # explicit markers (may nest? no, but be forgiving; ignore fences)
    in_fence = False
    stack: List[Tuple[str, int]] = []
    for i, line in enumerate(lines):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = MARK_START.match(line.strip())
        if m:
            stack.append((m.group(1), i))
            continue
        m = MARK_END.match(line.strip())
        if m:
            name = m.group(1)
            if stack and stack[-1][0] == name:
                _, start_i = stack.pop()
                # content excludes marker lines
                inner_start = start_i + 1
                inner_end = i
                text = "\n".join(lines[inner_start:inner_end]).rstrip() + "\n"
                # avoid clobbering a heading slug: keep marker ref as-is but unique per file
                ref_id = name
                sections.append(Section(
                    ref=f"{path}#{ref_id}", file=path, id=ref_id, kind="mark",
                    title=name, level=0, line_start=start_i + 1, line_end=i + 1, text=text,
                ))
            # mismatched end markers are ignored
    return sections


def load_order(docs_dir: str = "docs", order_file: str = "docs/order.txt") -> List[str]:
    if os.path.exists(order_file):
        paths = []
        for line in read_lines(order_file):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            paths.append(line)
        return paths
    # fallback: all md under docs_dir
    out = []
    for root, _, files in os.walk(docs_dir):
        for name in sorted(files):
            if name.endswith(".md"):
                out.append(os.path.join(root, name))
    return sorted(out)


def build_index(paths: List[str]) -> List[Section]:
    all_sections: List[Section] = []
    for p in paths:
        if os.path.exists(p):
            all_sections.extend(parse_sections(p))
    return all_sections


def resolve_ref(ref: str, sections: List[Section], base_file: Optional[str] = None) -> Section:
    ref = ref.strip()
    # normalize
    if ref.startswith("#"):
        ref = (base_file or "") + ref
    # exact ref
    for s in sections:
        if s.ref == ref:
            return s
    # path#id where path may be basename
    if "#" in ref:
        path, sid = ref.split("#", 1)
        # exact path+id
        for s in sections:
            if s.file == path and s.id == sid:
                return s
        # basename match
        matches = [s for s in sections if os.path.basename(s.file) == os.path.basename(path) and s.id == sid]
        if len(matches) == 1:
            return matches[0]
        # id only fallback
        matches = [s for s in sections if s.id == sid]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise KeyError(f"ambiguous ref '{ref}' matches: {', '.join(m.ref for m in matches)}")
    else:
        # id only
        matches = [s for s in sections if s.id == ref]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise KeyError(f"ambiguous ref '{ref}' matches: {', '.join(m.ref for m in matches)}")
    raise KeyError(f"unknown ref '{ref}'")


def shift_headings(text: str, delta: int) -> str:
    if delta == 0:
        return text
    out = []
    in_fence = False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence:
            m = HEADING.match(line)
            if m:
                level = len(m.group(1))
                new = min(6, max(1, level + delta))
                line = "#" * new + line[level:]
        out.append(line)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def drop_leading_heading(text: str) -> str:
    lines = text.splitlines()
    if lines and HEADING.match(lines[0]):
        lines = lines[1:]
        if lines and lines[0] == "":
            lines = lines[1:]
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def truncate_lines(text: str, n: int, ellipsis: Optional[str]) -> str:
    lines = text.rstrip("\n").splitlines()
    if len(lines) <= n:
        return text
    out = lines[:n]
    if ellipsis:
        out.append(ellipsis)
    return "\n".join(out) + "\n"


def truncate_paragraphs(text: str, n: int, ellipsis: Optional[str]) -> str:
    # paragraphs separated by blank lines; keep heading with first paragraph
    parts = re.split(r"(\n\s*\n)", text.strip("\n"))
    # parts alternates [para, sep, para, sep, ...]
    paras = []
    i = 0
    while i < len(parts):
        chunk = parts[i]
        sep = parts[i + 1] if i + 1 < len(parts) else ""
        if chunk.strip() == "":
            i += 2
            continue
        paras.append(chunk)
        i += 2
    if len(paras) <= n:
        return text if text.endswith("\n") else text + "\n"
    out = "\n\n".join(paras[:n])
    if ellipsis:
        out = out + "\n\n" + ellipsis
    return out + "\n"


def apply_filters(text: str, params: Dict[str, str]) -> str:
    if params.get("heading", "1") in ("0", "false", "no"):
        text = drop_leading_heading(text)
    if "level" in params:
        v = params["level"]
        delta = int(v)
        text = shift_headings(text, delta)
    ellipsis = params.get("ellipsis")
    if "paragraphs" in params:
        text = truncate_paragraphs(text, int(params["paragraphs"]), ellipsis)
    elif "lines" in params:
        text = truncate_lines(text, int(params["lines"]), ellipsis)
    elif ellipsis and "paragraphs" not in params and "lines" not in params:
        # ellipsis alone does nothing
        pass
    return text


def parse_include(line: str) -> Optional[Tuple[str, Dict[str, str]]]:
    m = INCLUDE.match(line.strip())
    if not m:
        return None
    body = m.group(1).strip()
    if "|" in body:
        ref, param_str = body.split("|", 1)
        ref = ref.strip()
        params: Dict[str, str] = {}
        for token in param_str.strip().split():
            if "=" in token:
                k, v = token.split("=", 1)
                params[k.strip()] = v.strip()
            else:
                params[token.strip()] = "1"
        return ref, params
    return body.strip(), {}


def resolve_includes(text: str, sections: List[Section], base_file: Optional[str] = None, depth: int = 0) -> str:
    if depth > 8:
        raise RuntimeError("include nesting too deep (cycle?)")
    out = []
    for line in text.splitlines():
        parsed = parse_include(line)
        if parsed:
            ref, params = parsed
            sec = resolve_ref(ref, sections, base_file=base_file)
            content = apply_filters(sec.text, params)
            # recursively resolve includes inside the included content
            content = resolve_includes(content, sections, base_file=sec.file, depth=depth + 1)
            out.append(content.rstrip("\n"))
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def cmd_index(args: argparse.Namespace) -> int:
    paths = args.files or load_order()
    sections = build_index(paths)
    data = {
        "files": paths,
        "sections": [s.to_index() for s in sections],
    }
    json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    paths = args.files or load_order()
    sections = build_index(paths)
    sec = resolve_ref(args.ref, sections)
    sys.stdout.write(apply_filters(sec.text, args.params))
    return 0


def cmd_resolve(args: argparse.Namespace) -> int:
    paths = args.files or load_order()
    sections = build_index(paths)
    with open(args.input, "r", encoding="utf-8") as f:
        src = f.read()
    out = resolve_includes(src, sections, base_file=args.input)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
    else:
        sys.stdout.write(out)
    return 0


def cmd_refs(args: argparse.Namespace) -> int:
    paths = args.files or load_order()
    sections = build_index(paths)
    for s in sections:
        kind = f"{s.kind}:{s.level}" if s.kind == "heading" else s.kind
        print(f"{s.ref}\t{kind}\t{s.title}")
    return 0


def main(argv: List[str]) -> int:
    p = argparse.ArgumentParser(prog="mdx", description="Markdown section index/extract/resolve")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("index", help="emit JSON index of sections")
    pi.add_argument("files", nargs="*", help="files (default: docs/order.txt)")
    pi.set_defaults(func=cmd_index)

    ps = sub.add_parser("show", help="print a section by ref")
    ps.add_argument("ref", help="section ref, e.g. docs/introduction.md#the-problem")
    ps.add_argument("files", nargs="*", help="files to index (default: docs/order.txt)")
    ps.add_argument("--no-heading", action="store_true", help="drop leading heading")
    ps.add_argument("--level", type=int, default=None, help="shift heading levels by delta")
    ps.add_argument("--lines", type=int, default=None)
    ps.add_argument("--paragraphs", type=int, default=None)
    ps.add_argument("--ellipsis", default=None)
    ps.set_defaults(func=cmd_show)

    pr = sub.add_parser("resolve", help="expand <!-- include: ... --> directives in a file")
    pr.add_argument("input")
    pr.add_argument("-o", "--output")
    pr.add_argument("files", nargs="*", help="files to index (default: docs/order.txt)")
    pr.set_defaults(func=cmd_resolve)

    prf = sub.add_parser("refs", help="list all refs (tab-separated)")
    prf.add_argument("files", nargs="*")
    prf.set_defaults(func=cmd_refs)

    args = p.parse_args(argv)
    # collect filter params for show
    if args.cmd == "show":
        params: Dict[str, str] = {}
        if args.no_heading:
            params["heading"] = "0"
        if args.level is not None:
            params["level"] = str(args.level)
        if args.lines is not None:
            params["lines"] = str(args.lines)
        if args.paragraphs is not None:
            params["paragraphs"] = str(args.paragraphs)
        if args.ellipsis is not None:
            params["ellipsis"] = args.ellipsis
        args.params = params
    else:
        args.params = {}
    try:
        return args.func(args)
    except KeyError as e:
        print(f"mdx: {e}", file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(f"mdx: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
