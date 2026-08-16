#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI shim. Implementation lives in src/huyou_ip_studio/generate.py."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from huyou_ip_studio.generate import main

if __name__ == "__main__":
    main()
