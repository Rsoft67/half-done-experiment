import random
import unittest

from lab import Runner, experiment, play
from trial import look

STEPS = experiment(6)


class Lab(unittest.TestCase):
    def test_no_crash(self):
        devices, db = play(Runner, [], STEPS)
        self.assertEqual(look(devices, db), (0, 0, 0))
        self.assertEqual(sum(len(d.plate) for d in devices.values()), len(STEPS))

    def test_one_crash_anywhere(self):
        for m in range(1, 3 * len(STEPS) + 1):
            self.assertEqual(look(*play(Runner, [m], STEPS))[:2], (0, 0), m)

    def test_many_crashes_even_while_recovering(self):
        pick = random.Random(1)
        for _ in range(2000):
            moments = pick.sample(range(1, 80), pick.randint(2, 12))
            self.assertEqual(look(*play(Runner, moments, STEPS))[:2], (0, 0), moments)

    def test_one_well_in_doubt_does_not_stop_the_others(self):
        devices, db = play(Runner, [3 * 6 + 3], STEPS)  # just after the pump served the first well
        wells = db.execute("SELECT DISTINCT well FROM steps WHERE state!='done'").fetchall()
        self.assertEqual(wells, [("A1",)])

    def test_the_answer_of_a_person_is_followed(self):
        for hook, was_done in ((3 * 6 + 3, True), (3 * 6 + 2, False)):
            devices, db = play(Runner, [hook], STEPS)
            runner = Runner(db, devices)
            id = db.execute("SELECT id FROM steps WHERE state='check'").fetchone()[0]
            runner.answer(id, was_done)
            runner.run()
            self.assertEqual(look(devices, db), (0, 0, 0))
            self.assertEqual(devices["old pump"].plate["A1", "buffer"], 1)


if __name__ == "__main__":
    unittest.main()
