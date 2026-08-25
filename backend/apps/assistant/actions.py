"""
Guided, multi-turn actions the assistant can perform (as opposed to the
read-only lookups in tools.py). Each action collects its required fields
one at a time across requests — the caller round-trips `pending_action`
(a small dict: {"type": ..., "fields": {...}}) between turns since this API
is otherwise stateless. See service.handle_message for the per-turn wiring
and the permission check (every action here is platform-admin-only).
"""

import re

from apps.tenants.serializers import SchoolSerializer

CREATE_SCHOOL_TRIGGERS = ("create a school", "create school", "add a school", "new school", "add school")

CREATE_SCHOOL_FIELDS = [
    {"name": "name", "prompt": "What's the new school's name?"},
    {
        "name": "subdomain",
        "prompt": (
            'What subdomain should it use? Lowercase letters, numbers, and hyphens only '
            '(e.g. "aquila" for aquila.yourapp.com).'
        ),
        "normalize": lambda v: re.sub(r"\s+", "-", v.strip().lower()),
    },
]


def _next_field(fields):
    return next((f for f in CREATE_SCHOOL_FIELDS if f["name"] not in fields), None)


def start_create_school():
    return CREATE_SCHOOL_FIELDS[0]["prompt"], {"type": "create_school", "fields": {}}


def continue_create_school(answer, pending_fields):
    fields = dict(pending_fields)
    current_field = _next_field(fields)
    if current_field is None:
        # Nothing left to collect from a previous, already-complete turn — re-validate as-is.
        return _finish_create_school(fields)

    value = answer.strip()
    if current_field.get("normalize"):
        value = current_field["normalize"](value)
    fields[current_field["name"]] = value

    remaining = _next_field(fields)
    if remaining is not None:
        return remaining["prompt"], {"type": "create_school", "fields": fields}

    return _finish_create_school(fields)


def _finish_create_school(fields):
    serializer = SchoolSerializer(data=fields)
    if not serializer.is_valid():
        failed_field = next(
            (f for f in CREATE_SCHOOL_FIELDS if f["name"] in serializer.errors), CREATE_SCHOOL_FIELDS[-1]
        )
        message = "; ".join(
            f"{field}: {', '.join(str(m) for m in msgs)}" for field, msgs in serializer.errors.items()
        )
        retry_fields = {k: v for k, v in fields.items() if k != failed_field["name"]}
        return f"{message}. {failed_field['prompt']}", {"type": "create_school", "fields": retry_fields}

    school = serializer.save()
    return f'Created school "{school.name}" ({school.subdomain}).', None
