import datetime
import io
from pathlib import Path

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

# Real content pulled from the aquila reference project (the user's own earlier, single-school
# site) — actual copy and photos, not generated placeholders. See seed_assets/aquila/ for images.
AQUILA_TAGLINE = "Growing Together, Achieving More"
AQUILA_CONTACT_EMAIL = "info@aquilainternational.sc.ug"
AQUILA_CONTACT_PHONE = "+256 393 247 828"
AQUILA_ADDRESS = "Bombo Road, Plot 422, Block 10, Wakiso"

AQUILA_PAGES = [
    (
        "about",
        "About Us",
        "Aquila International School is being built from the ground up as a nursery and primary "
        "school, founded by educators committed to giving young learners a strong, joyful start. "
        "We're preparing to welcome our first students in late 2026 / early 2027.\n\n"
        "Our campus, curriculum, and founding staff are being put in place now. We're designing "
        "every classroom, play area, and learning space around how young children actually learn "
        "— through play, discovery, literacy, numeracy, and strong foundational values.\n\n"
        "Admissions are open now for our founding class. Enrolling early secures your child a "
        "place in our first cohort of Aquila International School.\n\n"
        "At Aquila International School, we believe in fostering not just academic achievement, "
        "but the holistic development of each student, from their very first day with us.\n\n"
        "Welcome to a place where futures are shaped.",
    ),
    (
        "leadership",
        "Word From the Head Teacher",
        "\"Our theme this year is 'Growing Together, Achieving More'. When we invest in each "
        "other, we all rise.\"\n\n"
        "Dear parents and prospective families — welcome to Aquila International School as we "
        "prepare to open our doors.\n\n"
        "We're building this school from the ground up, with the dedication of our founding staff "
        "and the support of our community, so that from day one, every learner is nurtured to "
        "their fullest potential.\n\n"
        "Excellence is not an accident — it is the result of consistent effort, high expectations, "
        "and a culture of learning. I invite every member of our founding school family to embrace "
        "that culture wholeheartedly.\n\n"
        "Together, we will achieve more. Knowledge is Power!\n\n"
        "— Alice Johnson (PhD), Head Teacher, Aquila International School",
    ),
    (
        "admissions",
        "Admissions",
        "Aquila International School welcomes children of all faiths and backgrounds. We are a "
        "new co-educational Nursery and Primary school, opening in late 2026 / early 2027 and "
        "committed to nurturing the holistic development of every child who joins our founding "
        "classes.\n\n"
        "Academic Programmes\n"
        "- Nursery (Baby Class – Top Class): entry age 2-5, play-based early learning\n"
        "- Primary (Primary 1 – Primary 7): entry age 6-12, National Primary Curriculum\n\n"
        "Learning Areas\n"
        "Our curriculum covers 10 core learning areas: Literacy & English, Numeracy & "
        "Mathematics, Science, Social Studies, Religious Education, Physical Education, Art & "
        "Craft, Music & Dance, Local Language, Reading & Phonics.\n\n"
        "Application Requirements\n"
        "- Completed application form (available at the school office)\n"
        "- Two recent passport-size photographs of the child\n"
        "- Birth certificate or age declaration\n"
        "- Immunisation / health record\n"
        "- Copy of National ID or passport (for parent or guardian)\n"
        "- Report from previous school, if applicable\n\n"
        "\"At Aquila, we don't just educate minds — we shape lives.\"",
    ),
]
AQUILA_ANNOUNCEMENTS = [
    (
        "Admissions Now Open for Our Founding Class",
        "Applications are open for Nursery and Primary places for our first intake in late 2026 / "
        "early 2027. Book a tour or start your application today.",
    ),
    (
        "Campus Construction Update",
        "Classroom blocks and the outdoor learning area are taking shape. See the latest progress "
        "in our gallery.",
    ),
    (
        "Open House & Information Session",
        "Meet our founding leadership team, tour the site plans, and learn about our curriculum at "
        "our upcoming open house.",
    ),
]
AQUILA_HERO_SLIDES = [
    (
        "Excellence in Education",
        "Join us on a journey of continuous learning, where our dedicated educators inspire "
        "students to become lifelong achievers.",
        "hero-1-excellence.jpg",
    ),
    (
        "Unlocking the Power of Knowledge",
        "Our commitment to delivering high-quality education is evident in every lesson, sparking "
        "curiosity and paving the way for academic success.",
        "hero-2-knowledge.jpg",
    ),
    (
        "A New Beginning",
        "Opening late 2026 / early 2027 — join our founding class and be part of Aquila from day "
        "one.",
        "hero-3-new-beginning.jpg",
    ),
    (
        "Growing Together, Achieving More",
        "Our annual theme — when we invest in each other, we all rise. Arise and Shine.",
        "hero-4-growing-together.jpg",
    ),
]
AQUILA_STAFF = [
    ("Alice Johnson", "Head Teacher", "staff-alice-johnson.jpg"),
    ("Brian Okello", "Deputy Head, Academics", "staff-brian-okello.jpg"),
    ("Clara Namukasa", "Deputy Head, Finance & Admin", "staff-clara-namukasa.jpg"),
    ("David Ssemakula", "Head of Nursery", "staff-david-ssemakula.jpg"),
    ("Eva Nakato", "Head of Primary", "staff-eva-nakato.jpg"),
    ("Frank Muwonge", "Welfare & ICT Coordinator", "staff-frank-muwonge.jpg"),
    ("Grace Atim", "School Counsellor", "staff-grace-atim.jpg"),
]
AQUILA_GALLERY = [
    ("Classroom learning", "academics", "hero-2-knowledge.jpg"),
    ("Outdoor play", "campus", "hero-3-new-beginning.jpg"),
    ("Reading corner", "academics", "gallery-1-reading-corner.jpg"),
    ("Arts & crafts", "academics", "hero-4-growing-together.jpg"),
    ("Playground equipment", "campus", "gallery-2-playground.jpg"),
    ("Learning together", "academics", "hero-1-excellence.jpg"),
]

