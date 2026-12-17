import tempfile
import unittest
from pathlib import Path

from export_boncuk_runtime import export
from boncuk_engine import Engine


class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = export(Path(cls.temp.name) / "portable", extended=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def engine(self):
        return Engine(self.root, seed=42)

    def advance(self, engine, ms):
        steps = 0
        while ms > 0:
            dt = min(100, ms)
            steps += engine.advance(dt).walk_steps
            ms -= dt
        return steps

    def test_walk_boundary_and_transition_freeze(self):
        e = self.engine()
        e.set_mode("Demo", snap=True)
        self.assertEqual(self.advance(e,3590),119)
        self.assertEqual(e.snapshot().frame,23)
        self.assertEqual(e.advance(100).walk_steps,1)
        s = e.snapshot()
        self.assertEqual((s.state,s.elapsed_ms,s.transition_duration_ms),("Seated",0,300))
        self.advance(e,299)
        self.assertEqual(e.snapshot().elapsed_ms,0)
        e.advance(100)
        self.assertEqual(e.snapshot().transition_elapsed_ms,300)
        self.assertEqual(e.snapshot().elapsed_ms,0)
        e.advance(50)
        self.assertEqual(e.snapshot().elapsed_ms,50)

    def test_demo_all_states(self):
        e = self.engine()
        e.set_mode("Demo", snap=True)
        self.advance(e,3600)
        for state in e.policy["demo_order"][1:]:
            self.assertEqual(e.snapshot().state,state)
            self.advance(e,e.snapshot().transition_duration_ms)
            self.advance(e,4500)
        self.assertEqual(e.snapshot().state,"Walk")

    def test_manual_direction_and_suspension(self):
        e = self.engine()
        e.select("Walk",snap=True)
        self.assertEqual(self.advance(e,719),23)
        self.assertEqual(e.advance(1).walk_steps,1)
        e.set_direction(-1)
        self.assertEqual(e.snapshot().clip,"walk-left")
        self.assertEqual(e.snapshot().frame,0)
        self.assertEqual(e.snapshot().elapsed_ms,720)
        before=e.snapshot()
        self.assertEqual(e.advance(100,suspended=True).walk_steps,0)
        self.assertEqual(e.snapshot(),before)
        e.select("Stretch",snap=True)
        self.advance(e,900)
        self.assertEqual(e.snapshot().frame,10)
        self.advance(e,900)
        self.assertEqual(e.snapshot().frame,0)
        self.advance(e,3000)
        self.assertEqual(e.snapshot().state,"Stretch")
        self.assertEqual(e.snapshot().frame,0)
        e.select("Belly",snap=True)
        self.advance(e,750)
        self.assertEqual(e.snapshot().frame,10)
        self.advance(e,749)
        self.assertEqual(e.snapshot().frame,19)
        self.advance(e,1)
        self.assertEqual(e.snapshot().frame,0)

    def test_groom_cycle(self):
        e = self.engine()
        e.select("Groom",snap=True)
        for i, duration in enumerate((400,100,550,100,500,100,350,100)):
            self.assertEqual(e.snapshot().frame,i)
            self.advance(e,duration-1)
            self.assertEqual(e.snapshot().frame,i)
            self.advance(e,1)
            self.assertEqual(e.snapshot().frame,(i+1)%8)

    def test_click_and_interruption(self):
        e = self.engine()
        self.assertTrue(e.react())
        first=e.snapshot()
        self.assertEqual((first.state,first.frame,first.transition_duration_ms),("Seated",1,300))
        self.advance(e,100)
        e.select("Groom")
        self.assertGreater(e.snapshot().transition_id,first.transition_id)
        self.assertEqual(e.snapshot().transition_elapsed_ms,0)
        self.assertFalse(e.react())
        e.set_mode("Auto",snap=True)
        self.assertTrue(e.react())
        self.advance(e,300)
        self.assertEqual(e.snapshot().frame,1)
        self.advance(e,350)
        self.assertEqual(e.snapshot().frame,0)
        self.advance(e,850)
        self.assertEqual(e.snapshot().frame,1)
        self.advance(e,200)
        self.assertEqual(e.snapshot().frame,0)
        self.advance(e,1000)
        self.assertFalse(e.interaction)

    def test_seeded_autonomous_and_activity(self):
        a,b=self.engine(),self.engine()
        seen=set()
        for _ in range(30000):
            x,y=a.advance(100),b.advance(100)
            self.assertEqual(x,y)
            seen.add(x.snapshot.state)
            self.assertLess(x.snapshot.frame,len(a.clips[x.snapshot.clip]["frames"]))
        self.assertEqual(seen,set(a.states))
        old=a.duration
        a.set_activity("Calm")
        self.assertEqual(a.duration,old)
        a.set_mode("Auto",snap=True)
        self.assertGreaterEqual(a.duration,3250)
        self.assertLessEqual(a.duration,7800)

    def test_autonomous_cycle_alignment_and_variety(self):
        e = self.engine()
        for activity in ("Calm","Normal","Active"):
            e.set_activity(activity)
            for state,cycle in e.policy["auto_cycle_align_ms"].items():
                e._enter(state,snap=True)
                self.assertEqual(e.duration % cycle,0)
                lo,hi = e.policy["auto_duration_seconds"][state]
                multiplier = e.policy["activity_multipliers"][state][activity]
                self.assertGreaterEqual(e.duration,lo*1000*multiplier)
                self.assertLess(e.duration,hi*1000*multiplier+cycle)
                duration = e.duration
                self.advance(e,duration-1)
                self.assertEqual(e.snapshot().state,state)
                self.advance(e,1)
                self.assertNotEqual(e.snapshot().state,state)
        for state in e.policy["auto_next_weights"]["Seated"]:
            e._enter(state,snap=True)
            e._enter("Seated",snap=True)
            for _ in range(100):
                self.assertNotEqual(e._next(),state)

    def test_invalid_inputs(self):
        e=self.engine()
        for dt in (-1,float("nan"),float("inf")):
            with self.assertRaises(ValueError):
                e.advance(dt)
        for fn,v in ((e.select,"Unknown"),(e.set_mode,"Manual"),(e.set_activity,"Fast"),(e.set_direction,0)):
            with self.assertRaises(ValueError):
                fn(v)
        e.select("Walk",snap=True)
        self.assertEqual(e.advance(1000).walk_steps,3)
        self.assertEqual(e.snapshot().elapsed_ms,100)


if __name__ == "__main__":
    unittest.main()
