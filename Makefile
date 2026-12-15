.PHONY: help out

# Default target
help:
	@echo "Targets:"
	@echo "  help  Show this help (default)"
	@echo "  out   Print all docs/ content to stdout in semantic order"
	@echo ""
	@echo "Doc tooling targets live in docs/ (run: make -C docs <target>)"

# Gather all content under docs/ in a semantically meaningful order.
# Order is defined in docs/order.txt (one path per line).
DOCS := $(shell sed '/^[[:space:]]*$$/d' docs/order.txt)

out:
	@cat $(DOCS)
