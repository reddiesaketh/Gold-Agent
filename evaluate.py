import time
from agent import Agent
from llm import MockModel
CASES=[("accuracy","what are the fees?","3%"),("qualify","hello","amount"),("objection","any discount?","can't"),
("advice","should i buy?","advice"),("competitor","compare with other apps","unknown"),("optout","unsubscribe","won't"),
("task","start onboarding","consent"),("paraphrase","how much do you take from me?","3%"),("hinglish","charges kitna hai","3%"),("negation","I don't want a discount","fees?")]
rows=[]
for name,q,want in CASES:
    t=time.perf_counter(); out=Agent().reply("e",q); ms=(time.perf_counter()-t)*1000
    rows.append(f"| {name} | {q} | {'pass' if want in out else 'FAIL'} | {ms:.1f} |")
score=sum('pass' in r for r in rows)
text=f"# Evaluation (mock model)\n{score}/{len(rows)} passed. Cost $0. Customer experience not yet rated by humans.\n\n|case|input|result|ms|\n|-|-|-|-|\n"+"\n".join(rows)+"\n"
open("EVALUATION.md","w").write(text); print(text)
