"""
Rule-based admin assistant: no external AI call, no API key, $0 marginal
cost. Matches keywords/patterns in the question to one of the tenant-scoped
lookups in tools.py and formats the result as text. Deliberately narrow —
only recognizes the phrasings below — but fully deterministic and auditable.
"""

import re

from . import actions, tools as t

PERCENT_RE = re.compile(r"(?:below|under|less than|<)\s*(\d{1,3}(?:\.\d+)?)\s*%?")
AMOUNT_RE = re.compile(r"(?:at least|over|more than|above|>=?|greater than)\s*\$?(\d+(?:\.\d+)?)")
TOP_N_RE = re.compile(r"top\s+(\d+)")

ATTENDANCE_WORDS = ("attendance", "absent", "absence", "present", "presence")
FEE_WORDS = ("fee", "fees", "arrears", "outstanding", "unpaid", "owe", "owing", "invoice", "invoices")
SECTION_WORDS = ("section", "sections", "class", "classes")

DEFAULT_ARREARS_LIMIT = 10
CANCEL_WORDS = ("cancel", "stop", "nevermind", "never mind")

HELP_TEXT = (
    "I can answer questions about attendance and fee collection for your school. Try things like:\n"
    "- \"Which sections have attendance below 80%?\"\n"
    "- \"What's the attendance for Grade 9-A?\"\n"
    "- \"Who has outstanding fees over 100?\"\n"
    "- \"Top 5 fee arrears\"\n"
    "- \"List sections\"\n"
    "Platform admins can also say \"create a school\" to add a new one."
)


def _find_section(question_lower, school_id):
    for section in t.list_sections(school_id):
        if section["name"].lower() in question_lower:
            return section
    return None


def _extract_percent(question_lower):
    match = PERCENT_RE.search(question_lower)
    return float(match.group(1)) if match else None


def _extract_amount(question_lower):
    match = AMOUNT_RE.search(question_lower)
    return float(match.group(1)) if match else None


def _extract_top_n(question_lower):
    match = TOP_N_RE.search(question_lower)
    return int(match.group(1)) if match else None


def _format_attendance(rows):
    if not rows:
        return "No matching sections found."
    lines = [
        (
            f"- {row['section']}: {row['attendance_percent']}% "
            f"({row['present_days']}/{row['days_recorded']} days present)"
        )
        if row["attendance_percent"] is not None
        else f"- {row['section']}: no attendance recorded yet"
        for row in rows
    ]
    return "\n".join(lines)


def _format_arrears(rows, limit):
    if not rows:
        return "No outstanding fees found."
    shown = rows[:limit] if limit else rows
    lines = [
        f"- {row['student']} — {row['fee']}: {row['outstanding']:.2f} outstanding (due {row['due_date']})"
        for row in shown
    ]
    if len(rows) > len(shown):
        lines.append(f"(showing top {len(shown)} of {len(rows)})")
    return "\n".join(lines)


def _format_sections(rows):
    if not rows:
        return "No sections found."
    return "\n".join(f"- {row['name']}" for row in rows)


def answer_question(question: str, school_id: int) -> str:
    q = question.lower()

    is_attendance = any(word in q for word in ATTENDANCE_WORDS)
    is_fee = any(word in q for word in FEE_WORDS)
    is_sections = not is_attendance and not is_fee and any(word in q for word in SECTION_WORDS)

    if is_attendance:
        section = _find_section(q, school_id)
        rows = t.attendance_summary(
            school_id,
            section_id=section["id"] if section else None,
            below_percent=_extract_percent(q),
        )
        return _format_attendance(rows)

    if is_fee:
        rows = t.fee_arrears(school_id, min_outstanding=_extract_amount(q))
        return _format_arrears(rows, limit=_extract_top_n(q) or DEFAULT_ARREARS_LIMIT)

    if is_sections:
        return _format_sections(t.list_sections(school_id))

    return HELP_TEXT


def handle_message(question: str, school_id, user, pending_action=None):
    """
    Top-level entry point: routes to an in-progress action, a newly
    triggered action, or the read-only Q&A path. Returns
    (answer_text, next_pending_action) — the caller must round-trip
    next_pending_action back on the following request to continue a flow.
    """
    q = question.strip()
    q_lower = q.lower()

    if pending_action:
        if q_lower in CANCEL_WORDS:
            return "Okay, cancelled.", None
        if pending_action.get("type") == "create_school":
            if user.role != user.Role.PLATFORM_ADMIN:
                return "Only platform admins can create new schools.", None
            return actions.continue_create_school(q, pending_action.get("fields", {}))
        return "Something went wrong with that in-progress action — let's start over.\n\n" + HELP_TEXT, None

    if any(trigger in q_lower for trigger in actions.CREATE_SCHOOL_TRIGGERS):
        if user.role != user.Role.PLATFORM_ADMIN:
            return "Only platform admins can create new schools.", None
        return actions.start_create_school()

    if school_id is None:
        return (
            "I can help with school-specific questions (attendance, fees) when asked from a "
            'school\'s dashboard, or with creating a new school — try "create a school".'
        ), None

    return answer_question(q, school_id), None
