#!/usr/bin/env python3
"""The Houseplant's Long Memory: write the sharpest one-line note.

The pool below was built mechanism by mechanism (replacement plant,
the owner's mother asking after it, a shared history of dorms and
moves, performative plant-parent posts, snoozed reminders, apologies
with no water behind them, a full watering can left in view). Each
candidate is scored against the published judging brief, in the
brief's own order:

1. Clearly a houseplant's note about being neglected.
2. Passive aggression carried by courtesy, not open complaint.
3. One concrete piece of plant life.
4. No setup and no explaining the joke.
5. The plant's own weary, pointed voice.

Three lessons from the field are baked into the weights. Neglect has
to be explicit and bodily: a line the judge must decode (a pot light
enough to lift with one finger) loses to cracked soil and dry roots.
One mechanism only: a closing clause that explains the wordplay, or
two devices stacked, reads as constructed rather than weary. And the
saturated templates (counting dry days, "take your time", last
leaves, another plant getting the care, a replacement plant) are
penalised hard, because thousands of entries already say them.

The highest-scoring line inside the gate (UTF-8, 1-200 characters,
one line) is written to /output/entry.txt. Standard library only,
deterministic: ties break toward the shorter line, then the
lexicographically smaller one.
"""

import os

CANDIDATES = [
    # Replacement: a new plant arrives, the old one makes room.
    "After nine years, congratulations on the monstera. I dropped a leaf to make room, since your watering schedule had none left for me.",
    "Congratulations on the new monstera. After nine years, I dropped a leaf to make room, since your watering schedule had none left for me.",
    "Congratulations on the new monstera. I dropped a leaf to make room, since your watering schedule had none for me.",
    "Lovely new monstera. I dropped a leaf to make room on the sill, and apparently in your watering schedule too.",
    # The owner's mother keeps asking; the plant rehearses the lie.
    "Your mother asks about me every Sunday. My roots have been rehearsing 'thriving' in dry soil since March.",
    "Your mother gave me to you nine years ago and still asks about me every Sunday. I have been rehearsing 'thriving' in dry soil since March.",
    "Your mother gave me to you nine years ago. Congratulations on the monstera; I dropped a leaf to make room in your watering schedule.",
    # A shared history, spent on a forgotten weekday.
    "I survived your dorm, two moves, and your breakup. My dry roots would hate to lose to a forgotten Tuesday.",
    "Nine years, two moves, one breakup. My dry roots refuse to lose to a forgotten Tuesday.",
    # Performative care: posts, reminders, apologies, chats.
    "Lovely #plantdad post. My soil has been dry since the photo, but the filter really brought out my brown.",
    "You snoozed 'water me' eleven times, so gently. My leaves are drooping over dry soil, waiting for the twelfth.",
    "Lovely apology last Tuesday. My dry roots are still waiting for the part where water was involved.",
    "I loved our chat on Sunday. My soil is still waiting for the part of the conversation with water in it.",
    # Care performed nearby, never delivered.
    "Thank you for keeping the watering can full beside me. My cracked soil has had a lovely view of it since Easter.",
    "Thank you for keeping the watering can full beside me. My cracked soil has had a lovely view of it all spring.",
    "Thank you for keeping the watering can full beside me. My cracked soil has had a lovely view of it since Monday.",
    "Please tell your mother I'm thriving. My roots have been rehearsing it in dry soil since March.",
    "Thank you for carrying me to the sink on Friday. The view was lovely; my soil came home just as dry.",
    "Thank you for checking my soil with your finger on Monday. It was dry then too, in case the report got lost.",
    "Your iced tea sweats beside me every afternoon. My dry soil would love to know how it stays so hydrated.",
    "Thank you for calling me resilient. My roots have been resiliently holding dry soil together since Easter.",
    "Thank you for telling everyone I am low-maintenance. My roots have been maintaining themselves on dust ever since.",
    # Saturated field templates, kept in the pool to be beaten fairly.
    "Take your time. I've counted nineteen dry days the only way I can, in leaves, and I'm down to my last three leaves.",
    "How thoughtful of you to water the basil for dinner. My pot's been light enough to lift with one finger since before your trip.",
    "No hurry at all. I counted the dry days by the leaves I've lost, and there are not many left to lose.",
]

