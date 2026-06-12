"""PSI Framework — Problem · Solution · Impact value-story schema + coherency gate.

A filled `ValueStory` is the single source of truth for a product's narrative. The
video narration, the offer one-pager, and the sales points all render from it, so they
can't drift. `validate_coherency` is the gate: an artifact may not ship until it returns
no issues (coherency 1:1 + altitude in band).
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class Mode(str, Enum):
    can = "CAN"   # projected impact (pitch / smoke-test)
    did = "DID"   # realized impact (case study)


class Evidence(BaseModel):
    kind: str          # "review" | "metric" | "benchmark"
    content: str       # the quote or the number
    ref: str = ""      # source pointer


class Problem(BaseModel):
    id: str
    segment: str
    pain: str                       # one outcome-level sentence
    evidence: list[Evidence]        # REQUIRED — grounding, never asserted
    cost_of_inaction: str


class Solution(BaseModel):
    id: str
    addresses: str                  # Problem.id (traceability)
    capability: str                 # business-outcome sentence (the altitude line)
    proof_beat: str                 # ONE technical layer — credibility, capped
    reusable: bool = True


class Impact(BaseModel):
    id: str
    from_solution: str              # Solution.id
    metric: str
    baseline: str
    target: str
    business_translation: str       # € / time / risk
    measurement: str                # how it's measured
    mode: Mode = Mode.can


class ValueStory(BaseModel):
    title: str
    problems: list[Problem] = Field(default_factory=list)
    solutions: list[Solution] = Field(default_factory=list)
    impacts: list[Impact] = Field(default_factory=list)


# Altitude heuristics — buzzwords (too high) vs implementation terms (too low).
_TOO_HIGH = ["synergy", "leverage ai", "optimize operations", "streamline",
             "cutting-edge", "revolutionize", "seamless", "next-gen", "best-in-class"]
_TOO_LOW = ["redis", "setnx", "mutex", "checkpointer", "pydantic", "langgraph",
            "postgres", "webhook", "ttl", "json schema", "api endpoint", "vector index"]


def validate_coherency(s: ValueStory) -> list[str]:
    """Return a list of issues. Empty list == passes the gate."""
    issues: list[str] = []
    pids = {p.id for p in s.problems}
    sids = {x.id for x in s.solutions}

    # --- Rule 2: coherency / traceability ---
    for p in s.problems:
        if not p.evidence:
            issues.append(f"PROBLEM {p.id}: no evidence (grounding required)")
    answered = {x.addresses for x in s.solutions}
    for p in s.problems:
        if p.id not in answered:
            issues.append(f"PROBLEM {p.id}: no solution (orphan problem)")
    for x in s.solutions:
        if x.addresses not in pids:
            issues.append(f"SOLUTION {x.id}: addresses unknown problem '{x.addresses}'")
    produced = {i.from_solution for i in s.impacts}
    for x in s.solutions:
        if x.id not in produced:
            issues.append(f"SOLUTION {x.id}: no impact (claim with no measured outcome)")
    for i in s.impacts:
        if i.from_solution not in sids:
            issues.append(f"IMPACT {i.id}: from unknown solution '{i.from_solution}'")
        if not i.measurement.strip():
            issues.append(f"IMPACT {i.id}: no measurement (number you can't defend)")

    # --- Rule 1: altitude ---
    psi_text = " ".join([p.pain for p in s.problems]
                        + [x.capability for x in s.solutions]
                        + [i.business_translation for i in s.impacts]).lower()
    for w in _TOO_HIGH:
        if w in psi_text:
            issues.append(f"ALTITUDE too high: vague phrase '{w}' in a P/S/I line")
    cap_text = " ".join(x.capability for x in s.solutions).lower()
    for w in _TOO_LOW:
        if w in cap_text:
            issues.append(f"ALTITUDE too low: implementation term '{w}' in a capability "
                          f"(move it to proof_beat)")
    return issues


if __name__ == "__main__":
    story = ValueStory(
        title="Turó Park Front Desk — booking strand",
        problems=[Problem(
            id="booking",
            segment="small/mid private clinics",
            pain="lose patients before the first visit because booking is unreliable",
            evidence=[Evidence(kind="review", content="they booked the same time with 3 people")],
            cost_of_inaction="every collision is a lost first visit + the lifetime of care behind it",
        )],
        solutions=[Solution(
            id="frontdesk_booking",
            addresses="booking",
            capability="books real, held slots so two patients can never land in the same time, "
                       "and confirms instantly in the patient's language",
            proof_beat="true slot reservation with locking, not a shared spreadsheet",
        )],
        impacts=[Impact(
            id="onboarding",
            from_solution="frontdesk_booking",
            metric="onboarding rate (inquiry -> booked -> shown)",
            baseline="leaking at every step",
            target="up to 2x",
            business_translation="more first visits from the same demand, no extra marketing spend",
            measurement="the agent's own funnel metrics",
            mode=Mode.can,
        )],
    )
    print("issues:", validate_coherency(story) or "none — passes the gate")
