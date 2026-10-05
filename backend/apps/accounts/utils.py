from django.conf import settings
from django.utils.crypto import get_random_string
from django.utils.text import slugify

from .models import User


def generate_temp_password() -> str:
    return get_random_string(12)


def generate_unique_email(first_name: str, last_name: str) -> str:
    """
    firstname.lastname@<settings.SCHOOL_DOMAIN>, deduplicated with a numeric
    suffix on collision. These are login identifiers, not real deliverable
    addresses — no email sending is set up for them, and this keeps
    auto-generated addresses from ever colliding with someone's real email.
    """
    first = slugify(first_name) or "user"
    last = slugify(last_name)
    base = f"{first}.{last}" if last else first
    domain = settings.SCHOOL_DOMAIN

    candidate = f"{base}@{domain}"
    suffix = 2
    while User.objects.filter(email=candidate).exists():
        candidate = f"{base}{suffix}@{domain}"
        suffix += 1
    return candidate


def is_parent_of(user, student) -> bool:
    """Whether `user` is a parent role with `student` among their linked children."""
    return user.role == User.Role.PARENT and student.parents.filter(user=user).exists()