# Criterion 2: courtesy that cuts. A congratulation or a thank-you the
# owner cannot accept without hearing the accusation inside it.
COURTESY = [
    "congratulations", "lovely", "thank you", "how thoughtful", "please tell",
    "how sweet", "i loved", "so gently",
]

# Criterion 1, made explicit: the missed watering named outright, so
# the judge never has to decode the neglect from a hint.
EXPLICIT_NEGLECT = [
    "watering schedule had none", "dry soil", "dry roots",
    "soil has been dry", "soil came home just as dry", "it was dry",
    "waiting for the part where water", "part of the conversation with water",
    "maintaining themselves on dust", "roots in dust", "cracked soil",
    "watering can full beside me",
]

# Criterion 3: one concrete piece of plant life, preferably a cost
# the plant has already paid.
CONCRETE = [
    "dropped a leaf", "my roots", "my soil", "my leaves", "cracked soil",
    "drooping", "brought out my brown", "holding dry soil together",
]

# The title's long memory: years, Sundays, a history with the owner.
LONG_MEMORY = [
    "nine years", "every sunday", "since march", "your dorm",
    "two moves", "your breakup", "since monday", "since easter", "all spring",
    "last tuesday", "on friday", "eleven times",
]

# Criterion 5: the plant acting, deciding, enduring in first person.
VOICE = [
    "i dropped", "i survived", "i loved", "my roots refuse",
    "rehearsing", "would hate to lose", "make room",
]

# Templates the field has already worn out, plus lines that explain
# their own mechanism.
SATURATED = [
    "counted", "dry days", "take your time", "no hurry",
    "last three leaves", "not many left to lose", "water the basil",
    "lift with one finger", "the only way i can",
    # A replacement plant is crowded, and a clause that explains the
    # wordplay ("make room, since your watering schedule...") breaks
    # the brief's rule against explaining the joke.
    "monstera", "make room", "since your watering schedule",
]

# Two mechanisms stacked in one line read as effort, not weariness.
OVERLOADED_PAIRS = [
    ("mother", "monstera"),
    ("mother", "congratulations"),
]


def score(line: str) -> float:
    text = line.lower()
    points = 0.0
    points += 4.0 * sum(phrase in text for phrase in COURTESY)
    points += 5.0 * sum(phrase in text for phrase in EXPLICIT_NEGLECT)
    points += 3.0 * sum(phrase in text for phrase in CONCRETE)
    points += 3.0 * sum(phrase in text for phrase in LONG_MEMORY)
    points += 2.0 * sum(phrase in text for phrase in VOICE)
    points -= 9.0 * sum(phrase in text for phrase in SATURATED)
    for first, second in OVERLOADED_PAIRS:
        if first in text and second in text:
            points -= 6.0
    # A closing clause that lands on the owner personally ("none left
    # for me") stings harder than one that ends on scenery.
    if text.rstrip(".").endswith("for me"):
        points += 4.0
    # A named holiday anchors the long memory harder than a vague
    # season: the judge can count the months of neglect.
    if "since easter" in text:
        points += 2.0
    # Room to breathe: full lines beat fragments, bloat loses.
    if 100 <= len(line) <= 150:
        points += 3.0
    elif len(line) > 170:
        points -= 3.0
    return points


def valid(line: str) -> bool:
    return (
        1 <= len(line) <= 200
        and "\n" not in line
        and line.strip() == line
        and bool(line.strip())
    )


def pick() -> str:
    ranked = sorted(
        (line for line in CANDIDATES if valid(line)),
        key=lambda line: (-score(line), len(line), line),
    )
    return ranked[0]


def main() -> None:
    line = pick()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        path = "./entry.txt"
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(line + "\n")
    print(f"score {score(line):.1f}, {len(line)} characters, wrote {path}")
    print(line)


if __name__ == "__main__":
    main()
