"""Read the Standing Idle cycle out of a compiled round step-script directory."""
from dataclasses import dataclass

import kof_compiler as compiler
import svc_solo_slice as svc


@dataclass(frozen=True)
class IdleStep:
    frame: int          # frame word of the step's first layer (flips and pose number)
    ticks: int
    sound: int | None   # sound word the step requests, None when silent
    restarts: bool      # the step sends the script back to its first step


def compiled_idle_cycle(steps):
    """Decode Standing Idle (action `ACT_IDLE`) from the directory `round_fighter.round_tables` returns."""
    start = 2 * svc.word(steps, 2 * compiler.ACT_IDLE)
    return [IdleStep(step['layers'][0][0], step['duration'], step['sound'],
                     bool(step['control_a'] & svc.END_RESTART))
            for step in svc.decode_script(steps, start)]
