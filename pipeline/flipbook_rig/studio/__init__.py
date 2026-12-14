"""studio: reusable 2D character pipeline (skeletons, looks, parts, props, motions, scenes). See README.md."""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
for _p in (_here, os.path.join(_here, "rig")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
