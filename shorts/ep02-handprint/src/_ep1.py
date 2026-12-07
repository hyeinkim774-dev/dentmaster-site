"""Shared engine from episode 1: put its src on the path and load its shot helpers as `ep1`."""
import importlib.util
import os
import sys

EP1_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'hail-wedding', 'src'))
if EP1_SRC not in sys.path:
    sys.path.insert(1, EP1_SRC)

_spec = importlib.util.spec_from_file_location('ep1shots', os.path.join(EP1_SRC, 'shots.py'))
ep1 = importlib.util.module_from_spec(_spec)
sys.modules['ep1shots'] = ep1
_spec.loader.exec_module(ep1)

ROOT2 = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
