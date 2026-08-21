import datetime
import io

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image

from apps.academics.models import AcademicYear, ClassSubjectTeacher, Enrollment, SchoolClass, Section, Subject
from apps.accounts.models import ParentProfile, StudentProfile, TeacherProfile, User
from apps.billing.models import Plan, Subscription
from apps.tenants.models import School
from apps.website.models import Announcement, HeroSlide, MediaItem, Page, SiteSettings, StaffMember

DEMO_PASSWORD = "password123"
DEMO_SUBJECTS = [("MATH", "Mathematics"), ("ENG", "English")]

DEMO_PAGES = [
    ("about", "About Us", "{name} has served this community since 1990."),
    ("admissions", "Admissions", "Applications open in August. Contact us to schedule a campus tour."),
]
DEMO_ANNOUNCEMENTS = [
    ("Sports Day", "Annual sports day is next Friday."),
    ("School reopens Sept 1", "Welcome back!"),
]
DEMO_HERO_SLIDES = [
    ("Welcome to {name}", "Excellence in education since 1990.", "#8B1A1A"),
    ("Nurturing Every Learner", "Small class sizes, dedicated teachers.", "#1A1A8B"),
    ("A Community of Learners", "Academics, arts, and athletics for every student.", "#1A6B1A"),
    ("Join Us Today", "Enrollment is open for the new academic year.", "#6B4E1A"),
]
DEMO_STAFF = [
    ("Principal", "#8B1A1A"),
    ("Vice Principal", "#1A1A8B"),
    ("Head of Academics", "#1A6B1A"),
    ("Head Teacher — Primary", "#6B4E1A"),
    ("Sports Director", "#4E1A6B"),
    ("School Counselor", "#1A6B6B"),
]
DEMO_STAFF_NAMES = ["Alex Morgan", "Jordan Lee", "Taylor Brooks", "Casey Rivera", "Morgan Kim", "Riley Chen"]
DEMO_GALLERY = [
    ("Sports Day", "events", "#8B1A1A"),
    ("Science Fair", "academics", "#1A1A8B"),
    ("Graduation Ceremony", "events", "#1A6B1A"),
    ("Library", "campus", "#6B4E1A"),
    ("Campus Grounds", "campus", "#4E1A6B"),
    ("Art Exhibition", "academics", "#1A6B6B"),
]


