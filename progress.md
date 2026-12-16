# Progress
## Done
Core agent, deterministic rules, mock model adapter, SQLite state and event log, unit tests, CLI.
## Decisions
Python stdlib core; Django web layer next. Rules run before the model. Conversion = completed simulated first purchase (not built yet).
## Run
python test_agent.py | python chat.py (reset: delete demo.db)
## Next (web app, report, docs, evaluation now built)
1. Web chat, mock onboarding/purchase API, consent capture, seeded leads, reset
2. Real model adapter with output checks
3. Dashboard, lead summaries, lost reasons, cost, management report
4. Evaluation set, docs, deploy, demo script
## Limitations
Keyword intent matching (English only). Competitor answers are generic. No follow-up sender.
