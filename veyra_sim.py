"""Search Veyra party Attack Patterns for Grand Mage damage (units: 1 = one Slash)."""
import itertools
import json
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger("veyra_sim")


@dataclass(frozen=True)
class Skill:
    """Token cost and damage multiplier of one skill."""

    cost: int
    mult: float


SKILLS: dict[str, Skill] = {
    "Slash": Skill(0, 1), "Power Slash": Skill(9, 12), "Fireball": Skill(6, 8),
    "Arcane Sacrifice": Skill(3, 2), "Meteor Sigil": Skill(6, 9),
    "Mana Collapse": Skill(12, 20), "Elemental Dominion": Skill(8, 12),
    "Astral Cataclysm": Skill(15, 28),  # logged primary hit, charge included
}
EXPLOSION = 6.0  # Meteor delayed hit, estimated from the log
HORIZONS = (8, 15, 25)  # own turns survived (assumed)
ENGINES = ("after_used", "one_per_turn")  # two readings of "skipped"


def simulate(rotation: tuple[str, ...], turns: int, engine: str,
             extra_rule: str | None = None, every: int = 4,
             splash: float = 0.6, astral: bool = True) -> tuple[float, int]:
    """Return (total damage, Astral casts) for one pattern.

    extra_rule is a priority skill whose condition holds every `every`-th turn.
    """
    assert engine in ENGINES and turns > 0 and rotation
    tokens, charge, pointer, total, casts = 40, 0, 0, 0.0, 0
    dominion, sacrifice = 0, False
    for turn in range(turns):
        name, slot = None, None
        if astral and charge >= 100 and tokens >= 15:
            name = "Astral Cataclysm"
        elif extra_rule and turn % every == every - 1 and SKILLS[extra_rule].cost <= tokens:
            name = extra_rule
        else:
            for step in range(len(rotation)):
                j = (pointer + step) % len(rotation)
                if SKILLS[rotation[j]].cost <= tokens:
                    name, slot = rotation[j], j
                    break
            name = name or "Slash"
        if engine == "one_per_turn":
            pointer += 1
        elif slot is not None:
            pointer = slot + 1
        charged = charge >= 100
        bonus = (1.2 if dominion else 1.0) * (1.16 if sacrifice else 1.0)
        damage = SKILLS[name].mult
        if name == "Astral Cataclysm":
            damage *= 1 + splash
            casts += 1
        elif charged:
            damage *= 1.4
        if name == "Meteor Sigil":
            damage += EXPLOSION
        total += damage * (bonus if name != "Slash" else (1.16 if sacrifice else 1.0))
        charge = 25 if charged else charge + 25
        tokens = min(40, tokens - SKILLS[name].cost + (3 if name == "Slash" else 0))
        assert 0 <= tokens <= 40 and 0 <= charge <= 100
        dominion, sacrifice = max(0, dominion - 1), name == "Arcane Sacrifice"
        if name == "Elemental Dominion":
            dominion = 2
    return total, casts


def per_turn(rotation: tuple[str, ...], engine: str, **kwargs: object) -> float:
    """Mean damage per turn over all horizons."""
    return sum(simulate(rotation, t, engine, **kwargs)[0] / t for t in HORIZONS) / len(HORIZONS)


def validate_charge(path: Path) -> tuple[int, int]:
    """Count logged charge updates that match the model: (matching, total)."""
    good = total = 0
    for match in json.loads(path.read_text(encoding="utf-8"))["matches"]:
        for entry in match["state"]["new_logs"]:
            details = entry.get("details") or {}
            if details.get("kind") != "advanced_resource":
                continue
            f = details["formula"]
            if f.get("resource") != "Arcane Charge":
                continue
            expected = 25 if f["consumed_before_gain"] else min(100, f["before"] + 25)
            good += expected == f["after"]
            total += 1
    assert total, "no Arcane Charge records found"
    return good, total


def main() -> None:
    """Validate against the log, search all rotations and report the best."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if len(sys.argv) > 1:
        log.info("charge model matches log: %d/%d", *validate_charge(Path(sys.argv[1])))
    pool = [s for s in SKILLS if s != "Astral Cataclysm"]
    scores = {r: [per_turn(r, e) for e in ENGINES]
              for n in range(1, len(pool) + 1)  # the game allows each skill only once
              for r in itertools.permutations(pool, n) if "Slash" in r}
    best = [max(v[i] for v in scores.values()) for i in range(len(ENGINES))]
    ranked = sorted(scores, key=lambda r: -min(v / b for v, b in zip(scores[r], best)))
    for rot in ranked[:5]:
        log.info("%s %s worst=%.3f", rot, [round(v, 2) for v in scores[rot]],
                 min(v / b for v, b in zip(scores[rot], best)))
    top = ranked[0]
    log.info("best per engine: %s", [round(b, 2) for b in best])
    for label, kw in [("no extra rule", {}), ("+Mana Collapse", {"extra_rule": "Mana Collapse"}),
                      ("+Power Slash", {"extra_rule": "Power Slash"}), ("no Astral", {"astral": False}),
                      ("splash 0", {"splash": 0.0})]:
        log.info("%-15s %s", label, [round(per_turn(top, e, **kw), 2) for e in ENGINES])
    with_astral = max(scores, key=lambda r: min(
        v / b for v, b in zip(scores[r], best)) if all(simulate(r, 15, e)[1] for e in ENGINES) else 0)
    log.info("best that casts Astral: %s %s", with_astral, [round(v, 2) for v in scores[with_astral]])
    log.info("Astral casts in %s turns: %s", HORIZONS,
             [simulate(top, t, ENGINES[0])[1] for t in HORIZONS])
    old = ("Meteor Sigil", "Slash", "Mana Collapse", "Slash", "Slash", "Slash")
    log.info("previous stopgap: %s", [round(per_turn(old, e), 2) for e in ENGINES])


if __name__ == "__main__":
    main()