def _placeholder_image(hex_color, size=(800, 500)):
    color = tuple(int(hex_color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    buffer = io.BytesIO()
    Image.new("RGB", size, color=color).save(buffer, format="JPEG")
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = "Seed demo data (schools, users of every role, a class/section/subjects/enrollments) for local development."

    def handle(self, *args, **options):
        platform_admin, created = User.objects.get_or_create(
            email="admin@example.com",
            defaults={"role": User.Role.PLATFORM_ADMIN, "is_staff": True, "is_superuser": True},
        )
        if created:
            platform_admin.set_password(DEMO_PASSWORD)
            platform_admin.save()
        self._log(created, "platform admin", platform_admin.email)

        self._seed_school(
            name="Greenwood High School",
            subdomain="greenwood",
            teacher_count=2,
            student_count=3,
            plan_slug="growth",
        )
        self._seed_school(
            name="Riverside Academy",
            subdomain="riverside",
            teacher_count=1,
            student_count=2,
            plan_slug="starter",
        )

        self.stdout.write(self.style.SUCCESS(f"\nDone. Demo password for every seeded account: {DEMO_PASSWORD}"))

    def _seed_school(self, *, name, subdomain, teacher_count, student_count, plan_slug):
        school, created = School.objects.get_or_create(
            subdomain=subdomain, defaults={"name": name}
        )
        self._log(created, "school", school.name)

        plan = Plan.objects.get(slug=plan_slug)
        subscription, created = Subscription.objects.get_or_create(
            school=school, defaults={"plan": plan, "status": Subscription.Status.ACTIVE}
        )
        self._log(created, "subscription", f"{school.name} -> {plan.name}")

        admin_email = f"admin@{subdomain}.edu"
        school_admin, created = User.objects.get_or_create(
            email=admin_email,
            defaults={"role": User.Role.SCHOOL_ADMIN, "school": school, "first_name": "Sam", "last_name": "Admin"},
        )
        if created:
            school_admin.set_password(DEMO_PASSWORD)
            school_admin.save()
        self._log(created, "school admin", school_admin.email)

        students = []
        for i in range(1, student_count + 1):
            email = f"student{i}@{subdomain}.edu"
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "role": User.Role.STUDENT,
                    "school": school,
                    "first_name": f"Student{i}",
                    "last_name": "Demo",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
                StudentProfile.objects.create(
                    user=user,
                    school=school,
                    admission_no=f"{subdomain.upper()}-{i:04d}",
                )
            self._log(created, "student", user.email)
            students.append(user)

        teachers = []
        for i in range(1, teacher_count + 1):
            email = f"teacher{i}@{subdomain}.edu"
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "role": User.Role.TEACHER,
                    "school": school,
                    "first_name": f"Teacher{i}",
                    "last_name": "Demo",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
                TeacherProfile.objects.create(user=user, school=school)
            self._log(created, "teacher", user.email)
            teachers.append(user)

        parent_email = f"parent1@{subdomain}.edu"
        parent_user, created = User.objects.get_or_create(
            email=parent_email,
            defaults={
                "role": User.Role.PARENT,
                "school": school,
                "first_name": "Parent",
                "last_name": "Demo",
            },
        )
        if created:
            parent_user.set_password(DEMO_PASSWORD)
            parent_user.save()
            parent_profile = ParentProfile.objects.create(user=parent_user, school=school)
            for student_user in students:
                parent_profile.children.add(student_user.student_profile)
        self._log(created, "parent", parent_user.email)

        self._seed_academics(school=school, students=students, teachers=teachers)
        self._seed_website(school=school)

    def _seed_academics(self, *, school, students, teachers):
        today = datetime.date.today()
        academic_year, created = AcademicYear.objects.get_or_create(
            school=school,
            name=f"{today.year}/{today.year + 1}",
            defaults={
                "start_date": today,
                "end_date": today.replace(year=today.year + 1),
                "is_current": True,
            },
        )
        self._log(created, "academic year", academic_year.name)

        school_class, created = SchoolClass.objects.get_or_create(
            school=school, academic_year=academic_year, name="Grade 9"
        )
        self._log(created, "class", school_class.name)

        section, created = Section.objects.get_or_create(
            school=school, school_class=school_class, name="A"
        )
        self._log(created, "section", str(section))

        subjects = []
        for code, subject_name in DEMO_SUBJECTS:
            subject, created = Subject.objects.get_or_create(
                school=school, code=code, defaults={"name": subject_name}
            )
            self._log(created, "subject", subject.code)
            subjects.append(subject)

        if teachers:
            homeroom_teacher = teachers[0].teacher_profile
            if section.homeroom_teacher_id is None:
                section.homeroom_teacher = homeroom_teacher
                section.save()
                self.stdout.write(self.style.SUCCESS(f"  set homeroom teacher: {homeroom_teacher}"))

            for i, subject in enumerate(subjects):
                teacher_profile = teachers[i % len(teachers)].teacher_profile
                assignment, created = ClassSubjectTeacher.objects.get_or_create(
                    school=school, section=section, subject=subject,
                    defaults={"teacher": teacher_profile},
                )
                self._log(created, "subject-teacher assignment", f"{subject.code} -> {teacher_profile}")

        for student_user in students:
            enrollment, created = Enrollment.objects.get_or_create(
                school=school,
                student=student_user.student_profile,
                academic_year=academic_year,
                defaults={"section": section},
            )
            self._log(created, "enrollment", f"{student_user.email} -> {section}")

    def _seed_website(self, *, school):
        if not school.theme_primary_color and not school.theme_secondary_color:
            school.theme_primary_color = "#8B1A1A"
            school.theme_secondary_color = "#C8922A"
            school.save(update_fields=["theme_primary_color", "theme_secondary_color"])
            self.stdout.write(self.style.SUCCESS(f"  set brand colors: {school.name}"))

        settings_obj, created = SiteSettings.objects.get_or_create(
            school=school,
            defaults={
                "tagline": "Excellence in education since 1990",
                "contact_email": f"info@{school.subdomain}.edu",
                "address": "123 Main St",
                "social_links": {"facebook": f"https://facebook.com/{school.subdomain}"},
            },
        )
        self._log(created, "site settings", school.name)

        for slug, title, body_template in DEMO_PAGES:
            page, created = Page.objects.get_or_create(
                school=school,
                slug=slug,
                defaults={
                    "title": title,
                    "content": body_template.format(name=school.name),
                    "is_published": True,
                },
            )
            self._log(created, "page", f"{school.name} -> {page.title}")

        for title, body in DEMO_ANNOUNCEMENTS:
            announcement, created = Announcement.objects.get_or_create(
                school=school,
                title=title,
                defaults={"body": body, "is_published": True, "published_at": timezone.now()},
            )
            self._log(created, "announcement", f"{school.name} -> {announcement.title}")

        for order, (title_template, description, color) in enumerate(DEMO_HERO_SLIDES, start=1):
            title = title_template.format(name=school.name)
            slide, created = HeroSlide.objects.get_or_create(
                school=school,
                title=title,
                defaults={"description": description, "order": order, "is_published": True},
            )
            if created:
                slide.image.save(f"hero-{school.subdomain}-{order}.jpg", _placeholder_image(color), save=True)
            self._log(created, "hero slide", f"{school.name} -> {title}")

        for order, ((title, color), name) in enumerate(zip(DEMO_STAFF, DEMO_STAFF_NAMES), start=1):
            member, created = StaffMember.objects.get_or_create(
                school=school,
                name=name,
                defaults={"title": title, "order": order, "is_published": True},
            )
            if created:
                member.photo.save(f"staff-{school.subdomain}-{order}.jpg", _placeholder_image(color), save=True)
            self._log(created, "staff member", f"{school.name} -> {name} ({title})")

        for caption, category, color in DEMO_GALLERY:
            item, created = MediaItem.objects.get_or_create(
                school=school,
                caption=caption,
                defaults={"gallery_category": category, "is_published": True},
            )
            if created:
                item.image.save(f"media-{school.subdomain}-{caption.lower().replace(' ', '-')}.jpg", _placeholder_image(color), save=True)
            self._log(created, "gallery image", f"{school.name} -> {caption}")

    def _log(self, created, kind, identifier):
        if created:
            self.stdout.write(self.style.SUCCESS(f"  created {kind}: {identifier}"))
        else:
            self.stdout.write(f"  {kind} already exists: {identifier}")
