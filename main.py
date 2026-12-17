#!/usr/bin/env python3
"""What Your Smart Fridge Judges You For at 2 AM.

A smart fridge keeps receipts: door-open logs, inventory, expiry alerts.
So when someone opens it for the fourth time at 2 AM and takes nothing,
it does what any tattletale group-chat admin would do — it posts the log.

The program holds several candidate one-liners, scores each against the
premise (family group chat, 2 AM, fourth opening), relatable specificity
(cold glow, relocated cheese, leftovers), and a tight length, then writes
the winning single sentence to /output/entry.txt.
"""

from pathlib import Path

__all__ = ["CANDIDATES", "validate_candidate", "score_candidate",
           "select_line", "write_entry", "main"]

OUTPUT_PATH = Path("/output/entry.txt")
FALLBACK_PATH = Path("entry.txt")

# Candidate lines, drafted for a premise hook + build + hinge + turn,
# with the funniest word saved for the very end.
CANDIDATES = (
    "Family group chat, 2 AM log: fourth opening, cheese relocated, "
    "nothing eaten, long stare into my cold glow — the leftovers "
    "have retained a lawyer.",
    "2 AM, opening number four: he took nothing, moved the cheese "
    "twice, and closed me like the answer might change — family, "
    "please collect your philosopher.",
    "Posting to the family group chat at 2 AM because the fourth "
    "opening was just a stare into my cold glow — somebody collect "
    "your philosopher.",
    "Family group chat, 2 AM: fourth opening, he moved the cheese, "
    "took nothing, and left — I've seen this episode three times tonight.",
    "2 AM log for the family group chat: fourth opening, nothing "
    "removed, just a shelf stared into — even my expiry alerts are "
    "judging him now.",
)

# Premise anchors the line must keep, or it stops being this joke.
PREMISE_PHRASES = ("family group chat", "2 AM", "fourth opening")

# Concrete, relatable details beat a generic late-night-snack gag.
SPECIFIC_DETAILS = (
    "cheese",
    "cold glow",
    "leftovers",
    "shelf",
    "expiry",
    "log",
    "stare",
)


def validate_candidate(line):
    """Return a list of problems with a candidate (empty means valid)."""
    problems = []
    if not 1 <= len(line) <= 180:
        problems.append("length must be 1-180 characters")
    if not line.strip():
        problems.append("line must not be only whitespace")
    # Exactly one sentence: a single terminal punctuation mark, at the end.
    terminal = [ch for ch in line if ch in ".!?"]
    if len(terminal) != 1 or line[-1] not in ".!?":
        problems.append("line must be exactly one sentence")
    lowered = line.lower()
    for phrase in PREMISE_PHRASES:
        if phrase.lower() not in lowered:
            problems.append(f"missing premise phrase: {phrase}")
    return problems


def score_candidate(line):
    """Score a valid candidate; higher is better. Deterministic."""
    lowered = line.lower()
    score = 0
    # Staying on premise matters most.
    score += 10 * sum(phrase.lower() in lowered for phrase in PREMISE_PHRASES)
    # Specific, relatable detail next.
    score += 3 * sum(detail in lowered for detail in SPECIFIC_DETAILS)
    # Tight is funny: reward lengths near ~145 characters, where the
    # build has room to breathe but the turn still lands at once.
    score += max(0, 20 - abs(len(line) - 145) // 5)
    # Punchline timing: a hinge (" — ") late in the line means the turn
    # hits in the final few words instead of trailing off.
    hinge = line.rfind(" — ")
    if hinge > len(line) * 0.55:
        score += 5
    return score


def select_line():
    """Pick the highest-scoring valid candidate."""
    valid = [line for line in CANDIDATES if not validate_candidate(line)]
    if not valid:
        raise ValueError("no candidate passes validation")
    return max(valid, key=score_candidate)


def write_entry(line, path=OUTPUT_PATH):
    """Write the line to path, falling back gracefully. Never crash.

    Returns the path actually written, or None if even the fallback
    failed (the line is still printed by main()).
    """
    # dict.fromkeys deduplicates while keeping order, in case the
    # caller already asked for the fallback path.
    for target in dict.fromkeys((path, FALLBACK_PATH)):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(line + "\n", encoding="utf-8")
            return target
        except OSError:
            continue
    return None


def main():
    line = select_line()
    write_entry(line)
    print(line)


if __name__ == "__main__":
    main()
