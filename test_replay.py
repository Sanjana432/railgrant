import unittest
from scenario import replay


class ReplayTests(unittest.TestCase):
    def test_every_cycle_matches_reference_and_stalled_lane_holds(self):
        for traffic in ("full","bursty"):
            for policy in ("fixed","round"):
                for seed in (1,275,1900):
                    with self.subTest(traffic=traffic,policy=policy,seed=seed):
                        start, held = 0, None
                        for cycle,mask,ready,valid,lane in replay(policy,traffic,100,seed):
                            expected = held if held is not None else next(
                                (i%4 for i in range(start,start+4) if mask & (1<<(i%4))), None)
                            self.assertEqual(bool(valid),expected is not None,cycle)
                            if expected is None:
                                continue
                            self.assertEqual(lane,expected,cycle)
                            self.assertTrue(mask & (1<<lane))
                            held = None if ready else lane
                            if ready and policy=="round":
                                start = (lane+1)%4

    def test_saturation_exposes_starvation_and_bounded_service(self):
        accepted = lambda kind: [lane for _,_,ready,valid,lane in replay(kind,"full",100) if ready and valid]
        self.assertEqual(accepted("fixed"),[0]*60)
        self.assertEqual(accepted("round"),[0,1,2,3]*15)
