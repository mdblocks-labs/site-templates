"""status.py — each pipeline's state, night by night."""
import statistics
from datetime import date, timedelta

import pyarrow as pa

STATES = ["Failing", "Needs a look", "Healthy"]


def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def outcome(run: dict | None, deadline: str) -> str:
    if run is None:
        return "Did not run"
    if run["status"] == "failed":
        return "Failed"
    return "Late" if minutes(run["finished"]) > minutes(deadline) else "Succeeded"


def judge(outcomes: list[str], attempts: list[int], took: list[float]) -> tuple[str, str]:
    """A pipeline's state and the reason for it, from its nights in order."""
    last = outcomes[-1]
    if last in ("Failed", "Did not run"):
        streak = 0
        for o in reversed(outcomes):
            if o not in ("Failed", "Did not run"):
                break
            streak += 1
        what = "failed" if last == "Failed" else "did not run"
        return "Failing", f"{what.capitalize()} {'last night' if streak == 1 else f'the last {streak} nights'}"
    late = outcomes[-3:].count("Late")
    if late:
        return "Needs a look", f"Finished late on {late} of the last 3 nights"
    retried = sum(a > 1 for a in attempts)
    if retried >= 3:
        return "Needs a look", f"Needed a retry on {retried} of {len(outcomes)} nights"
    usual = statistics.median(took[:-1]) if len(took) > 1 else took[-1]
    if took and took[-1] > 1.5 * usual:
        return "Needs a look", f"Last run took {took[-1] / usual:.1f}× its usual time"
    return "Healthy", "On time every night" if outcomes.count("Succeeded") == len(outcomes) else "Recovered"


def run(pipelines, runs, as_of, nights):
    end = date.fromisoformat(as_of)
    days = [(end - timedelta(days=nights - 1 - i)).isoformat() for i in range(nights)]
    by_key = {(r["pipeline"], r["night"]): r for r in runs.to_pylist()}
    allowed = {p["pipeline"]: minutes(p["deadline"]) - minutes(p["start"]) for p in pipelines.to_pylist()}

    rows, grid, failures, growth = [], [], [], {}
    for p in pipelines.to_pylist():
        name, deadline = p["pipeline"], p["deadline"]
        found = [by_key.get((name, d)) for d in days]
        outcomes = [outcome(r, deadline) for r in found]
        attempts = [r["attempts"] for r in found if r]
        took = [float(r["minutes"]) for r in found if r and r["status"] == "succeeded"]
        state, reason = judge(outcomes, attempts, took)
        last = next((r for r in reversed(found) if r), None)
        rows.append({
            "pipeline": name, "team": p["team"], "state": state, "reason": reason,
            "last_outcome": outcomes[-1], "last_finished": last["finished"] if last else None,
            "start": p["start"], "deadline": deadline,
            "on_time": outcomes.count("Succeeded") / nights,
            "usual_minutes": statistics.median(took) if took else None,
            "last_minutes": found[-1]["minutes"] if found[-1] and found[-1]["status"] == "succeeded" else None,
        })
        for d, r, o in zip(days, found, outcomes):
            grid.append({"pipeline": name, "night": d, "outcome": o,
                         "attempts": r["attempts"] if r else 0,
                         "minutes": r["minutes"] if r else None,
                         "finished": r["finished"] if r else None, "deadline": deadline})
            if o in ("Failed", "Did not run"):
                failures.append({"night": d, "pipeline": name, "team": p["team"], "outcome": o,
                                 "error": r["error"] if r else "The scheduler did not start this run"})
        if len(took) >= 6:
            growth[name] = statistics.median(took[-3:]) / statistics.median(took[:7])

    rows.sort(key=lambda r: (STATES.index(r["state"]), r["pipeline"]))
    order = {r["pipeline"]: i for i, r in enumerate(rows)}
    for g in grid:
        g["order"] = order[g["pipeline"]]
    grown = sorted(growth, key=lambda n: -growth[n])[:3]
    runtime = [{"pipeline": g["pipeline"], "night": g["night"], "minutes": g["minutes"],
                "allowed": allowed[g["pipeline"]], "share": g["minutes"] / allowed[g["pipeline"]]}
               for g in grid if g["pipeline"] in grown and g["outcome"] in ("Succeeded", "Late")]
    failures.sort(key=lambda f: (f["night"], f["pipeline"]), reverse=True)

    outcomes = [g["outcome"] for g in grid]
    summary = {
        "as_of": as_of, "first_night": days[0], "nights": nights, "pipelines": len(rows),
        "failing": sum(r["state"] == "Failing" for r in rows),
        "needs_a_look": sum(r["state"] == "Needs a look" for r in rows),
        "healthy": sum(r["state"] == "Healthy" for r in rows),
        "runs_expected": len(outcomes),
        "on_time": outcomes.count("Succeeded"), "late": outcomes.count("Late"),
        "failed": outcomes.count("Failed"), "did_not_run": outcomes.count("Did not run"),
        "retried": sum(g["attempts"] > 1 for g in grid),
        "attention": [r["pipeline"] for r in rows if r["state"] != "Healthy"],
    }
    return {
        "summary": summary,
        "pipelines": pa.Table.from_pylist(rows),
        "nights": pa.Table.from_pylist(grid),
        "runtime": pa.Table.from_pylist(runtime),
        "failures": pa.Table.from_pylist(failures),
    }
