"""Builds every piece: python build.py  (writes SVGs, previews, index.json, index.html)."""
import sys, importlib
import lib
MODULES = ['billboards_a', 'billboards_b', 'newspapers', 'notices', 'menus', 'signs', 'cargo', 'wayfinding']
only = sys.argv[1:]
for m in MODULES:
    mod = importlib.import_module(m)
    for fn in mod.ALL:
        fn()
lib.write_index()
print(len(lib.INDEX), 'pieces')
