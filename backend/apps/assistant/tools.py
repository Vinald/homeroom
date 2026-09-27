"""
Read-only, tenant-scoped data lookups exposed to the AI assistant as tools.

Every function takes `school_id` as its first argument and every queryset
below is filtered by it — the assistant (and the model) never supplies the
school itself, so a compromised or hallucinated tool call can't cross a
tenant boundary. See apps/assistant/service.py for how these are bound.
"""

from decimal import Decimal

from django.db.models import Count, Exists, OuterRef, Q

from apps.academics.models import Enrollment, Section
from apps.attendance.models import AttendanceRecord
from apps.finance.models import Invoice


def list_sections(school_id):
    sections = Section.objects.filter(school_id=school_id).select_related("school_class")
    return [{"id": s.id, "name": f"{s.school_class.name}-{s.name}"} for s in sections]


def attendance_summary(school_id, section_id=None, below_percent=None):
    sections = Section.objects.filter(school_id=school_id).select_related("school_class")
    if section_id is not None:
        sections = sections.filter(id=section_id)

    # A record only counts if the student was actively enrolled in that same
    # section — checked with a correlated Exists rather than a `student_id__in`
    # join, so a student with more than one active enrollment row can't cause
    # a record to be double-counted.
    active_enrollment = Enrollment.objects.filter(
        student_id=OuterRef("student_id"), section_id=OuterRef("section_id"), status=Enrollment.Status.ACTIVE
    )
    counted_records = AttendanceRecord.objects.filter(section__school_id=school_id).filter(
        Exists(active_enrollment)
    )
    if section_id is not None:
        counted_records = counted_records.filter(section_id=section_id)

    counts_by_section = {
        row["section_id"]: row
        for row in counted_records.values("section_id").annotate(
            total=Count("id"), present=Count("id", filter=Q(status=AttendanceRecord.Status.PRESENT))
        )
    }

    rows = []
    for section in sections:
        counts = counts_by_section.get(section.id, {"total": 0, "present": 0})
        total, present = counts["total"], counts["present"]
        percent = round(present / total * 100, 1) if total else None

        if below_percent is not None and (percent is None or percent >= below_percent):
            continue

        rows.append(
            {
                "section": f"{section.school_class.name}-{section.name}",
                "days_recorded": total,
                "present_days": present,
                "attendance_percent": percent,
            }
        )
    return rows


def fee_arrears(school_id, min_outstanding=None):
    invoices = (
        Invoice.objects.filter(school_id=school_id)
        .exclude(status=Invoice.Status.PAID)
        .select_related("student__user", "fee_structure")
    )

    threshold = Decimal(str(min_outstanding)) if min_outstanding is not None else None

    rows = []
    for invoice in invoices:
        outstanding = invoice.amount_due - invoice.amount_paid
        if threshold is not None and outstanding < threshold:
            continue
        rows.append(
            {
                "student": f"{invoice.student.user.first_name} {invoice.student.user.last_name}",
                "fee": invoice.fee_structure.name,
                "amount_due": float(invoice.amount_due),
                "amount_paid": float(invoice.amount_paid),
                "outstanding": float(outstanding),
                "due_date": invoice.due_date.isoformat(),
            }
        )
    rows.sort(key=lambda row: row["outstanding"], reverse=True)
    return rows
