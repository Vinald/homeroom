from rest_framework.exceptions import ValidationError

from .models import Subscription


def enforce_student_limit(school, *, additional: int = 1) -> None:
    """
    Raises if creating `additional` more students would push a school past its
    plan's student_limit. A school with no subscription (e.g. seeded before
    Phase 6 existed) is left unrestricted rather than locked out.
    """
    try:
        subscription = school.subscription
    except Subscription.DoesNotExist:
        return

    limit = subscription.plan.student_limit
    if limit is None:
        return

    from apps.accounts.models import StudentProfile

    current = StudentProfile.objects.filter(school=school).count()
    if current + additional > limit:
        raise ValidationError(
            {
                "detail": (
                    f"The {subscription.plan.name} plan allows up to {limit} students "
                    f"and this school already has {current}. Upgrade the plan to add more."
                )
            }
        )
