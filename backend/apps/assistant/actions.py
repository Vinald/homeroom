"""
Guided, multi-turn actions the assistant can perform (as opposed to the
read-only lookups in tools.py). Each action collects its required fields
one at a time across requests — the caller round-trips `pending_action`
(a small dict: {"type": ..., "fields": {...}}) between turns since this API
is otherwise stateless. See service.handle_message for the per-turn wiring
and the permission check (every action here is platform-admin-only).
"""

import re
import secrets

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import validate_email
from django.db import IntegrityError

from apps.billing.models import Plan
from apps.billing.services import provision_school

CREATE_SCHOOL_TRIGGERS = ("create a school", "create school", "add a school", "new school", "add school")

SUBDOMAIN_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _validate_max_length(limit):
    def validate(value):
        if not value:
            return "That can't be empty."
        if len(value) > limit:
            return f"Keep it under {limit} characters."
        return None

    return validate


def _validate_subdomain(value):
    from apps.tenants.models import School

    if not value or not SUBDOMAIN_RE.match(value):
        return "Lowercase letters, numbers, and hyphens only."
    if School.objects.filter(subdomain=value).exists():
        return "That subdomain is already taken."
    return None


def _validate_admin_email(value):
    from apps.accounts.models import User

    try:
        validate_email(value)
    except DjangoValidationError:
        return "That doesn't look like a valid email address."
    if User.objects.filter(email__iexact=value).exists():
        return "An account with that email already exists."
    return None


CREATE_SCHOOL_FIELDS = [
    {"name": "name", "prompt": "What's the new school's name?", "validate": _validate_max_length(255)},
    {
        "name": "subdomain",
        "prompt": (
            'What subdomain should it use? Lowercase letters, numbers, and hyphens only '
            '(e.g. "aquila" for aquila.yourapp.com).'
        ),
        "normalize": lambda v: re.sub(r"\s+", "-", v.strip().lower()),
        "validate": _validate_subdomain,
    },
    {
        "name": "admin_first_name",
        "prompt": "What's the first name of the school's admin?",
        "validate": _validate_max_length(150),
    },
    {
        "name": "admin_email",
        "prompt": "What's that admin's email address?",
        "normalize": lambda v: v.strip(),
        "validate": _validate_admin_email,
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
        # Nothing left to collect from a previous, already-complete turn — go straight to creation.
        return _finish_create_school(fields)

    value = answer.strip()
    if current_field.get("normalize"):
        value = current_field["normalize"](value)

    validator = current_field.get("validate")
    if validator:
        error = validator(value)
        if error:
            return f"{error} {current_field['prompt']}", {"type": "create_school", "fields": fields}

    fields[current_field["name"]] = value

    remaining = _next_field(fields)
    if remaining is not None:
        return remaining["prompt"], {"type": "create_school", "fields": fields}

    return _finish_create_school(fields)


def _finish_create_school(fields):
    plan = Plan.objects.filter(is_active=True).order_by("order", "price").first()
    if plan is None:
        return "There's no active subscription plan configured to assign — ask an engineer to add one first.", None

    generated_password = secrets.token_urlsafe(16)

    try:
        school, admin_user, _subscription = provision_school(
            school_name=fields["name"],
            subdomain=fields["subdomain"],
            admin_first_name=fields["admin_first_name"],
            admin_email=fields["admin_email"],
            admin_password=generated_password,
            plan=plan,
        )
    except IntegrityError as exc:
        # Someone else grabbed this subdomain or email between our validation
        # check and the insert — re-prompt for the right field rather than 500ing.
        field_name = "admin_email" if "email" in str(exc).lower() else "subdomain"
        retry_fields = {k: v for k, v in fields.items() if k != field_name}
        prompt = next(f["prompt"] for f in CREATE_SCHOOL_FIELDS if f["name"] == field_name)
        taken_thing = "email" if field_name == "admin_email" else "subdomain"
        return f"That {taken_thing} was just taken — try another. {prompt}", {
            "type": "create_school",
            "fields": retry_fields,
        }

    return (
        f'Created school "{school.name}" ({school.subdomain}) on the {plan.name} plan.\n'
        f"Admin login: {admin_user.email} / {generated_password}\n"
        "Share this password securely and have them change it after first login."
    ), None
