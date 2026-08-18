from django.core.management.base import BaseCommand

from apps.accounts.models import ParentProfile, StudentProfile, TeacherProfile, User
from apps.tenants.models import School

DEMO_PASSWORD = "password123"


class Command(BaseCommand):
    help = "Seed demo data (schools, users of every role) for local development."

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
        )
        self._seed_school(
            name="Riverside Academy",
            subdomain="riverside",
            teacher_count=1,
            student_count=2,
        )

        self.stdout.write(self.style.SUCCESS(f"\nDone. Demo password for every seeded account: {DEMO_PASSWORD}"))

    def _seed_school(self, *, name, subdomain, teacher_count, student_count):
        school, created = School.objects.get_or_create(
            subdomain=subdomain, defaults={"name": name}
        )
        self._log(created, "school", school.name)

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

    def _log(self, created, kind, identifier):
        if created:
            self.stdout.write(self.style.SUCCESS(f"  created {kind}: {identifier}"))
        else:
            self.stdout.write(f"  {kind} already exists: {identifier}")
