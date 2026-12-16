import os, tempfile, unittest
from agent import Agent
from llm import MockModel

class T(unittest.TestCase):
    def setUp(self): self.a = Agent()
    def test_optout(self):
        s = self.a.lead("x"); s["consent"] = True; self.a.save("x", s)
        self.assertTrue(self.a.can_follow_up("x"))
        self.a.reply("x","please stop messaging me"); self.assertFalse(self.a.can_follow_up("x"))
    def test_discount(self):
        self.assertIn("can't offer", self.a.reply("x","any discount?"))
        self.assertIn("human", self.a.reply("x","give me a discount"))
    def test_contradiction(self):
        self.a.reply("x","my budget is 500")
        self.assertIn("Which one", self.a.reply("x","I can do Rs 5,000"))
        self.a.reply("x","Rs 5000"); self.assertEqual(self.a.lead("x")["budget"], 5000)
    def test_failure(self):
        m = MockModel(); m.fail = True; a = Agent(model=m)
        self.assertIn("retry", a.reply("x","fees?"))
        self.assertIn("human", a.reply("x","fees?"))
    def test_returning(self):
        db = os.path.join(tempfile.mkdtemp(), "d.db")
        Agent(db).reply("x","budget 500")
        self.assertIn("Rs 500", Agent(db).reply("x","hi again"))
    def test_compare_and_advice(self):
        self.assertIn("unknown", self.a.reply("x","compare with other apps"))
        self.assertIn("advice", self.a.reply("x","should I buy?"))
unittest.main()
