import datetime
import io
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image

from apps.academics.models import AcademicYear, ClassSubjectTeacher, Enrollment, SchoolClass, Section, Subject
from apps.accounts.models import ParentProfile, StudentProfile, TeacherProfile, User
from apps.website.models import Announcement, HeroSlide, MediaItem, Page, SiteSettings, StaffMember

DEMO_PASSWORD = "password123"
DEMO_SUBJECTS = [("MATH", "Mathematics"), ("ENG", "English")]

SCHOOL_NAME = "Aquila International School"
SCHOOL_SLUG = "aquila"
TEACHER_COUNT = 2
STUDENT_COUNT = 3

# Real content pulled from the aquila reference project (the user's own earlier, single-school
# site) — actual copy and photos, not generated placeholders. See seed_assets/aquila/ for images.
AQUILA_TAGLINE = "Growing Together, Achieving More"
AQUILA_CONTACT_EMAIL = "info@aquilainternational.sc.ug"
AQUILA_CONTACT_PHONE = "+256 393 247 828"
AQUILA_ADDRESS = "Bombo Road, Plot 422, Block 10, Wakiso"
AQUILA_THEME_PRIMARY = "#8B1A1A"
AQUILA_THEME_SECONDARY = "#C8922A"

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
    help = "Seed demo data (one school's worth: admin, teachers, students, a class/section/subjects/enrollments, and website content) for local development."

    def handle(self, *args, **options):
        school_admin, created = User.objects.get_or_create(
            email=f"admin@{SCHOOL_SLUG}.edu",
            defaults={"role": User.Role.SCHOOL_ADMIN, "first_name": "Sam", "last_name": "Admin"},
        )
        if created:
            school_admin.set_password(DEMO_PASSWORD)
            school_admin.save()
        self._log(created, "school admin", school_admin.email)

        students = []
        for i in range(1, STUDENT_COUNT + 1):
            email = f"student{i}@{SCHOOL_SLUG}.edu"
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "role": User.Role.STUDENT,
                    "first_name": f"Student{i}",
                    "last_name": "Demo",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
                StudentProfile.objects.create(
                    user=user,
                    admission_no=f"{SCHOOL_SLUG.upper()}-{i:04d}",
                )
            self._log(created, "student", user.email)
            students.append(user)

        teachers = []
        for i in range(1, TEACHER_COUNT + 1):
            email = f"teacher{i}@{SCHOOL_SLUG}.edu"
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "role": User.Role.TEACHER,
                    "first_name": f"Teacher{i}",
                    "last_name": "Demo",
                },
            )
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
                TeacherProfile.objects.create(user=user)
            self._log(created, "teacher", user.email)
            teachers.append(user)

        parent_email = f"parent1@{SCHOOL_SLUG}.edu"
        parent_user, created = User.objects.get_or_create(
            email=parent_email,
            defaults={
                "role": User.Role.PARENT,
                "first_name": "Parent",
                "last_name": "Demo",
            },
        )
        if created:
            parent_user.set_password(DEMO_PASSWORD)
            parent_user.save()
            parent_profile = ParentProfile.objects.create(user=parent_user)
            for student_user in students:
                parent_profile.children.add(student_user.student_profile)
        self._log(created, "parent", parent_user.email)

        self._seed_academics(students=students, teachers=teachers)
        self._seed_website()

        self.stdout.write(self.style.SUCCESS(f"\nDone. Demo password for every seeded account: {DEMO_PASSWORD}"))

    def _seed_academics(self, *, students, teachers):
        today = datetime.date.today()
        academic_year, created = AcademicYear.objects.get_or_create(
            name=f"{today.year}/{today.year + 1}",
            defaults={
                "start_date": today,
                "end_date": today.replace(year=today.year + 1),
                "is_current": True,
            },
        )
        self._log(created, "academic year", academic_year.name)

        school_class, created = SchoolClass.objects.get_or_create(
            academic_year=academic_year, name="Grade 9"
        )
        self._log(created, "class", school_class.name)

        section, created = Section.objects.get_or_create(school_class=school_class, name="A")
        self._log(created, "section", str(section))

        subjects = []
        for code, subject_name in DEMO_SUBJECTS:
            subject, created = Subject.objects.get_or_create(code=code, defaults={"name": subject_name})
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
                    section=section, subject=subject,
                    defaults={"teacher": teacher_profile},
                )
                self._log(created, "subject-teacher assignment", f"{subject.code} -> {teacher_profile}")

        for student_user in students:
            enrollment, created = Enrollment.objects.get_or_create(
                student=student_user.student_profile,
                academic_year=academic_year,
                defaults={"section": section},
            )
            self._log(created, "enrollment", f"{student_user.email} -> {section}")

    def _seed_website(self):
        settings_obj = SiteSettings.get_solo()
        if not settings_obj.name:
            settings_obj.name = SCHOOL_NAME
            settings_obj.theme_primary_color = AQUILA_THEME_PRIMARY
            settings_obj.theme_secondary_color = AQUILA_THEME_SECONDARY
            settings_obj.tagline = AQUILA_TAGLINE
            settings_obj.contact_email = AQUILA_CONTACT_EMAIL
            settings_obj.contact_phone = AQUILA_CONTACT_PHONE
            settings_obj.address = AQUILA_ADDRESS
            settings_obj.social_links = {}
            settings_obj.save()
            self.stdout.write(self.style.SUCCESS(f"  set site settings: {SCHOOL_NAME}"))
        else:
            self.stdout.write("  site settings already set")

        for slug, title, body_template in AQUILA_PAGES:
            page, created = Page.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "content": body_template.format(name=SCHOOL_NAME),
                    "is_published": True,
                },
            )
            self._log(created, "page", f"{SCHOOL_NAME} -> {page.title}")

        for title, body in AQUILA_ANNOUNCEMENTS:
            announcement, created = Announcement.objects.get_or_create(
                title=title,
                defaults={"body": body, "is_published": True, "published_at": timezone.now()},
            )
            self._log(created, "announcement", f"{SCHOOL_NAME} -> {announcement.title}")

        for order, (title_template, description, image_source) in enumerate(AQUILA_HERO_SLIDES, start=1):
            title = title_template.format(name=SCHOOL_NAME)
            slide, created = HeroSlide.objects.get_or_create(
                title=title,
                defaults={"description": description, "order": order, "is_published": True},
            )
            if created:
                slide.image.save(f"hero-{SCHOOL_SLUG}-{order}.jpg", _image_source(image_source), save=True)
            self._log(created, "hero slide", f"{SCHOOL_NAME} -> {title}")

        for order, (name, title, image_source) in enumerate(AQUILA_STAFF, start=1):
            member, created = StaffMember.objects.get_or_create(
                name=name,
                defaults={"title": title, "order": order, "is_published": True},
            )
            if created:
                member.photo.save(
                    f"staff-{SCHOOL_SLUG}-{order}.jpg", _image_source(image_source, size=(300, 300)), save=True
                )
            self._log(created, "staff member", f"{SCHOOL_NAME} -> {name} ({title})")

        for caption, category, image_source in AQUILA_GALLERY:
            item, created = MediaItem.objects.get_or_create(
                caption=caption,
                defaults={"gallery_category": category, "is_published": True},
            )
            if created:
                item.image.save(
                    f"media-{SCHOOL_SLUG}-{caption.lower().replace(' ', '-')}.jpg",
                    _image_source(image_source, size=(600, 450)),
                    save=True,
                )
            self._log(created, "gallery image", f"{SCHOOL_NAME} -> {caption}")

    def _log(self, created, kind, identifier):
        if created:
            self.stdout.write(self.style.SUCCESS(f"  created {kind}: {identifier}"))
        else:
            self.stdout.write(f"  {kind} already exists: {identifier}")
