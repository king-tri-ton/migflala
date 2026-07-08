from .core import Migflala
from .cli import init_cli

def init_app(app):
    mig = Migflala(app)
    init_cli(app, mig)
    return mig
