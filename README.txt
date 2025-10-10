House of Caramel — README (Documentație completă, versiunea text)
1) Descriere generală

House of Caramel este o aplicație desktop (Tkinter) cu temă vizuală caramel/coffee.
Proiectul simulează un magazin complet operabil, gândit ca bază de învățare pentru arhitectura unui sistem de tip POS / e-commerce.

Aplicația oferă:

autentificare pe roluri distincte: Admin și Client (fără email, doar user/parolă);

catalog de produse cu categorii, filtrare și căutare instant;

coș de cumpărături cu subtotal, TVA și total;

flux complet de comandă și salvare în SQLite (orders + order_items);

panou Admin complet (gestionare conturi clienți, raportare, exporturi CSV);

generare bon TXT local pentru client și rapoarte CSV pentru administrare;

paletă caramel și stiluri TTK unificate + fundal grafic discret.

Aplicația este complet autonomă (nu necesită server), rulabilă pe Windows, Linux și macOS.

2) Arhitectura și ordinea modulelor

Ordinea corectă a execuției:

main launcher — initializează baza de date (init_db) și pornește login-ul;

database.py — izolează toată logica SQLite (CRUD complet);

theme.py — gestionează culorile, stilurile TTK și fundalul grafic;

login.py — portalul de autentificare și managerul de ferestre;

admin_panel.py — panoul de administrare (conturi clienți, raportare, exporturi);

main_window.py — interfața client (catalog, coș, finalizare comandă).

Flux de execuție:

Main → init_db() → start_login() → verify_login() → open_admin_panel / open_client_window

3) Instalare și rulare (local)

Asigură-te că ai instalat Python 3.10+.

Rulează aplicația:

python main.py


La prima pornire, baza de date este creată automat (inclusiv user admin/1234 și produse demo).

Creează conturi noi din Panoul Admin → apoi loghează-te ca și Client.

Poți avea mai multe ferestre deschise în paralel (Admin și Client).

4) Module detaliate
database.py

connect() → deschide conexiune SQLite, activează FK.

init_db() → creează tabelele + seed minim.

CRUD complet pentru users, products, orders și order_items.

Toate interogările SQL sunt parametrizate (protecție SQL injection).

theme.py

definește paleta caramel;

apply_caramel(root) aplică stilurile TTK;

soft_background() desenează forme discrete pe canvas.

login.py

fereastra de login;

verifică user/parolă prin verify_login();

deschide ferestrele Admin sau Client în funcție de rol.

admin_panel.py

gestionează conturile de client;

afișează rapoarte agregate din DB (total comenzi, sume, ticket mediu);

drill-down pe comenzi și export CSV;

recalcul TVA și generare bon final CSV.

main_window.py

interfața pentru clienți;

vizualizare produse disponibile;

adăugare în coș, calcul automat TVA/subtotal;

finalizare comandă cu generare bon TXT și raport CSV.

5) Structura bazei de date (SQLite)

users

username TEXT PRIMARY KEY
password TEXT NOT NULL
role TEXT NOT NULL CHECK(role IN ('admin', 'client'))


products

id INTEGER PRIMARY KEY AUTOINCREMENT
name TEXT
category TEXT
price REAL
available INTEGER DEFAULT 1


orders

id INTEGER PRIMARY KEY AUTOINCREMENT
client_username TEXT REFERENCES users(username) ON DELETE CASCADE
created_at TEXT
subtotal REAL
tva REAL
total REAL
status TEXT DEFAULT 'noua'


order_items

id INTEGER PRIMARY KEY AUTOINCREMENT
order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE
product_id INTEGER
name TEXT
qty INTEGER
price REAL

6) Fluxuri funcționale principale
Client:

se loghează → vede catalogul de produse disponibile;

adaugă produse în coș;

poate șterge sau modifica cantități;

finalizează → se salvează comanda și se generează bon TXT.

Admin:

creează/șterge conturi de client;

vizualizează rapoarte generale;

poate vedea fiecare comandă și liniile aferente;

recalcul totaluri, export CSV, finalizează comenzi.

7) Design UI / UX

paletă caldă caramel, contrast bun pe fundal;

butoane mari, lizibile, cu colțuri rotunjite;

stiluri consistente între panouri;

câmpuri cu placeholders, mesaje clare;

listări responsive și shortcut-uri rapide.

8) Configurare și constante
# config.py (exemplu)
DB_PATH = "products.db"
TVA_RATE = 0.21
REPORT_LOG = "raport_clienti_log.csv"
THEME_NAME = "caramel"

9) Limitări și îmbunătățiri posibile

parolele sunt stocate în clar → trebuie înlocuite cu hash PBKDF2/Bcrypt;

sumele sunt float → pot apărea erori de rotunjire, recomandat integer cents;

datele sunt locale → ar trebui UTC ISO8601;

TVA fix 21% → poate fi configurabil;

lipsesc indexuri suplimentare (performanță).

10) Roadmap (viitor)

sistem de schimbare parolă și securitate completă;

configurare globală în fișier .env;

imagini pentru produse și preview în UI;

export PDF pentru bonuri și rapoarte;

backend REST (FastAPI) și frontend web (React).

11) Troubleshooting (FAQ)

Q: Nu apar produse la client.
A: La prima pornire, fereastra Client face seed automat dacă DB e goală.

Q: Nu se aude beep-ul.
A: Funcția winsound merge doar pe Windows.

Q: Pot rula mai multe ferestre?
A: Da, portalul de login gestionează toate ferestrele deschise.

12) Glosar termeni

POS — sistem de vânzare la punct (Point of Sale).

SKU — identificator unic produs.

Seed — date demo inițiale.

Drill-down — explorarea detaliilor dintr-un raport agregat.

13) Concluzie

House of Caramel este o aplicație demonstrativă completă pentru învățarea arhitecturii unei aplicații comerciale.
Baza de date, logica, și interfața sunt clar separate, iar proiectul poate fi extins rapid în orice direcție (web, mobil, REST API).
Codul este curat, ușor de întreținut și potrivit pentru orice dezvoltator care vrea să învețe construcția unui sistem real.