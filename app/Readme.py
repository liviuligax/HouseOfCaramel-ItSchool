"""
# HouseOfCaramel-ItSchool

## Cuprins

1. **Descriere generală**
2. **Structura aplicației**
3. **Funcționalități principale**
4. **Explicații moduli și cod**
5. **Fluxul utilizatorului**
6. **Interfața grafică**
7. **Baza de date și persistenta datelor**
8. **CRUD, filtrare și sortare**
9. **Generare rapoarte și bonuri**
10. **Instalare și rulare**
11. **Extensii și personalizare**
12. **Resurse utile în cod**

---

## 1. Descriere generală

**HouseOfCaramel-ItSchool** este o aplicație desktop pentru gestiunea unei firme specializate pe produse caramel,
 cafea și patiserie. Aplicația permite gestiunea clienților, produselor și comenzilor, cu roluri distincte
  Admin și Client, generare de bonuri și rapoarte, filtrare și sortare produse, totul într-o interfață grafică
   modernă bazată pe Tkinter și o temă caramel personalizată.

---

## 2. Structura aplicației

Aplicația este organizată modular, cu fișierele principale:

- `app/login.py` – autentificare, gestionare ferestre, acces la panoul admin/client.
- `app/admin_panel.py` – funcții și interfață pentru administratori: gestiune clienți, raportare, vizualizare și editare comenzi.
- `app/main_window.py` – interfață client: vizualizare produse, plasare comenzi, vizualizare coș, generare bonuri.
- `app/database.py` – operații pe baza de date SQLite (CRUD pentru users, products, orders).
- `app/theme.py` – stiluri vizuale și paletă caramel.
- `bon_client*.txt` – bonuri generate automat la fiecare comandă.

---

## 3. Funcționalități principale

- **Autentificare cu roluri** (admin/client)
- **Gestionare utilizatori** – creare, ștergere conturi
- **Gestionare produse** – adăugare, editare, ștergere, filtrare și sortare
- **Gestionare comenzi** – plasare, vizualizare, editare, ștergere, finalizare
- **Generare rapoarte** – agregate și detaliate, export CSV
- **Generare bonuri** – la fiecare comandă finalizată
- **Interfață grafică unificată** – tema caramel, ferestre multiple
- **Persistența datelor** – totul salvat în SQLite3

---

## 4. Explicații moduli și cod

### `app/login.py`
- **Rol:** Punct de intrare în aplicație. Permite autentificarea ca Admin sau Client.
- **Ferestre:** Folosește Tkinter pentru a crea interfața principală și subferestre pentru roluri.
- **Funcții cheie:**
  - `start_login()` – initializează baza de date și interfața principală.
  - `do_admin_login()` / `do_client_login()` – verifică autentificarea și deschide panoul corespunzător.
  - `WindowRegistry` – gestiune ferestre deschise (Admin/Client).

> Pentru a vedea această logică, urmărește linia de start a aplicației în `login.py` și funcțiile de login.

### `app/admin_panel.py`
- **Rol:** Toate funcționalitățile de administrare.
- **Funcții cheie:**
  - `refresh_client_list()` – listare clienți, folosită la fiecare acțiune asupra conturilor.
  - `create_client_account()` / `delete_client_account()` – operații CRUD pe utilizatori.
  - `_read_aggregated_report()` – generare raport agregat (venituri pe client, număr comenzi, ticket mediu).
  - `open_admin_panel()` – ferestra principală admin, cu toate zonele funcționale.
  - `_open_client_orders()` – drill-down pe comenzi individuale, editare, ștergere, export.
  - `_export_report_csv_detailed()` – export raport agregat în CSV.

> Pentru gestiunea clienților și rapoarte, vezi funcțiile care interacționează cu baza de date din acest modul.

### `app/main_window.py`
- **Rol:** Interfața clientului pentru plasarea comenzilor și vizualizarea produselor.
- **Funcții cheie:**
  - `seed_menu_if_needed()` – populare automată a meniului dacă DB e goală.
  - `apply_filter()` – filtrare produse după nume/categorie.
  - `add_selected()` / `remove_selected()` – adăugare/ștergere produse din coș.
  - `refresh_cart()` – actualizare vizuală coș.
  - `create_order()` – finalizează și salvează comanda.
  - Export bon/raport CSV – generare bon la fiecare comandă.

> Pentru filtrare/sortare și generarea bonurilor, vezi logica din funcțiile legate de Treeview și export.

### `app/database.py`
- **Rol:** Persistența datelor cu SQLite3.
- **Structură tabele:**
  - `users` – username, password, role
  - `products` – id, name, category, price, available
  - `orders` – id, client_username, created_at, subtotal, tva, total, status
  - `order_items` – id, order_id, product_id, qty, price
- **Funcții cheie:** CRUD complet pe fiecare entitate, plus funcții pentru rapoarte și export.

> Pentru detaliile tabelelor, vezi funcția `init_db()` și funcțiile de manipulare din acest modul.

### `app/theme.py`
- **Rol:** Paletă caramel și stiluri vizuale pentru toate ferestrele.
- **Funcții cheie:**
  - `apply_caramel()` – aplică tema caramel pe fiecare fereastră Tkinter.
  - `soft_background()` – fundal subtil pentru ferestre/panouri.

> Pentru personalizarea vizuală, vezi paleta `PALETTE` și funcțiile care modifică stilurile Tkinter.

---

## 5. Fluxul utilizatorului

1. **Pornire aplicație:** Se rulează `login.py`, apare fereastra principală.
2. **Autentificare:** Se introduce user/parolă, se alege rolul (Admin/Client).
3. **Admin:** Are acces la gestiunea conturilor, vizualizarea și editarea comenzilor, generarea rapoartelor.
4. **Client:** Poate vizualiza produse, adăuga în coș, plasa comenzi și vede bonul generat.
5. **Ferestre multiple:** Poți avea simultan ferestre Admin/Client deschise; se pot gestiona din fereastra principală.

---

## 6. Interfața grafică

- **Tkinter** pentru toate ferestrele și widget-urile.
- **Tema caramel:** Fundaluri, carduri, butoane, fonturi personalizate pentru un aspect premium.
- **Treeview:** Folosit pentru listarea produselor, comenzilor, clienților, cu funcționalități de sortare și selectare.

---

## 7. Baza de date și persistenta datelor

- **SQLite3:** Toate datele persistate local. Tabele create automat la pornire (`init_db()`).
- **Seed automat:** Dacă nu există produse, meniul este populat automat la primul start.

---

## 8. CRUD, filtrare și sortare

- **CRUD complet:** pentru utilizatori, produse, comenzi.
- **Filtrare:** Produse pot fi filtrate după nume sau categorie (combo/select + search).
- **Sortare:** Treeview permite sortarea pe coloane (nume, preț, categorie).
- **Selecție:** Poți selecta clienți/comenzi/produse pentru operații suplimentare.

---

## 9. Generare rapoarte și bonuri

- **Raport agregat:** Pentru admin, cu total vânzări pe client, număr comenzi, ticket mediu.
- **Raport detaliat:** Export CSV cu toate comenzile, produsele, cantități, prețuri.
- **Bon client:** La fiecare comandă finalizată, se generează automat bon text (și opțional CSV) cu detalii produse,
 subtotal, TVA, total.
- **Exemple de bon:** vezi fișierele `bon_client*.txt` din repo.

---

## 10. Instalare și rulare

### Dependențe
- Python 3.9+
- Tkinter (standard cu Python)
- sqlite3 (standard cu Python)

### Instalare

```bash
git clone https://github.com/liviuligax/HouseOfCaramel-ItSchool.git
cd HouseOfCaramel-ItSchool
python app/login.py
```

---

## 11. Extensii și personalizare

- **Web GUI:** Poți extinde ușor aplicația cu Flask/Jinja2 pentru interfață web, păstrând logica modulară.
- **Adăugare funcționalități:** Noi categorii de produse, filtre avansate, rapoarte personalizate, export PDF etc.
- **Teme vizuale:** Modifică `app/theme.py` pentru alte palete de culori.

---

## 12. Resurse utile în cod

- **Unde găsești logica pentru fiecare funcționalitate:**
  - Autentificare și ferestre: `app/login.py`
  - Gestiune clienți/comenzi/rapoarte: `app/admin_panel.py`
  - Interfața client și comenzi: `app/main_window.py`
  - Persistență și operații DB: `app/database.py`
  - Stiluri vizuale: `app/theme.py`
  - Exemplu bonuri/rapoarte: fișierele `bon_client*.txt`

---

## Exemplu de utilizare

- Rulează aplicația.
- Autentifică-te ca admin: user `admin`, parolă `admin`.
- Creează conturi noi de client.
- Adaugă/editează produse.
- Plasează comenzi din interfața client.
- Vezi bonul generat la fiecare comandă.
- Generează rapoarte și exportă-le în CSV.

---

## Screenshots și exemple

*Adaugă aici capturi de ecran cu ferestrele principale, pentru o prezentare vizuală.*

---

## Concluzie

HouseOfCaramel-ItSchool oferă tot ce are nevoie o firmă mică pentru gestiunea vânzărilor de produse caramelizate,
 cu accent pe modularitate, interfață plăcută și rapoarte utile. Codul este ușor de extins, documentat,
  și organizat pentru mentenanță și scalare.
"""