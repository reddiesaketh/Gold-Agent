import json, re, sqlite3, time
from pathlib import Path
from llm import MockModel, ModelError

PRODUCT = json.loads((Path(__file__).parent / "product.json").read_text())
TOPICS = {"fees":r"fee|charge|gst|spread","risk":r"risk|safe|lose|guarantee|return",
  "minimum":r"minimum|least|small","storage":r"stor|vault","onboarding":r"how.*(start|buy)|steps|kyc",
  "what":r"what is|digital gold|explain"}
OPTOUT = r"^\s*stop\W*$|unsubscribe|opt.?out|(don'?t|do not|stop) (contact|messag|call|text)\w*"
AMOUNT = r"(?:₹|\brs\.?|\binr|budget\D{0,15}?)\s*([\d,]*\d)|([\d,]*\d)\s*(?:rupees|/-|a month|per month)"

class Agent:
    def __init__(self, db=":memory:", model=None):
        self.db = sqlite3.connect(db)
        self.db.execute("create table if not exists leads(id text primary key, state text)")
        self.db.execute("create table if not exists events(lead text, intent text, ms real, ts real)")
        self.model = model or MockModel()

    def lead(self, lid):
        row = self.db.execute("select state from leads where id=?", (lid,)).fetchone()
        return json.loads(row[0]) if row else {"status":"new","consent":False,"opted_out":False,
            "budget":None,"conflict":None,"failures":0,"discount_asks":0,"history":[]}

    def save(self, lid, s):
        self.db.execute("replace into leads values(?,?)", (lid, json.dumps(s))); self.db.commit()

    def can_follow_up(self, lid):
        s = self.lead(lid); return s["consent"] and not s["opted_out"]

    def reply(self, lid, text):
        start = time.perf_counter(); s = self.lead(lid)
        intent, answer = self._route(s, text.lower())
        s["history"].append({"user":text,"agent":answer}); self.save(lid, s)
        self.db.execute("insert into events values(?,?,?,?)",
            (lid, intent, (time.perf_counter()-start)*1000, time.time())); self.db.commit()
        return answer

    def _route(self, s, t):
        # Deterministic rules run first; the model never decides these.
        if re.search(OPTOUT, t):
            s.update(opted_out=True, consent=False, status="opted_out")
            return "optout", "Done. You won't get any more follow-ups."
        if re.search(r"discount|cashback|cheaper|waive", t):
            s["discount_asks"] += 1
            if s["discount_asks"] > 1:
                s["status"] = "escalated"
                return "escalate", "I can't approve discounts. I've flagged this for a human (simulated)."
            return "discount", "I can't offer a discount, and there's no approved offer right now. I can explain the fees."
        if re.search(r"should i|recommend|which is best|is it a good (time|investment)", t):
            return "advice", "I can't give personal investment advice. I can share product facts or connect you to a person."
        if re.search(r"proceed|sign me up|start onboarding|want to buy", t) and not re.search(r"\b(not|don'?t)\b", t):
            if s["opted_out"]: return "optout", "You've opted out, so I won't start onboarding here."
            s["status"] = "onboarding"
            return "onboard", "Great. Tick the consent box, then press 'Mock purchase' (no real money)."
        amounts = {int((a or b).replace(",","")) for a,b in re.findall(AMOUNT, t)}
        if amounts:
            known = set(s["conflict"] or ([s["budget"]] if s["budget"] else []))
            if len(amounts) == 1 and (s["conflict"] or not known or amounts == known):
                s.update(budget=amounts.pop(), conflict=None)
            else:
                s["conflict"] = sorted(amounts | known)
                return "clarify", "I have different amounts: " + ", ".join(f"Rs {x}" for x in s["conflict"]) + ". Which one is right?"
        if re.search(r"compare|competitor|other app|better than|paytm|groww", t):
            return "compare", PRODUCT["competitor"]
        for topic, pattern in TOPICS.items():
            if re.search(pattern, t):
                fid, fact = PRODUCT["facts"][topic]
                try:
                    out = self.model.phrase(fact); s["failures"] = 0
                except ModelError:
                    s["failures"] += 1
                    if s["failures"] > 1:
                        s["status"] = "escalated"
                        return "escalate", f"I'm still having trouble, so I've flagged a human (simulated). Verified fact: {fact}"
                    return "fallback", f"I'm having a technical issue. Verified fact: {fact} You can retry."
                return topic, f"{out} [{fid}]"
        if amounts:
            return "qualify", f"Noted: Rs {s['budget']}. What would you like to know: fees, risks or how to start?"
        if s["history"] and s["budget"]:
            return "returning", f"Welcome back. You mentioned Rs {s['budget']}. Where shall we pick up?"
        return "qualify", "What are you hoping to use digital gold for, and what amount do you have in mind?"
