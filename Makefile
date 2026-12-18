PYTHON ?= python3
PYRIGHT ?= pyright
RUFF ?= ruff

.PHONY: lint typecheck test site-check release-gate prove-red

lint:
	$(PYTHON) -m py_compile tools/*.py tools/control-muos-theme companion/*.py tests/*.py
	$(PYTHON) tools/layout_spec.py
	@if command -v $(RUFF) >/dev/null 2>&1; then \
		$(RUFF) check companion tools tests; \
	else \
		echo "SKIP: ruff not installed locally (install with: pip install -r requirements-qa.txt)"; \
	fi

typecheck:
	@if command -v $(PYRIGHT) >/dev/null 2>&1; then \
		$(PYRIGHT); \
	else \
		echo "SKIP: pyright not installed locally (install with: pip install -r requirements-qa.txt)"; \
	fi

test:
	$(PYTHON) -m unittest discover -s tests -v

site-check:
	$(PYTHON) tools/build-site.py --check

prove-red:
	bash tools/prove-red.sh origin/main

# Run before tagging any RC or final release.
release-gate: lint typecheck site-check
	@if command -v magick >/dev/null 2>&1 || command -v convert >/dev/null 2>&1; then \
		REQUIRE_RELEASE_ARTIFACTS=1 REQUIRE_PIXEL_TESTS=1 $(PYTHON) -m unittest discover -s tests -v; \
	else \
		REQUIRE_RELEASE_ARTIFACTS=1 $(PYTHON) -m unittest discover -s tests -v; \
	fi
	@echo "PASS: release-gate checks succeeded."
