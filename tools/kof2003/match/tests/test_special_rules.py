"""The projectile-rule checker must not pass a run that did not exercise its rule."""
import pytest

from match.special_rules import CLASH_FOES, RULES, Outcome, judge

STOCK = Outcome(lost=0, own_lost=8, entries=1, projectiles=0, flight=0, after_hit=0, reaction=0, idle_at_end=True)


def test_a_struck_thrower_that_matches_stock_passes():
    judge("struck-startup", STOCK, STOCK)


def test_every_height_of_stock_projectile_is_a_clash_rule():
    assert [rule for rule in RULES if rule.startswith("clash")] == ["clash-" + height for height in CLASH_FOES]
    assert list(CLASH_FOES) == ["floor", "low", "mid", "high"]


@pytest.mark.parametrize("rule, own, message", [
    ("struck-startup", STOCK._replace(own_lost=0), "not exercised"),
    ("struck-startup", STOCK._replace(projectiles=1), "projectiles"),
    ("struck-startup", STOCK._replace(idle_at_end=False), "Standing Idle"),
    ("clash-mid", STOCK._replace(own_lost=0, flight=0, rival=1), "no projectile flew"),
    ("clash-low", STOCK._replace(own_lost=0, flight=9, rival=0), "never appeared"),
    ("clash-floor", STOCK._replace(lost=6, own_lost=11, flight=9, rival=1), "a life bar changed"),
    ("guard", STOCK._replace(lost=9), "not chip damage"),
])
def test_a_wrong_or_vacuous_outcome_is_refused(rule, own, message):
    with pytest.raises(ValueError, match=message):
        judge(rule, own, STOCK)
