"""Interpret a hiker's difficulty selection within the requested activity."""

import re
from dataclasses import dataclass, field


HIKING_GRADES = ("T", "E", "EE")
HIKING_NAMES = dict(zip(("easy", "moderate", "hard"), HIKING_GRADES))
GRADE_LABELS = dict(zip(HIKING_GRADES, ("Easy", "Moderate", "Hard")))
FERRATA_GRADES = {"EEA", "EEA:F", "EEA:PD", "EEA:D", "EEA:MD", "EEA:ED"}
FERRATA_EXPLANATION = (
    "A via ferrata is a route with rocky sections equipped with fixed steel cables "
    "and sometimes ladders or metal rungs. It requires a helmet, harness, via ferrata "
    "lanyard kit, and the skills to use them. Even an easy via ferrata (EEA-F) "
    "has these requirements."
)
ACTIVITY_QUESTION = (
    "Which activity do you mean: ordinary hiking, via ferrata, snowshoeing, "
    "or off-road cycling? You can choose more than one."
)


@dataclass
class DifficultySelection:
    grades: dict[str, tuple[str, ...]] = field(default_factory=dict)
    messages: list[str] = field(default_factory=list)


def _hiking_grade(preference):
    value = preference.strip().lower()
    if value.upper() in HIKING_GRADES:
        return value.upper()
    if value in HIKING_NAMES:
        return HIKING_NAMES[value]
    rating = re.fullmatch(r"(10|[1-9])(?:\s*(?:/|out of)\s*10)?", value)
    if rating:
        number = int(rating[1])
        if number <= 3:
            return "T"
        if number <= 6:
            return "E"
        return "EE"
    raise ValueError(f"I couldn't place {preference!r} on the hiking scale. "
                     "Choose Easy (T), Moderate (E), or Hard (EE), or give a whole number from 1 to 10.")


def resolve_difficulty(activities, hiking_preferences=(), ferrata_grades=(), *, ferrata_ready=False):
    selection = DifficultySelection()
    if not activities:
        selection.messages.append(ACTIVITY_QUESTION)
        return selection

    if "hiking" in activities:
        if hiking_preferences:
            try:
                chosen = set()
                for preference in hiking_preferences:
                    value = preference.strip().lower()
                    maximum = value.startswith("up to ")
                    grade = _hiking_grade(value.removeprefix("up to "))
                    chosen.update(HIKING_GRADES[:HIKING_GRADES.index(grade) + 1] if maximum else (grade,))
                selection.grades["hiking"] = tuple(grade for grade in HIKING_GRADES if grade in chosen)
            except ValueError as error:
                selection.messages.append(str(error))
        else:
            selection.messages.append(
                "Choose Easy (T), Moderate (E), or Hard (EE). You can select more than one."
            )

    if "ferrata" in activities:
        selection.messages.append(FERRATA_EXPLANATION)
        if not ferrata_ready:
            selection.messages.append(
                "Do you have via ferrata experience and the required equipment, "
                "and would you like to include via ferrata routes?"
            )
        else:
            grades = tuple(dict.fromkeys(grade.strip().upper().replace("-", ":")
                                         for grade in ferrata_grades))
            if grades and set(grades) <= FERRATA_GRADES:
                selection.grades["ferrata"] = grades
            else:
                selection.messages.append(
                    "Which via ferrata grades should I include? EEA-F is the easy ferrata subgrade."
                )

    for activity, label, grades in (
        ("snowshoeing", "snowshoeing", "EAI"),
        ("cycling", "off-road cycling", "TC/MC/BC/OC"),
    ):
        if activity in activities:
            selection.messages.append(f"The saved catalogue has no {grades} grades for {label}. "
                                      "Eligibility for that activity is unconfirmed.")
    return selection
