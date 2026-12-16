import json, os, html
from collections import Counter
from http.server import HTTPServer, BaseHTTPRequestHandler
from agent import Agent
from llm import make_model

agent = Agent(os.getenv("DB","demo.db"), make_model())
SEED = {"asha":["what is digital gold?","what are the fees?"],"ravi":["compare with other apps","any discount?","discount please"],
 "meena":["budget 500","what is the risk?","start onboarding"],"john":["stop messaging me"]}

def report():
    db = agent.db
    leads = [(i, json.loads(x)) for i,x in db.execute("select * from leads")]
    ev = db.execute("select intent, ms from events").fetchall()
    c = Counter(i for i,_ in ev); st = Counter(s["status"] for _,s in leads)
    lost = Counter()
    for _,s in leads:
        said = " ".join(h["user"].lower() for h in s["history"])
        if s["status"] != "converted":
            lost["opted out" if s["opted_out"] else "discount/price" if s["discount_asks"] else "competitor" if "compare" in said else "undecided"] += 1
    n = len(leads) or 1
    actions = {"discount/price":"Explain fees earlier; decide whether to approve an offer.","competitor":"Get verified competitor facts.",
      "undecided":"Follow up only with consented leads.","opted out":"Review follow-up frequency."}
    return {"leads":len(leads),"funnel":dict(st),"conversion_rate":f"{st['converted']/n:.0%}",
      "product_demand":{k:v for k,v in c.items() if k in ("fees","risk","storage","minimum","what","onboarding")},
      "lost_reasons":dict(lost),"recommended_actions":[actions[k] for k,_ in lost.most_common(3)],
      "fallbacks":c["fallback"],"escalations":c["escalate"],
      "avg_latency_ms":round(sum(m for _,m in ev)/(len(ev) or 1),1),
      "lead_summaries":[{"id":i,"status":s["status"],"budget":s["budget"],"consent":s["consent"],"turns":len(s["history"]),
          "last":s["history"][-1]["user"] if s["history"] else ""} for i,s in leads]}

PAGE = """<meta name=viewport content="width=device-width"><style>body{font:16px system-ui;max-width:640px;margin:auto;padding:12px}
#log{height:50vh;overflow:auto;border:1px solid #ccc;padding:8px}button,input{font:inherit;padding:6px;margin:2px}</style>
<h3>Digital Gold Assistant (mock prototype, not affiliated with PhonePe)</h3>
Lead <input id=l value=demo size=8><label><input type=checkbox id=c> consent to follow-up</label><label><input type=checkbox id=f> simulate outage</label>
<div id=log></div><input id=m size=30 placeholder="Ask about fees, risk..."><button onclick=send()>Send</button>
<button onclick="post('purchase')">Mock purchase</button><p><a href=/report>Report</a> <button onclick="post('reset')">Reset demo</button>
<script>const $=id=>document.getElementById(id)
function add(t){const p=document.createElement('p');p.textContent=t;$('log').append(p);p.scrollIntoView()}
async function post(a,text){const r=await(await fetch('/'+a,{method:'POST',body:JSON.stringify({lead:$('l').value,text,consent:$('c').checked,fail:$('f').checked})})).json();add('Agent: '+r.reply)}
function send(){const t=$('m').value;if(!t)return;add('You: '+t);$('m').value='';post('chat',t)}
$('m').onkeydown=e=>{if(e.key=='Enter')send()}</script>"""

def handle(path, d):
    if path == "/reset":
        agent.db.executescript("delete from leads; delete from events;")
        for lid, msgs in SEED.items():
            for m in msgs: agent.reply(lid, m)
        return "Demo reset with seeded leads."
    lid = d["lead"][:40]; s = agent.lead(lid)
    if not s["opted_out"]: s["consent"] = bool(d.get("consent")); agent.save(lid, s)
    if path == "/purchase":
        if s["status"] != "onboarding" or not s["consent"] or s["opted_out"]:
            return "Say 'start onboarding' and give consent first."
        s["status"] = "converted"; agent.save(lid, s)
        return "Mock purchase recorded. No real money moved."
    agent.model.fail = bool(d.get("fail"))
    return agent.reply(lid, d["text"][:500])

class H(BaseHTTPRequestHandler):
    def out(self, body, kind="text/html"):
        self.send_response(200); self.send_header("Content-Type", kind+"; charset=utf-8"); self.end_headers()
        self.wfile.write(body.encode())
    def do_GET(self):
        if self.path == "/report":
            rows = "".join(f"<h4>{k}</h4><pre style='white-space:pre-wrap'>{html.escape(json.dumps(v,indent=1))}</pre>" for k,v in report().items())
            return self.out("<meta charset=utf-8><h2>Management report</h2><a href=/>Back</a>"+rows)
        self.out(PAGE)
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.out(json.dumps({"reply":handle(self.path, d)}), "application/json")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000)); print(f"http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), H).serve_forever()
