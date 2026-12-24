from django.apps import AppConfig
from django.db.backends.signals import connection_created


def _enable_sqlite_wal(sender, connection, **kwargs):
    """Enable WAL mode and safe concurrency pragmas for production SQLite."""
    if connection.vendor == 'sqlite':
        with connection.cursor() as cursor:
            cursor.execute('PRAGMA journal_mode=WAL;')
            cursor.execute('PRAGMA synchronous=NORMAL;')
            cursor.execute('PRAGMA foreign_keys=ON;')


class FestivalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'festival'

    def ready(self):
        connection_created.connect(_enable_sqlite_wal)
