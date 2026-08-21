from django.conf import settings
from django.core.mail import send_mail


def _parent_emails(student):
    return list(student.parents.values_list("user__email", flat=True))


def notify_absence(record):
    """Email every linked parent when a student is marked absent."""
    if record.status != record.Status.ABSENT:
        return
    student = record.student
    parent_emails = _parent_emails(student)
    if not parent_emails:
        return

    name = f"{student.user.first_name} {student.user.last_name}"
    subject = f"{name} was marked absent on {record.date}"
    message = f"{name} was marked absent on {record.date}."
    if record.remarks:
        message += f"\n\nRemarks: {record.remarks}"
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, parent_emails, fail_silently=True)


def notify_fee_due(invoice):
    """Email every linked parent that an invoice is due/overdue."""
    student = invoice.student
    parent_emails = _parent_emails(student)
    if not parent_emails:
        return

    name = f"{student.user.first_name} {student.user.last_name}"
    outstanding = invoice.amount_due - invoice.amount_paid
    subject = f"Fee due for {name}: {invoice.fee_structure.name}"
    message = (
        f"An invoice for {name} is due on {invoice.due_date}.\n\n"
        f"Fee: {invoice.fee_structure.name}\n"
        f"Amount due: {invoice.amount_due}\n"
        f"Amount paid so far: {invoice.amount_paid}\n"
        f"Outstanding: {outstanding}"
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, parent_emails, fail_silently=True)
