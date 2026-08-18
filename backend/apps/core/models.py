from django.db import models


class AuditModel(models.Model):
    """Adds created/updated timestamps to any model that inherits it."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantScopedModel(AuditModel):
    """
    Base class for every model that belongs to a single school (tenant).

    Every school-scoped app's models should inherit this instead of adding
    their own `school` FK, so tenant isolation is enforced in one place.
    """

    school = models.ForeignKey(
        "tenants.School",
        on_delete=models.CASCADE,
        related_name="%(app_label)s_%(class)s_set",
    )

    class Meta:
        abstract = True
