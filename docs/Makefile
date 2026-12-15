.PHONY: help index refs show resolve

PYTHON := uv run --project docs python
MDX := docs/scripts/mdx.py
ROOT := ..
ORDER := order.txt

# Files in semantic order (root-relative paths as listed in order.txt)
DOCS := $(shell sed '/^[[:space:]]*$$/d' $(ORDER))

help:
	@echo "Targets (run from docs/):"
	@echo "  help                 Show this help (default)"
	@echo "  index                Print JSON section index"
	@echo "  refs                 List section refs (path#slug)"
	@echo "  show REF=<ref>       Print a section (filters: HEADING=0 LEVEL=+1 LINES=N PARAGRAPHS=N ELLIPSIS=...)"
	@echo "  resolve IN=<f> [OUT=<f>]  Expand <!-- include: ... --> directives"

index:
	@cd $(ROOT) && $(PYTHON) $(MDX) index $(DOCS)

refs:
	@cd $(ROOT) && $(PYTHON) $(MDX) refs $(DOCS)

# Example: make show REF=docs/introduction.md#the-problem HEADING=0 LINES=5 ELLIPSIS=…
show:
	@cd $(ROOT) && $(PYTHON) $(MDX) show "$(REF)" $(DOCS) $(if $(HEADING),$(if $(filter 0,$(HEADING)),--no-heading,)) $(if $(LEVEL),--level $(LEVEL),) $(if $(LINES),--lines $(LINES),) $(if $(PARAGRAPHS),--paragraphs $(PARAGRAPHS),) $(if $(ELLIPSIS),--ellipsis "$(ELLIPSIS)",)

resolve:
	@cd $(ROOT) && $(PYTHON) $(MDX) resolve "$(IN)" $(if $(OUT),-o "$(OUT)",) $(DOCS)
