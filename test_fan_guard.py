import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('guard', Path(__file__).with_name('fan-guard.py'))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class PolicyTest(unittest.TestCase):
    def cool_policy(self):
        p = guard.Policy()
        p.update(60, 60, False, 0)
        self.assertEqual(p.update(60, 60, False, 60), 'auto')
        return p

    def test_all_boost_triggers(self):
        for values in [(80, 70, False), (70, 90, False), (70, 70, True)]:
            with self.subTest(values=values):
                p = self.cool_policy()
                self.assertEqual(p.update(*values, 61), 'full-speed')

    def test_cooldown_must_be_continuous(self):
        p = guard.Policy()
        p.update(74, 80, False, 0)
        self.assertEqual(p.update(74, 80, False, 59), 'full-speed')
        p.update(75, 80, False, 60)
        p.update(74, 80, False, 61)
        self.assertEqual(p.update(74, 80, False, 120), 'full-speed')
        self.assertEqual(p.update(74, 80, False, 121), 'auto')

    def test_failure_boosts_and_resets_cooldown(self):
        p = self.cool_policy()
        self.assertEqual(p.sensor_failure(), 'full-speed')
        self.assertEqual(p.update(60, 60, False, 500), 'full-speed')
        self.assertEqual(p.update(60, 60, False, 560), 'auto')


if __name__ == '__main__':
    unittest.main()
