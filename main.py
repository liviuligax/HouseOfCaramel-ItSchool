# Main launcher

from app.database import init_db
from app.login import start_login

# Inițializează baza de date
init_db()

# Pornește fereastra de autentificare
start_login()
