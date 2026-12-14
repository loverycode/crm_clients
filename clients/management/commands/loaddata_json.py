import json
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from clients.models import Client, Manager, Contact
from deals.models import Deal


class Command(BaseCommand):
    help = "Загружает данные CRM из data/*.json в базу Django"

    def handle(self, *args, **options):
        data_dir = Path(settings.BASE_DIR) / "data"

        clients = self._load(data_dir / "clients.json")
        managers = self._load(data_dir / "managers.json")
        contacts = self._load(data_dir / "contacts.json")
        deals = self._load(data_dir / "deals.json")

        for row in clients:
            Client.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "name": row["name"],
                    "status": row["status"],
                    "created": date.fromisoformat(row["created"]),
                },
            )

        for row in managers:
            Manager.objects.update_or_create(
                pk=row["id"],
                defaults={"name": row["name"], "email": row["email"]},
            )

        for row in contacts:
            Contact.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "client_id": row["client_id"],
                    "name": row["name"],
                    "phone": row["phone"],
                    "position": row.get("position", ""),
                },
            )

        for row in deals:
            Deal.objects.update_or_create(
                pk=row["id"],
                defaults={
                    "client_id": row["client_id"],
                    "manager_id": row["manager_id"],
                    "contact_id": row.get("contact_id"),
                    "amount": row["amount"],
                    "title": row.get("title", ""),
                    "stage": row.get("stage", "Открыта"),
                },
            )

        self.stdout.write(self.style.SUCCESS(
            f"Загружено: клиентов {Client.objects.count()}, "
            f"менеджеров {Manager.objects.count()}, "
            f"контактов {Contact.objects.count()}, "
            f"сделок {Deal.objects.count()}"
        ))

    def _load(self, path: Path) -> list[dict]:
        if not path.exists():
            self.stdout.write(self.style.WARNING(f"Файл не найден: {path}"))
            return []
        with open(path, encoding="utf-8") as f:
            return json.load(f)
