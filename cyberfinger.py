#!/usr/bin/env python3
"""
Cyberfinger AI by Keven Griggs — prototype v0.1

A truth-seeking critical-thinking loop engine.

Cyberfinger does not trust the first scan. It loops through deep-seeking
layers — surface, pattern, source, root — asking harder questions on each
pass, flagging weak signals, and leaving a fingerprint (a SHA-256 trace)
of exactly what was examined.

Important: the score measures how well-supported and checkable a claim is.
It is not a verdict that a claim is true or false.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field


ABSOLUTE_WORDS = {
    "always", "never", "everyone", "nobody", "guaranteed", "proven",
    "undeniable", "impossible", "certainly", "definitely",
}
URGENCY_WORDS = {
    "urgent", "immediately", "now", "hurry", "limited", "act fast",
    "before it's too late", "breaking",
}
EMOTIONAL_WORDS = {
    "shocking", "outrageous", "terrifying", "miracle", "secret",
    "they don't want you to know", "wake up", "stupid", "evil",
}


@dataclass
class LoopResult:
    layer: str
    question: str
    findings: list[str] = field(default_factory=list)


@dataclass
class CyberfingerReport:
    claim: str
    fingerprint: str
    source: str | None
    evidence_count: int
    support_score: int
    verdict: str
    flags: list[str]
    loops: list[LoopResult]
    next_questions: list[str]


def fingerprint_signal(text: str) -> str:
    """Leave a trace: a stable fingerprint of the exact signal examined."""
    normalized = " ".join(text.strip().lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _contains_any(text: str, phrases: set[str]) -> list[str]:
    lowered = text.lower()
    return sorted(p for p in phrases if p in lowered)


def analyze_claim(
    claim: str,
    source: str | None = None,
    evidence: list[str] | None = None,
) -> CyberfingerReport:
    evidence = evidence or []
    flags: list[str] = []
    loops: list[LoopResult] = []
    score = 50

    # Loop 1 — Surface: what does the signal claim to be?
    surface = LoopResult(
        layer="surface",
        question="What exactly is being claimed, in plain words?",
    )
    if len(claim.split()) < 4:
        surface.findings.append("Claim is very short; there is little to test yet.")
        flags.append("too little detail to test")
        score -= 10
    else:
        surface.findings.append("Claim is specific enough to examine.")
        score += 5

    absolutes = _contains_any(claim, ABSOLUTE_WORDS)
    if absolutes:
        surface.findings.append(f"Absolute language detected: {', '.join(absolutes)}.")
        flags.append("absolute language")
        score -= 10
    loops.append(surface)

    # Loop 2 — Pattern: does it stay consistent under pressure?
    pattern = LoopResult(
        layer="pattern",
        question="Does the claim stay consistent, or does it rely on pressure?",
    )
    urgency = _contains_any(claim, URGENCY_WORDS)
    emotion = _contains_any(claim, EMOTIONAL_WORDS)
    if urgency:
        pattern.findings.append(f"Urgency pressure detected: {', '.join(urgency)}.")
        flags.append("urgency pressure")
        score -= 10
    if emotion:
        pattern.findings.append(f"Emotional loading detected: {', '.join(emotion)}.")
        flags.append("emotional loading")
        score -= 10
    if not urgency and not emotion:
        pattern.findings.append("No obvious urgency or emotional pressure in the wording.")
        score += 10
    if re.search(r"\d", claim):
        pattern.findings.append("Claim contains numbers, which can be checked.")
        score += 5
    loops.append(pattern)

    # Loop 3 — Source: who or what really sent it, and why?
    source_loop = LoopResult(
        layer="source",
        question="Who is the source, and what do they gain if I believe this?",
    )
    if source:
        source_loop.findings.append(f"Source named: {source}. It can be checked.")
        score += 15
    else:
        source_loop.findings.append("No source named. The signal is anonymous.")
        flags.append("no source named")
        score -= 15
    loops.append(source_loop)

    # Loop 4 — Root: what is true underneath it all?
    root = LoopResult(
        layer="root",
        question="What evidence would change my mind, either way?",
    )
    if evidence:
        root.findings.append(f"{len(evidence)} piece(s) of evidence supplied for checking.")
        score += min(20, 10 * len(evidence))
    else:
        root.findings.append("No evidence supplied yet. Deep seeking cannot finish here.")
        flags.append("no evidence supplied")
        score -= 15
    loops.append(root)

    score = max(0, min(100, score))
    if score >= 75:
        verdict = "Well-supported signal — still verify independently."
    elif score >= 50:
        verdict = "Mixed signal — keep looping before trusting it."
    elif score >= 30:
        verdict = "Weak signal — major questions remain unanswered."
    else:
        verdict = "Untrusted signal — do not act on this yet."

    next_questions = [
        "Who is the original source, not just who repeated it?",
        "What independent evidence confirms or contradicts this?",
        "What would prove this claim wrong?",
        "Who benefits if I believe or share this?",
    ]

    return CyberfingerReport(
        claim=claim,
        fingerprint=fingerprint_signal(claim),
        source=source,
        evidence_count=len(evidence),
        support_score=score,
        verdict=verdict,
        flags=flags,
        loops=loops,
        next_questions=next_questions,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Cyberfinger AI — critical thinking loop engine")
    parser.add_argument("claim", help="The claim or signal to examine")
    parser.add_argument("--source", help="Who or what the claim came from")
    parser.add_argument(
        "--evidence",
        action="append",
        default=[],
        help="A piece of supporting evidence (repeatable)",
    )
    parser.add_argument("--json", action="store_true", help="Print the report as JSON")
    args = parser.parse_args()

    report = analyze_claim(args.claim, source=args.source, evidence=args.evidence)

    if args.json:
        print(json.dumps(asdict(report), indent=2))
        return

    print("CYBERFINGER AI by Keven Griggs")
    print("Identity at the quantum edge. Truth you can verify.")
    print()
    print(f"Claim:       {report.claim}")
    print(f"Fingerprint: {report.fingerprint}")
    print(f"Score:       {report.support_score}/100 (support & checkability, not truth)")
    print(f"Verdict:     {report.verdict}")
    if report.flags:
        print(f"Flags:       {', '.join(report.flags)}")
    print()
    for loop in report.loops:
        print(f"[{loop.layer.upper()}] {loop.question}")
        for finding in loop.findings:
            print(f"  - {finding}")
    print()
    print("Keep seeking:")
    for question in report.next_questions:
        print(f"  ? {question}")


if __name__ == "__main__":
    main()
