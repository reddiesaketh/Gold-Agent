"""Model adapter. Swap MockModel for a real one; it only rephrases verified facts."""
class ModelError(Exception): pass

class MockModel:
    fail = False
    def phrase(self, fact: str) -> str:
        if self.fail: raise ModelError("simulated outage")
        return fact

import json, os, re, urllib.request

class APIModel:
    """Any OpenAI-compatible chat API: set LLM_URL, LLM_KEY, LLM_MODEL."""
    fail = False
    def phrase(self, fact):
        if self.fail: raise ModelError("simulated outage")
        body = {"model": os.environ["LLM_MODEL"], "messages": [
            {"role":"system","content":"Rephrase this fact warmly in under 40 words. Add nothing."},
            {"role":"user","content":fact}]}
        req = urllib.request.Request(os.environ["LLM_URL"], json.dumps(body).encode(),
            {"Authorization":"Bearer "+os.environ["LLM_KEY"],"Content-Type":"application/json"})
        try:
            out = json.load(urllib.request.urlopen(req, timeout=10))["choices"][0]["message"]["content"]
        except Exception as e:
            raise ModelError(type(e).__name__)
        # Guard: no new numbers and no promises
        if set(re.findall(r"\d+", out)) - set(re.findall(r"\d+", fact)) or re.search(r"guaranteed (profit|return)|will (rise|grow)", out, re.I):
            return fact
        return out

def make_model():
    return APIModel() if os.getenv("LLM_KEY") else MockModel()
