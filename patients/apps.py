from django.apps import AppConfig
from decimal import Decimal, InvalidOperation

class PatientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'patients'

    def ready(self):
        from .models import Bill
        try:
            for bill in Bill.objects.all():
                try:
                    Decimal(str(bill.amount))
                except (InvalidOperation, TypeError, ValueError):
                    bill.amount = Decimal("500.00")
                    bill.save()
        except Exception:
            pass  # avoid errors during migration
