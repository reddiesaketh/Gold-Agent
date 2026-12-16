from agent import Agent
a = Agent("demo.db"); lead = input("Lead id: ") or "demo"
while (msg := input("you> ")) != "quit": print("agent>", a.reply(lead, msg))
