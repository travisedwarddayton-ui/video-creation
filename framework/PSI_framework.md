# The PSI Framework — Problem · Solution · Impact

The narrative spine for every client-facing artifact (video, one-pager, pitch). It exists
to do two things business buyers demand: **coherency** (every claim traces) and **altitude**
(never too technical, never too fluffy). Fill it once per product; the video, the one-pager,
and the sales points all render from the same filled object — so they can't contradict.

---

## The three statements (each grounded, each templated)

### PROBLEM — *what they lose, in their own words*
- **Segment / persona** — who feels it
- **Pain** — one outcome-level sentence (a lost result, not a technical fault)
- **Evidence** — REQUIRED. Review quote or data. No asserted pain. *(grounding, never invent)*
- **Cost of inaction** — what it costs them today (€ / time / risk)

> **Template:** *"[Segment] lose [outcome] because [pain] — you can hear it in their own words: [evidence]. Today that costs them [cost]."*

### SOLUTION — *the capability, with one beat of proof*
- **Capability** — a business-outcome sentence (this is the altitude line)
- **Proof beat** — exactly ONE layer of "how", to prove it's real (capped)
- **Addresses** — which Problem it answers (traceability)

> **Template:** *"[Product] [does X] so [business outcome]. Under the hood, [one proof beat] — so it actually holds up."*

### IMPACT — *the metric that moves, and how you'll know*
- **Metric** — the KPI (e.g., onboarding rate)
- **Baseline → Target** — from / to
- **Business translation** — € / time / risk
- **Measurement** — how it's measured (keeps it honest)
- **Mode** — `CAN` (projected) or `DID` (realized)

> **Template:** *"[Metric] goes from [baseline] to [target]: [business translation]. Measured by [method]."*

---

## RULE 1 — Altitude (the heart of the framework)

The right altitude is the **Capability + Outcome** layer, with **one** beat of proof allowed
below it. Two failure modes are banned:

| | Example (the booking fix) |
|---|---|
| ❌ **Too low** (implementation) | *"Atomic slot reservation via a Redis SETNX lock keyed by tenant+slot, 30s TTL."* |
| ✅ **Right** (capability + outcome, +1 proof beat) | *"It books real, held slots — so two patients can never land in the same time. With proper locking, not a shared calendar."* |
| ❌ **Too high** (fluff) | *"We optimize your scheduling operations with AI."* |

**The dual-audience test — every statement must pass both:**
> *Would a clinic owner nod? AND would a sharp engineer believe it's real?*
Too low fails the owner. Too high fails the engineer. The framework lives where both pass.

The validator flags implementation jargon in a **capability** (too low) and vague buzzwords
in any P/S/I line (too high). Implementation detail isn't deleted — it moves to the
`proof_beat`, capped at one layer.

---

## RULE 2 — Coherency (everything traces 1:1)

No orphan claims. The validator enforces:
- every **Problem** has **evidence** (grounded)
- every **Problem** is answered by a **Solution** (no unsolved pain shown)
- every **Solution** answers a real **Problem** (no solution to nothing)
- every **Solution** produces an **Impact** (no capability without a measured outcome)
- every **Impact** has a **measurement** (no number you can't defend)

This is the same `node → review → scene` traceability from the Front Desk plan, promoted to
a rule. If it doesn't trace, it doesn't ship.

---

## How it plugs into the pipeline

```
diagnose (reviews)  →  fill ValueStory  →  validate_coherency()  ──fail──►  fix
                                                  │ pass (gate)
                                                  ▼
                              render → video narration  +  offer one-pager  +  sales points
```
The filled `ValueStory` (see `psi.py`) is the single source of truth. One object → many
artifacts, guaranteed consistent. Validation is a **gate** (HARD rule #5: no bandaids).

---

## Worked example — Turó Park Front Desk (one of five strands)

- **PROBLEM** — *Small/mid private clinics lose patients before the first visit because
  booking is unreliable. In their own words: "they booked the same time with 3 people."
  Every collision is a lost first visit — and the lifetime of care behind it.*
- **SOLUTION** — *The AI Front Desk books real, held slots so two patients can never collide,
  and confirms instantly in the patient's language. Under the hood: true slot reservation
  with locking, not a shared spreadsheet.* (addresses → booking problem)
- **IMPACT** — *Onboarding rate (inquiry → booked → shown) goes from leaking-at-every-step to
  up to 2×: more first visits from the same demand, no extra marketing spend. Measured by the
  agent's own funnel metrics.* (mode: CAN)

Repeat for the other four strands (messaging, reminders, refunds, billing) → the full
ValueStory drives the whole "CAN double their onboarding" video.
