import unittest
from agents.scene_plan import validate

class ScenePlanTests(unittest.TestCase):
    def plan(self):
        return {"scenes":[{"narration":"Texto de prueba","caption":"PRUEBA","seconds":8,"visual":"original_radar","motion":"pulse"} for _ in range(2)]}
    def test_valid(self):
        result=validate(self.plan())
        self.assertEqual(result["planned_duration"],16)
        self.assertFalse(result["publication_allowed"])
    def test_unapproved_visual(self):
        p=self.plan()
        p["scenes"][0]["visual"]="unlicensed_clip"
        with self.assertRaises(ValueError):
            validate(p)
    def test_invalid_motion(self):
        p=self.plan()
        p["scenes"][0]["motion"]="unknown"
        with self.assertRaises(ValueError):
            validate(p)
    def test_invalid_duration(self):
        p=self.plan()
        p["scenes"][0]["seconds"]=float("nan")
        with self.assertRaises(ValueError):
            validate(p)

if __name__=="__main__":
    unittest.main()
