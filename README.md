# Bellslot

Two classes want the only Linux lab on Monday morning. One can move; the other can't. Give Bellslot the rooms, periods and lessons and it will find a feasible timetable or report that none exists.

## Run the school example

Python 3.11+, standard library only. From the project directory:

```sh
python bellslot.py school.json
python -m unittest -v
```

Look for `linux-B` in the lab at 08:00 and `linux-A` at 09:00. Now restrict `linux-A` to Monday at 08:00. The same command exits with status 1. The school and its timetable are fictional.

## How the search works

First discard rooms without the seats or equipment a lesson needs. At each search node, try the lesson with the fewest options still available. A booking uses three resources at once: its room, its teacher and its cohort. A dead end rolls the booking back. Sorting tied choices makes the example reproducible.

This finds the first feasible timetable. A real school might also care about gaps between lessons or the length of a teacher's day. Optimizing those preferences would require a cost function. Worst-case search is exponential; the printed node count lets you see what changes when you tighten availability.
