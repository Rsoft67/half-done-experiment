"""Runs the steps of an experiment on lab instruments, and survives a crash at any moment.

Nothing here talks to a real instrument: the two devices are simulated.
"""
import sqlite3


class Crash(Exception):
    """The computer that drives the lab stops here."""


class Device:
    """Simulated instrument. What it did to the plate is real for the plate: it cannot be undone."""

    def __init__(self, remembers):
        self.remembers = remembers  # can it say which commands it has already done?
        self.plate = {}             # (well, action) -> how many times it was done
        self.seen = set()

    def do(self, id, well, action):
        self.plate[well, action] = self.plate.get((well, action), 0) + 1
        self.seen.add(id)

    def has_done(self, id):
        return id in self.seen if self.remembers else None


class Runner:
    """The journal is written before and after each command. After a crash, a step can only be:
    planned (never sent), sent (nobody knows if it was done), done, or check (a person must look)."""

    def __init__(self, db, devices, hook=lambda: None):
        self.db, self.devices, self.hook = db, devices, hook
        db.execute("""CREATE TABLE IF NOT EXISTS steps(
            id INTEGER PRIMARY KEY, well TEXT, action TEXT, device TEXT, state TEXT DEFAULT 'planned')""")
        db.commit()

    def plan(self, steps):
        with self.db:
            self.db.executemany("INSERT INTO steps(well, action, device) VALUES(?,?,?)", steps)

    def mark(self, id, state):
        with self.db:
            self.db.execute("UPDATE steps SET state=? WHERE id=?", (state, id))

    def send(self, id, well, action, device):
        self.hook()
        self.mark(id, "sent")
        self.hook()
        self.devices[device].do(id, well, action)
        self.hook()
        self.mark(id, "done")

    def doubt(self, id, well, action, device):
        """A step was sent and the computer stopped. Ask the instrument, never guess."""
        answer = self.devices[device].has_done(id)
        if answer is None:
            self.mark(id, "check")
        elif answer:
            self.mark(id, "done")
        else:
            self.send(id, well, action, device)

    def run(self):
        for id, well, action, device, state in self.db.execute("SELECT * FROM steps ORDER BY id").fetchall():
            if self.blocked(well):
                continue  # the other wells go on
            if state == "planned":
                self.send(id, well, action, device)
            elif state == "sent":
                self.doubt(id, well, action, device)

    def blocked(self, well):
        return self.db.execute("SELECT 1 FROM steps WHERE well=? AND state='check'", (well,)).fetchone()

    def answer(self, id, was_done):
        """A person looked at the plate."""
        self.mark(id, "done" if was_done else "planned")


class SendAgain(Runner):
    """What a simple retry does: no answer, so send it again."""

    def doubt(self, id, well, action, device):
        self.send(id, well, action, device)


class MoveOn(Runner):
    """The opposite: it was sent, so it must be done."""

    def doubt(self, id, well, action, device):
        self.mark(id, "done")


def experiment(wells=24):
    """Each well: add protein, add buffer, read. The old reader cannot say what it has done."""
    names = [f"{row}{col}" for row in "ABCD" for col in range(1, 7)][:wells]
    return [(w, a, d) for a, d in (("protein", "robot"), ("buffer", "old pump"), ("read", "robot")) for w in names]


def crash_at(*moments):
    """A hook that stops the computer at the given moments, counted over all restarts."""
    count = 0

    def hook():
        nonlocal count
        count += 1
        if count in moments:
            raise Crash
    return hook


def play(kind, moments, steps):
    """Runs an experiment, restarts after each crash, returns the devices and the journal."""
    db = sqlite3.connect(":memory:")
    devices = {"robot": Device(True), "old pump": Device(False)}
    hook = crash_at(*moments)
    kind(db, devices).plan(steps)
    while True:
        try:
            kind(db, devices, hook).run()
            return devices, db
        except Crash:
            pass
