from django.conf import settings
from django.core.mail import send_mail


def _parent_emails(student):
    return list(student.parents.values_list("user__email", flat=True))


def notify_absence(record) -> bool:
    """Email every linked parent when a student is marked absent. Returns whether an email was sent."""
    if record.status != record.Status.ABSENT:
        return False
    student = record.student
    parent_emails = _parent_emails(student)
    if not parent_emails:
        return False

    name = f"{student.user.first_name} {student.user.last_name}"
    subject = f"{name} was marked absent on {record.date}"
    message = f"{name} was marked absent on {record.date}."
    if record.remarks:
        message += f"\n\nRemarks: {record.remarks}"
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, parent_emails, fail_silently=True)
    return True


def notify_contact_message(contact_message) -> bool:
    """Email the school's contact address about a public website contact-form submission."""
    from apps.website.models import SiteSettings

    site_settings = SiteSettings.get_solo()
    to_email = site_settings.contact_email
    if not to_email:
        return False

    subject = contact_message.subject.strip() or f"New message from {contact_message.name}"
    body = (
        f"From: {contact_message.name} <{contact_message.email}>\n\n"
        f"{contact_message.message}"
    )
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [to_email], fail_silently=True)
    return True


def notify_fee_due(invoice) -> bool:
    """Email every linked parent that an invoice is due/overdue. Returns whether an email was sent."""
    student = invoice.student
    parent_emails = _parent_emails(student)
    if not parent_emails:
        return False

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
    return True


def notify_password_reset(user, reset_url) -> bool:
    """Email a password reset link. Returns whether an email was sent."""
    name = user.first_name or user.email
    subject = "Reset your Homeroom password"
    message = (
        f"Hi {name},\n\n"
        "Someone asked to reset the password for your Homeroom account. If that was you, "
        f"open this link to choose a new password:\n\n{reset_url}\n\n"
        "The link works once and expires in 24 hours. If you didn't ask for this, you can "
        "ignore this email; your password won't change."
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
    return True

