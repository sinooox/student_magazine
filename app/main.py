from . import create_app
from .db_init import run_sql_file

app = create_app()

with app.app_context():
    try:
        run_sql_file()
    except Exception:
        pass
