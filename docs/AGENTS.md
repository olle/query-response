# Query/Response Documentation

This is where we write about and gather information around the messaging
pattern Query/Response. It's always written "Query/Response". Documents are
written with Markdown, and are aimed at supporting multiple output channels:
web pages, talks with slides, source code documentation and longer written
texts, such as articles or books.

Writing should be in american english. The texts should be easy to understand,
well meaning and humane tone of voice. Positivity and optimism.

## Tooling

Doc tooling (indexing, linking, embedding) lives in this folder. It is managed
with `uv`/`mise` via `docs/mise.toml`, `docs/pyproject.toml`, `docs/.python-version`.
From the repo root:

- `make -C docs refs` / `make -C docs index` — list or JSON-export section refs.
- `make -C docs show REF=docs/introduction.md#the-problem HEADING=0 LINES=3 ELLIPSIS=…` — extract a section with deterministic filters.
- `make -C docs resolve IN=page.md OUT=build/page.md` — expand `<!-- include: path#id | ... -->` directives.

Sections are headings (auto-slugged) plus explicit spans
`<!-- mark: name -->…<!-- /mark: name -->`.
