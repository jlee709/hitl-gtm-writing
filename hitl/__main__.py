"""Entry point. Works as `python3 hitl ...` (path to this folder) or `python3 -m hitl ...`."""

import sys
from pathlib import Path

sys.path[0] = str(Path(__file__).resolve().parent.parent)

from hitl.cli import main  # noqa: E402

main()
