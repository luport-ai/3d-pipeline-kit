#!/usr/bin/env python3
"""Entry point; all paths are resolved relative to this portable package."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'skills/3d-pipeline-setup/scripts/pipeline3d.py'),run_name='__main__')
