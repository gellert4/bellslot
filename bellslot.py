"""Find a timetable that satisfies room, teacher and cohort constraints."""
import argparse
import json
from pathlib import Path


def solve(data):
    rooms = data["rooms"]
    slots = data["slots"]
    lessons = data["lessons"]
    by_id = {lesson["id"]: lesson for lesson in lessons}
    if len(by_id) != len(lessons) or len(set(slots)) != len(slots):
        raise ValueError("Lesson IDs and slot names must be unique")
    domains = {}
    for key, lesson in by_id.items():
        available = set(lesson["available"])
        if available.difference(slots) or lesson["size"] < 1:
            raise ValueError(f"{key}: invalid availability or class size")
        domains[key] = [
            (slot, room) for slot in slots if slot in available
            for room, spec in sorted(rooms.items())
            if spec["capacity"] >= lesson["size"]
            and set(lesson["needs"]).issubset(spec["equipment"])
        ]

    def resources(key, option):
        slot, room = option
        lesson = by_id[key]
        return {(slot, "room", room), (slot, "teacher", lesson["teacher"]),
                (slot, "cohort", lesson["cohort"])}

    visits = 0

    def search(remaining, occupied, schedule):
        nonlocal visits
        visits += 1
        if not remaining:
            return dict(schedule)
        choices = {
            key: [opt for opt in domains[key] if occupied.isdisjoint(resources(key, opt))]
            for key in remaining
        }
        key = min(remaining, key=lambda k: (len(choices[k]), k))
        for option in choices[key]:
            schedule[key] = option
            result = search(remaining - {key}, occupied | resources(key, option), schedule)
            if result is not None:
                return result
            del schedule[key]
        return None

    return search(set(by_id), set(), {}), visits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    schedule, visits = solve(json.loads(args.input.read_text(encoding="utf-8")))
    if schedule is None:
        print(f"No feasible timetable ({visits} search nodes).")
        return 1
    for key, (slot, room) in sorted(schedule.items(), key=lambda item: item[1]):
        print(f"{slot:12} {room:9} {key}")
    print(f"{visits} search nodes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
