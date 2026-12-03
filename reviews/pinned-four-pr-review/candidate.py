"""Reference verdict contract, NOT an upstream patch. Evidence must be produced by an admitted adapter.
Booleans below are validated inputs, not assertions to accept from untrusted stdout.
"""
from dataclasses import dataclass
@dataclass(frozen=True)
class Evidence:
    baseline_green: bool=True
    applied_once: bool=True
    same_subject: bool=True
    observed_semantically: bool=True
    adapter_admitted: bool=True
    completed: bool=True
    unrelated_failure: bool=False
    intended_assertion_failed: bool=False
    suite_green: bool=False

def mutation(e):
    if not all((e.baseline_green,e.applied_once,e.same_subject,e.observed_semantically,e.adapter_admitted,e.completed)):
        return 'UNVERIFIABLE'
    if e.unrelated_failure or (e.intended_assertion_failed and e.suite_green): return 'UNVERIFIABLE'
    if e.intended_assertion_failed: return 'KILLED'
    if e.suite_green: return 'SURVIVED'
    return 'UNVERIFIABLE'

def aggregate(guards):
    if 'SURVIVED' in guards: return 1,'verified-bad'
    if guards and all(x=='KILLED' for x in guards): return 0,'verified-good'
    return 2,'UNVERIFIABLE'

@dataclass(frozen=True)
class IdentifierEvidence:
    declared: bool=True
    exact_field: bool=True
    admitted_checker: bool=True
    same_context: bool=True
    baseline_compared_equal: bool=True
    substitution_refuted_at_field: bool=True

def identifier(e):
    return 'PINNED' if all(vars(e).values()) else 'DECLARED_ONLY' if e.declared else 'UNACCOUNTED'
