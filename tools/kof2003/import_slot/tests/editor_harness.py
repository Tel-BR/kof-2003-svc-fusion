"""Shared set-up for the Crop Adjuster tests (later editor tickets reuse it).

``open_editor`` builds the editor with synthetic palette stores and, when Tk itself cannot
start, skips the test instead of failing it. The owner's Windows Python sometimes raises
``tcl_findLibrary`` on a cold start; that is retried first because a second start usually works.
"""
from __future__ import annotations

import os
from pathlib import Path
import sys
import time
import tkinter as tk

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from crop_adjuster import CropAdjusterApp
from custom_palettes import save_custom_palettes

ROOT = Path(__file__).resolve().parents[4]
ASSETS = Path(os.environ.get("SVC_EDITOR_TEST_ASSETS", ROOT / "private"))
PROGRAM = ASSETS / "work/decryption-mame/results/svc-program-mame/maincpu.bin"
GRAPHICS = ASSETS / "work/decryption-mame/results/svc-assets-mame/sprites.bin"

TK_START_FAILURES = ("tcl_findlibrary", "init.tcl", "no display name", "couldn't connect to display")
TK_RETRIES = 3


def require_roms():
    if not PROGRAM.is_file() or not GRAPHICS.is_file():
        pytest.skip("bring your own decrypted SVC ROMs under private/")


def open_editor(palette_storage: Path | None = None, retries: int = TK_RETRIES) -> CropAdjusterApp:
    """A withdrawn editor, or a skipped test when Tk cannot start (after ``retries`` tries)."""
    require_roms()
    last = None
    for attempt in range(retries):
        try:
            app = CropAdjusterApp(assets_private=ASSETS, palette_storage=palette_storage)
        except (tk.TclError, RuntimeError) as exc:
            last = exc
            if not any(text in str(exc).lower() for text in TK_START_FAILURES):
                raise
            time.sleep(0.2 * (attempt + 1))
            continue
        app.withdraw()
        return app
    pytest.skip(f"Tkinter unavailable: {last}")


def synthetic_store(folder: Path, store: dict) -> Path:
    """Write a palette store of made-up C/D colors; the editor never touches the real one."""
    save_custom_palettes(store, folder / "custom_palettes.json")
    return folder


def set_crops(app: CropAdjusterApp, fighter: str, *, head=None, victory_x=None, order_x=None):
    """Put made-up crops on a fighter's profile (the editor reads them from there)."""
    profile = app.profiles[fighter]
    if head is not None:
        profile["head_crop"] = tuple(head)
    if victory_x is not None:
        profile["victory_crop_x"] = victory_x
    if order_x is not None:
        profile["order_crop_x"] = order_x
