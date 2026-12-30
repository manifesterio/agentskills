.PHONY: check

# The one gate: the unit tests, then the size budget.
check:
	python3 -m unittest discover -s tests -t . -q
	tools/loc.sh