SEED_ASSETS_DIR = Path(__file__).resolve().parent / "seed_assets"


def _placeholder_image(hex_color, size=(800, 500)):
    color = tuple(int(hex_color.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    buffer = io.BytesIO()
    Image.new("RGB", size, color=color).save(buffer, format="JPEG")
    return ContentFile(buffer.getvalue())


def _load_asset_image(relative_path):
    return ContentFile((SEED_ASSETS_DIR / relative_path).read_bytes())


def _image_source(value, size=(800, 500)):
    """`value` is either a "#rrggbb" placeholder color or a seed_assets/ filename."""
    if value.startswith("#"):
        return _placeholder_image(value, size)
    return _load_asset_image(f"aquila/{value}")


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
            name="Aquila International School",
            subdomain="aquila",
            teacher_count=2,
            student_count=3,
            plan_slug="enterprise",
            theme_primary_color="#8B1A1A",
            theme_secondary_color="#C8922A",
            tagline=AQUILA_TAGLINE,
            contact_email=AQUILA_CONTACT_EMAIL,
            contact_phone=AQUILA_CONTACT_PHONE,
            address=AQUILA_ADDRESS,
            social_links={},
            pages=AQUILA_PAGES,
            announcements=AQUILA_ANNOUNCEMENTS,
            hero_slides=AQUILA_HERO_SLIDES,
            staff=AQUILA_STAFF,
            gallery=AQUILA_GALLERY,
        )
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

    def _seed_school(
        self,
        *,
        name,
        subdomain,
        teacher_count,
        student_count,
        plan_slug,
        theme_primary_color=None,
        theme_secondary_color=None,
        tagline=None,
        contact_email=None,
        contact_phone=None,
        address=None,
        social_links=None,
        pages=None,
        announcements=None,
        hero_slides=None,
        staff=None,
        gallery=None,
    ):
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
        self._seed_website(
            school=school,
            theme_primary_color=theme_primary_color,
            theme_secondary_color=theme_secondary_color,
            tagline=tagline,
            contact_email=contact_email,
            contact_phone=contact_phone,
            address=address,
            social_links=social_links,
            pages=pages,
            announcements=announcements,
            hero_slides=hero_slides,
            staff=staff,
            gallery=gallery,
        )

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

    def _seed_website(
        self,
        *,
        school,
        theme_primary_color=None,
        theme_secondary_color=None,
        tagline=None,
        contact_email=None,
        contact_phone=None,
        address=None,
        social_links=None,
        pages=None,
        announcements=None,
        hero_slides=None,
        staff=None,
        gallery=None,
    ):
        if not school.theme_primary_color and not school.theme_secondary_color:
            school.theme_primary_color = theme_primary_color or "#8B1A1A"
            school.theme_secondary_color = theme_secondary_color or "#C8922A"
            school.save(update_fields=["theme_primary_color", "theme_secondary_color"])
            self.stdout.write(self.style.SUCCESS(f"  set brand colors: {school.name}"))

        settings_obj, created = SiteSettings.objects.get_or_create(
            school=school,
            defaults={
                "tagline": tagline or "Excellence in education since 1990",
                "contact_email": contact_email or f"info@{school.subdomain}.edu",
                "contact_phone": contact_phone or "",
                "address": address or "123 Main St",
                "social_links": (
                    social_links
                    if social_links is not None
                    else {"facebook": f"https://facebook.com/{school.subdomain}"}
                ),
            },
        )
        self._log(created, "site settings", school.name)

        for slug, title, body_template in pages or DEMO_PAGES:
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

        for title, body in announcements or DEMO_ANNOUNCEMENTS:
            announcement, created = Announcement.objects.get_or_create(
                school=school,
                title=title,
                defaults={"body": body, "is_published": True, "published_at": timezone.now()},
            )
            self._log(created, "announcement", f"{school.name} -> {announcement.title}")

        for order, (title_template, description, image_source) in enumerate(
            hero_slides or DEMO_HERO_SLIDES, start=1
        ):
            title = title_template.format(name=school.name)
            slide, created = HeroSlide.objects.get_or_create(
                school=school,
                title=title,
                defaults={"description": description, "order": order, "is_published": True},
            )
            if created:
                slide.image.save(f"hero-{school.subdomain}-{order}.jpg", _image_source(image_source), save=True)
            self._log(created, "hero slide", f"{school.name} -> {title}")

        for order, (name, title, image_source) in enumerate(staff or self._default_staff(), start=1):
            member, created = StaffMember.objects.get_or_create(
                school=school,
                name=name,
                defaults={"title": title, "order": order, "is_published": True},
            )
            if created:
                member.photo.save(
                    f"staff-{school.subdomain}-{order}.jpg", _image_source(image_source, size=(300, 300)), save=True
                )
            self._log(created, "staff member", f"{school.name} -> {name} ({title})")

        for caption, category, image_source in gallery or DEMO_GALLERY:
            item, created = MediaItem.objects.get_or_create(
                school=school,
                caption=caption,
                defaults={"gallery_category": category, "is_published": True},
            )
            if created:
                item.image.save(
                    f"media-{school.subdomain}-{caption.lower().replace(' ', '-')}.jpg",
                    _image_source(image_source, size=(600, 450)),
                    save=True,
                )
            self._log(created, "gallery image", f"{school.name} -> {caption}")

    def _default_staff(self):
        return [(name, title, color) for (title, color), name in zip(DEMO_STAFF, DEMO_STAFF_NAMES)]

    def _log(self, created, kind, identifier):
        if created:
            self.stdout.write(self.style.SUCCESS(f"  created {kind}: {identifier}"))
        else:
            self.stdout.write(f"  {kind} already exists: {identifier}")
