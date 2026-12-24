from django.core.management.base import BaseCommand
from django.utils import timezone

from festival.models import TicketOrder


class Command(BaseCommand):
    help = 'Mark expired pending ticket checkout holds as cancelled.'

    def handle(self, *args, **options):
        now = timezone.now()
        expired = TicketOrder.objects.filter(
            payment_status='pending',
            reserved_until__isnull=False,
            reserved_until__lte=now,
        )
        count = expired.update(payment_status='cancelled')
        self.stdout.write(self.style.SUCCESS(f'Cancelled {count} expired pending ticket hold(s).'))
