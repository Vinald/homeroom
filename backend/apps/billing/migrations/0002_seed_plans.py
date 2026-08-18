from django.db import migrations

PLANS = [
    {
        "name": "Starter",
        "slug": "starter",
        "price": "39.00",
        "student_limit": 150,
        "order": 0,
        "features": [
            "Up to 150 students",
            "Students, classes & attendance",
            "Grades & report cards",
            "Fee collection",
            "Public school website",
        ],
    },
    {
        "name": "Growth",
        "slug": "growth",
        "price": "99.00",
        "student_limit": 500,
        "order": 1,
        "features": [
            "Up to 500 students",
            "Everything in Starter",
            "Priority email support",
        ],
    },
    {
        "name": "Enterprise",
        "slug": "enterprise",
        "price": "249.00",
        "student_limit": None,
        "order": 2,
        "features": [
            "Unlimited students",
            "Everything in Growth",
            "Custom domain for your school site",
            "Dedicated onboarding",
        ],
    },
]


def seed_plans(apps, schema_editor):
    Plan = apps.get_model("billing", "Plan")
    for data in PLANS:
        Plan.objects.get_or_create(slug=data["slug"], defaults=data)


def remove_plans(apps, schema_editor):
    Plan = apps.get_model("billing", "Plan")
    Plan.objects.filter(slug__in=[p["slug"] for p in PLANS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("billing", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_plans, remove_plans),
    ]
