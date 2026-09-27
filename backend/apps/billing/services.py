from django.db import transaction

from rest_framework.exceptions import ValidationError

from .models import Subscription


def provision_school(*, school_name, subdomain, admin_first_name, admin_email, admin_password, plan, admin_last_name=""):
    """
    Creates a School together with its first school_admin user and an active
    Subscription, in one transaction. Shared by the public signup flow
    (apps.billing.views.SignupView) and the assistant's create-school action
    so the two can't drift apart and leave a school with no admin.
    """
    from apps.accounts.models import User
    from apps.tenants.models import School

    with transaction.atomic():
        school = School.objects.create(name=school_name, subdomain=subdomain)
        admin_user = User.objects.create(
            email=admin_email,
            first_name=admin_first_name,
            last_name=admin_last_name,
            role=User.Role.SCHOOL_ADMIN,
            school=school,
        )
        admin_user.set_password(admin_password)
        admin_user.save()
        subscription = Subscription.objects.create(school=school, plan=plan)

    return school, admin_user, subscription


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
