from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from clients.models import Manager


class Command(BaseCommand):
    help = (
        "Создаёт группу «Менеджеры», назначает права "
        "и привязывает Manager.user по email"
    )

    def handle(self, *args, **options):
        User = get_user_model()

        group, created = Group.objects.get_or_create(name="Менеджеры")

        perms = Permission.objects.filter(
            codename__in=[
                "view_deal", "add_deal", "change_deal",
                "view_client", "view_contact",
            ]
        )
        group.permissions.set(perms)

        linked = 0
        for manager in Manager.objects.all():
            if manager.user_id:
                continue
            user = User.objects.filter(email__iexact=manager.email).first()
            if user:
                manager.user = user
                manager.save(update_fields=["user"])
                linked += 1
                user.groups.add(group)

        self.stdout.write(self.style.SUCCESS(
            f"Группа «Менеджеры» {'создана' if created else 'обновлена'}. "
            f"Права: {perms.count()}. Привязано менеджеров: {linked}."
        ))
