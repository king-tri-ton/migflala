from flask.cli import AppGroup
import click
from .core import Migflala
from .schema import Schema

# Создаем группу команд `flask migflala ...`
mig_cli = AppGroup('migflala', help='Управление миграциями в стиле Laravel.')
migflala_instance = Migflala()

@mig_cli.command('make')
@click.argument('name')
def make(name):
    """Создает новый файл миграции."""
    migflala_instance.make_migration(name)

@mig_cli.command('migrate')
def migrate():
    """Применяет все ожидающие миграции."""
    migflala_instance.migrate()

@mig_cli.command('rollback')
def rollback():
    """Отменяет последнюю партию миграций."""
    migflala_instance.rollback()

# Для того чтобы подключить это в __init__.py
def init_cli(app, mig_instance):
    global migflala_instance
    migflala_instance = mig_instance
    app.cli.add_command(mig_cli)
