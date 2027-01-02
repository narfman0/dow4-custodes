"""The buildings of the Custodes in the pack: those of the Inquisition (its art/buildings) in gold, with a still golden light and without smoke. See dow4-factions tools/remake/addstages_install.py."""
import os
import runpy

INQ = os.environ.get("INQ") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../dow4-inquisition")
B = runpy.run_path(f"{INQ}/art/buildings/fx.py")["table"]("cus", ("#ffc864", False))
