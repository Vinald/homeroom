import getpass
from pathlib import Path

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.website.models import SiteSettings


class Command(BaseCommand):
    """
    Interactive, one-time setup for a brand-new client deployment: sets the
    school's branding (website.SiteSettings) and creates its first
    school_admin user.

    Safe to re-run: it updates the existing SiteSettings singleton rather
    than duplicating it, and warns before creating another admin if one
    already exists.
    """

    help = "Interactively configure a new school deployment: branding + first school_admin user."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Homeroom — new deployment setup"))

        self._setup_site_settings()
        self._setup_school_admin()

        self.stdout.write(self.style.SUCCESS("\nSetup complete."))

    # -- site settings / branding -----------------------------------------

    def _setup_site_settings(self):
        settings_obj = SiteSettings.get_solo()

        self.stdout.write("\nSchool details (press Enter to skip/keep current):")

        name = self._prompt_text("School name", default=settings_obj.name)
        tagline = self._prompt_text("Tagline (optional)", default=settings_obj.tagline)
        primary = self._prompt_color("Theme primary color (optional, e.g. #8B1A1A)", default=settings_obj.theme_primary_color)
        secondary = self._prompt_color("Theme secondary color (optional, e.g. #C8922A)", default=settings_obj.theme_secondary_color)
        contact_email = self._prompt_text("Contact email (optional)", default=settings_obj.contact_email)
        contact_phone = self._prompt_text("Contact phone (optional)", default=settings_obj.contact_phone)
        address = self._prompt_text("Address (optional)", default=settings_obj.address)
        logo_path = self._prompt_text("Path to a logo image file (optional)", default="")

        settings_obj.name = name
        settings_obj.tagline = tagline
        settings_obj.theme_primary_color = primary
        settings_obj.theme_secondary_color = secondary
        settings_obj.contact_email = contact_email
        settings_obj.contact_phone = contact_phone
        settings_obj.address = address

        if logo_path:
            path = Path(logo_path).expanduser()
            if path.is_file():
                settings_obj.logo.save(path.name, ContentFile(path.read_bytes()), save=False)
            else:
                self.stdout.write(self.style.WARNING(f"  '{logo_path}' is not a file — skipping logo."))

        settings_obj.save()
        self.stdout.write(self.style.SUCCESS(f"  Saved site settings for '{name or 'the school'}'."))

    def _prompt_text(self, label, default=""):
        suffix = f" [{default}]" if default else ""
        value = input(f"{label}{suffix}: ").strip()
        return value or default

    def _prompt_color(self, label, default=""):
        while True:
            value = self._prompt_text(label, default=default)
            if not value:
                return ""
            if len(value) <= 7 and value.startswith("#"):
                return value
            self.stdout.write(self.style.WARNING("  Expected a hex color like #8B1A1A (max 7 characters). Try again or leave blank."))

    # -- first school_admin -------------------------------------------------

    def _setup_school_admin(self):
        self.stdout.write("\nFirst school admin account:")

        existing_admin_count = User.objects.filter(role=User.Role.SCHOOL_ADMIN).count()
        if existing_admin_count:
            self.stdout.write(
                self.style.WARNING(
                    f"  {existing_admin_count} school_admin user(s) already exist. This command is "
                    "meant to run once per deployment."
                )
            )
            proceed = input("  Create another school_admin anyway? [y/N]: ").strip().lower()
            if proceed != "y":
                self.stdout.write("  Skipping admin creation.")
                return

        email = self._prompt_email()
        first_name = self._prompt_text("First name (optional)")
        last_name = self._prompt_text("Last name (optional)")
        password = self._prompt_password()

        with transaction.atomic():
            user = User.objects.create_user(
                email=email,
                password=password,
                role=User.Role.SCHOOL_ADMIN,
                first_name=first_name,
                last_name=last_name,
                is_staff=True,
            )

        self.stdout.write(self.style.SUCCESS(f"  Created school_admin: {user.email}"))

    def _prompt_email(self):
        while True:
            email = input("  Email: ").strip()
            if not email:
                self.stdout.write(self.style.WARNING("  Email is required."))
                continue
            if User.objects.filter(email__iexact=email).exists():
                self.stdout.write(self.style.WARNING(f"  A user with email '{email}' already exists. Try another."))
                continue
            return email

    def _prompt_password(self):
        while True:
            password = getpass.getpass("  Password: ")
            confirm = getpass.getpass("  Confirm password: ")
            if password != confirm:
                self.stdout.write(self.style.WARNING("  Passwords do not match. Try again."))
                continue
            try:
                validate_password(password)
            except ValidationError as exc:
                for error in exc.messages:
                    self.stdout.write(self.style.WARNING(f"  {error}"))
                continue
            return password
