from .models import Enrollment, Section


def teacher_section_ids(user):
    """Sections a teacher is assigned to, either as homeroom or subject teacher."""
    teacher_profile = user.teacher_profile
    homeroom = Section.objects.filter(homeroom_teacher=teacher_profile).values_list("id", flat=True)
    subject = Section.objects.filter(subject_teachers__teacher=teacher_profile).values_list("id", flat=True)
    return set(homeroom) | set(subject)


def section_roster(section):
    """Actively-enrolled students in a section."""
    return Enrollment.objects.filter(
        section=section, status=Enrollment.Status.ACTIVE
    ).select_related("student__user")
