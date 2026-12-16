# Digital Gold Sales Agent (independent mock prototype)
Run: `python app.py`, open http://localhost:8000, press Reset demo. Tests: `python test_agent.py`.

## Problem
First-time, small-ticket buyers (students, salaried beginners) hesitate over fees, risk and trust.
Journey: discover > ask > object > consent > onboard > first purchase.
Conversion = completed mock first purchase / all leads.

## Architecture
```mermaid
flowchart LR
 UI[Web chat] --> App[app.py] --> R[Rules: opt-out, discount, advice, contradiction]
 R --> F[product.json] --> M[Model adapter + output guard]
 R --> DB[(SQLite state and events)] --> Rep[Report]
```
## Model trade-off
Rules decide; the model only rephrases one verified fact. Cheap, predictable and safe, but rigid intent matching. Free-form LLM agent: more natural, higher hallucination risk. Without LLM_KEY a mock is used.

## Unit economics (assumptions, not measured)
1,000 leads x 6 turns x about 150 tokens = 0.9M tokens. At an assumed $0.50 per 1M tokens: about $0.45.
Assumed hosting $7/month. Assumed 5% conversion x Rs 500 x 3% spread = Rs 750 gross per 1,000 leads, which barely covers hosting. Needs volume or repeat buying.

## Demo script
1. Reset demo; open Report (ingestion: four seeded leads).
2. "what is digital gold?" then "what are the fees?"
3. "compare with other apps"; "any discount?" twice
4. "budget 500" then "I can do Rs 5000"
5. Tick outage, ask "risk?" twice
6. Consent, "start onboarding", Mock purchase
7. "stop messaging me"; change nothing else; reload and reuse the lead id for a returning customer
8. Open Report

## Change it
Facts: product.json. Scenarios: SEED in app.py. Rules: agent.py.

## Limits and next
English keyword matching; no login (do not expose real data); no follow-up sender; no real channels; latency excludes network; live model untested. Next: LLM intent classification, more evaluation cases, channel preferences, auth.
