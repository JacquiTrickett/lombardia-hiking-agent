"""Verify the difficulty selection workflow with reproducible inputs."""

from pathlib import Path
import subprocess
import sys

from difficulty import resolve_difficulty


ROOT = Path(__file__).resolve().parents[1]
SAVED_REQUEST = (
    "--origin", "Bergamo railway station", "--date", "2026-12-06",
    "--road-km", "26", "--hike-km", "8", "--ascent-m", "400",
)


def run(*arguments):
    return subprocess.check_output(
        [sys.executable, "-B", str(ROOT / "src/07_hiking_agent.py"), *arguments],
        text=True,
    )


def main():
    question = run("--difficulty", "easy", *SAVED_REQUEST)
    assert "Which activity do you mean" in question and "Confirmed matches" not in question

    single = run("--activity", "hiking", "--difficulty", "2 out of 10", *SAVED_REQUEST)
    assert "Selected grades: Easy (CAI T)." in single
    assert "Confirmed matches before shortlisting: 1." in single and "Spinone" not in single

    multiple = run("--activity", "hiking", "--difficulty", "easy",
                   "--difficulty", "moderate", *SAVED_REQUEST)
    assert "Selected grades: Easy (CAI T), Moderate (CAI E)." in multiple
    assert "Confirmed matches before shortlisting: 2." in multiple
    assert multiple.index("San Giorgio") < multiple.index("Spinone al Lago")
    assert "Weather: unknown." in next(line for line in multiple.splitlines() if "Spinone" in line)

    for rating, grade in (("3/10", "T"), ("4/10", "E"), ("6/10", "E"), ("7/10", "EE"), ("10/10", "EE")):
        assert resolve_difficulty(["hiking"], [rating]).grades == {"hiking": (grade,)}
    assert resolve_difficulty(["hiking"], ["up to moderate"]).grades == {"hiking": ("T", "E")}

    ferrata = run("--activity", "ferrata", "--ferrata-grade", "EEA-F", *SAVED_REQUEST)
    assert all(term in ferrata for term in ("helmet", "harness", "lanyard kit", "skills"))
    assert "Do you have via ferrata experience" in ferrata and "Confirmed matches" not in ferrata

    mixed = run("--activity", "hiking", "--difficulty", "T", "--activity", "ferrata",
                "--ferrata-grade", "EEA-F", "--ferrata-ready", *SAVED_REQUEST)
    assert "## Ordinary hiking" in mixed and "## Via ferrata" in mixed
    via_ferrata = mixed.split("## Via ferrata", 1)[1]
    assert "Selected grades: EEA:F." in via_ferrata and "Confirmed matches before shortlisting: 0." in via_ferrata

    unsupported = run("--activity", "snowshoeing", "--activity", "cycling", *SAVED_REQUEST)
    assert all(term in unsupported for term in ("no EAI grades", "no TC/MC/BC/OC grades"))
    assert "Confirmed matches" not in unsupported

    guided = ROOT / "results/session_3/guided/04c_road_route_results.md"
    replay = subprocess.check_output([sys.executable, "-B", str(ROOT / "src/04c_filter_road_routes.py")])
    assert replay == guided.read_bytes()

    print("# Session 4 · Difficulty selection implementation checks\n")
    print("Script: `src/08_verify_difficulty_selection.py`. The prototype used the saved Bergamo "
          "driving and forecast evidence. These are command-line workflow checks.\n")
    print("| Case | Observed result | Verdict |")
    print("| --- | --- | --- |")
    print("| Easy with activity omitted | Asked which activity the user meant | Pass |")
    print("| Ordinary hike rated 2/10 | Selected CAI T and returned only San Giorgio | Pass |")
    print("| Easy and Moderate selected | Selected CAI T and E and returned both hikes under the 26 km road cap | Pass |")
    print("| Rating boundaries and upper limit | 3 → T, 4 and 6 → E, 7 and 10 → EE. Up to Moderate selects T and E | Pass |")
    print("| Easy via ferrata requested | Explained equipment and asked for confirmation before filtering | Pass |")
    print("| Hiking and confirmed via ferrata selections | Used separate sections. No ferrata had saved driving evidence | Pass |")
    print("| Snowshoeing and cycling | Reported missing grade coverage | Pass |")
    print("| Guided road report replay | Matched the archived report byte for byte | Pass |")


if __name__ == "__main__":
    main()
