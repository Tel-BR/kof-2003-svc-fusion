"""Compare the recovered Rehearsal with the owner's Selection and exercise real tags."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from PIL import ImageChops

from match.intro_proof import clean_native_run, read_png
from match.run import ROOT, run_native


def test_selection_order_and_leader_tags(monkeypatch):
    target = os.getenv('KOF_RECOVERED_CANDIDATE')
    if not target:
        pytest.skip('set KOF_RECOVERED_CANDIDATE to the prepared private candidate')
    candidate = Path(target).resolve(strict=True)
    selection = Path(os.environ['KOF_APPROVED_SELECTION']).resolve(strict=True)
    private = (ROOT / 'private').resolve()
    assert all(path.is_relative_to(private) for path in (candidate, selection))
    monkeypatch.delenv('SELECTION_DIAG', raising=False)

    def replay(build, script, frames, output):
        run_native(candidate / script, max(frames) + 2, frames, output,
                   player=build / 'build/KOF 2003.exe', rom_path=build / 'roms',
                   verify=False, runner=clean_native_run, environment={'KOF_NATIVE_PROBE_FIRST': '0'})

    with TemporaryDirectory(dir=candidate) as temporary:
        work = Path(temporary)
        menus = [3790, 3801, 3925, 3960, 4160, 4452]
        for slot in ('30', '31'):
            script = f'round-intro-{slot}.txt'
            before, after = work / f'{slot}-selection', work / f'{slot}-candidate'
            replay(selection, script, menus, before)
            replay(candidate, script, menus, after)
            for frame in menus:
                diff = ImageChops.difference(read_png(before, frame), read_png(after, frame))
                assert diff.getbbox() is None, (script, frame, diff.getbbox())

        # At the fixed HUD scale each three-pixel tip is white while its leader is active.
        # Background pixels can change when a tag scrolls the stage.
        tags = {5200: True, 5450: False, 6150: False, 6700: True}
        replay(candidate, 'leader-tags.txt', list(tags), work / 'tags')
        for frame, leader_active in tags.items():
            image = read_png(work / 'tags', frame)
            for tip in ((18, 19, 20), (299, 300, 301)):
                assert all(image.getpixel((x, 19)) == (255, 255, 255) for x in tip) == leader_active, (frame, tip)
