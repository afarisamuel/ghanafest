import sqlite3
from datetime import datetime
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create an online-safe backup of the SQLite database.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output-dir',
            default=str(settings.BASE_DIR / 'backups'),
            help='Directory to write the backup file into.',
        )

    def handle(self, *args, **options):
        db_path = Path(settings.DATABASES['default']['NAME'])
        if not db_path.exists():
            self.stderr.write(self.style.ERROR(f'Database file not found: {db_path}'))
            return

        out_dir = Path(options['output_dir'])
        out_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        dest_path = out_dir / f'ghanafest-{timestamp}.sqlite3'

        with sqlite3.connect(str(db_path)) as src, sqlite3.connect(str(dest_path)) as dst:
            src.backup(dst)

        self.stdout.write(self.style.SUCCESS(f'SQLite backup created: {dest_path}'))
