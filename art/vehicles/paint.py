"""paint.py: PALETTE and SHARE of the infantry, read from ../kits.py, so vehicles always carry the same paints (rebuild them after a change there)"""
import importlib.util
import os
_s = importlib.util.spec_from_file_location("infantry_kits", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kits.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
PALETTE, SHARE = _m.PALETTE, _m.SHARE
