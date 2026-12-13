"""
Ommer tests, whose fixtures `tools/etc.py ommers` writes.

`fill` cannot build blocks with ommers, so the tests in `cases.py` are not
pytest tests, and the file name keeps `fill` from collecting them. The
engine that runs them is `tools/ommers/`.
"""
