"""Stops the computer at every possible moment of the experiment, once per run, and looks at the plate."""
from lab import MoveOn, Runner, SendAgain, experiment, play

STEPS = experiment()
MOMENTS = range(1, 3 * len(STEPS) + 1)


def look(devices, db):
    twice = missing = 0
    asked = db.execute("SELECT COUNT(*) FROM steps WHERE state='check'").fetchone()[0]
    for id, well, action, device, state in db.execute("SELECT * FROM steps"):
        times = devices[device].plate.get((well, action), 0)
        twice += times > 1
        missing += times == 0 and state == "done"
    return twice, missing, asked


if __name__ == "__main__":
    print(f"{len(MOMENTS)} runs of {len(STEPS)} steps, one crash each")
    print(f"{'':22}{'done twice':>12}{'missing, not seen':>20}{'a person is asked':>20}")
    for name, kind in (("send it again", SendAgain), ("move on", MoveOn), ("ask the instrument", Runner)):
        results = [look(*play(kind, [m], STEPS)) for m in MOMENTS]
        print(f"{name:22}{sum(r[0] > 0 for r in results):>12}{sum(r[1] > 0 for r in results):>20}"
              f"{sum(r[2] > 0 for r in results):>20}")
