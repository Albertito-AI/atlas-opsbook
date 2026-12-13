"""Find untested conditions in an Opsbook draft using practice cases only."""

DESCRIPTION = (
    "Audit one draft check on labelled practice cases. Encode when and context as "
    "field/value pairs. Find false alarms, missed checks and missing one-field controls. "
    "Keep independent exam labels out."
)
_TEXT = {"type": "string", "minLength": 1, "maxLength": 96}
_PAIRS = {
    "type": "array", "minItems": 1, "maxItems": 16,
    "items": {
        "type": "object", "required": ["field", "value"], "additionalProperties": False,
        "properties": {"field": _TEXT, "value": _TEXT},
    },
}
SCHEMA = {
    "type": "object", "required": ["check", "when", "practice"], "additionalProperties": False,
    "properties": {
        "check": _TEXT, "when": _PAIRS,
        "practice": {
            "type": "array", "minItems": 1, "maxItems": 64,
            "items": {
                "type": "object", "required": ["id", "context", "expected"],
                "additionalProperties": False,
                "properties": {
                    "id": _TEXT, "context": _PAIRS,
                    "expected": {"type": "array", "items": _TEXT, "maxItems": 32},
                },
            },
        },
    },
}
EXAMPLE = {
    "check": "install-clean",
    "when": [{"field": "task", "value": "ship"}, {"field": "artefact", "value": "package"}],
    "practice": [
        {"id": "wheel", "expected": ["install-clean"], "context": [
            {"field": "task", "value": "ship"}, {"field": "artefact", "value": "package"}
        ]},
        {"id": "guide", "expected": [], "context": [
            {"field": "task", "value": "ship"}, {"field": "artefact", "value": "guide"}
        ]},
    ],
}


def _fields(pairs):
    fields = {p["field"]: p["value"] for p in pairs}
    if len(fields) != len(pairs):
        raise ValueError("Repeated field in a context or rule.")
    return fields


def analyse(data: dict) -> dict:
    when = _fields(data["when"])
    contexts = set()
    positives, controls = {}, {}
    missed, extra = [], []
    seen = set()
    for case in data["practice"]:
        key = case["id"]
        context = _fields(case["context"])
        signature = frozenset(context.items())
        if key in seen or signature in contexts:
            raise ValueError("Use distinct practice IDs and contexts.")
        seen.add(key)
        contexts.add(signature)
        matches = when.items() <= context.items()
        expected = data["check"] in case["expected"]
        if matches and expected:
            positives[key] = context
        elif matches:
            extra.append(key)
        elif expected:
            missed.append(key)
        else:
            controls[key] = context

    # A near miss should differ on just one condition. Otherwise the changed
    # check could be explained by another field such as the operating system.
    witnesses = {}
    for good, base in positives.items():
        for control, other in controls.items():
            changed = [k for k in base.keys() | other.keys() if base.get(k) != other.get(k)]
            if len(changed) == 1 and changed[0] in when:
                witnesses.setdefault(changed[0], [good, control])
    gaps = [key for key in when if key not in witnesses]
    return {
        "check": data["check"], "missed": missed, "unnecessary": extra,
        "matched_positive_count": len(positives),
        "controls_by_condition": witnesses, "untested_conditions": gaps,
        "next": (
            "Review conflicting labels or revise the rule before further testing." if missed or extra else
            "Supply a matching positive practice case." if not positives else
            "Vary each untested field alone and label the result independently." if gaps else
            "Use separately labelled cases in Opsbook evaluate before considering promotion."
        ),
    }
