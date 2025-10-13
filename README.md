# House of Caramel 

	Aplicația **House of Caramel** este un proiect realizat în **Python**, folosind **Tkinter** și **SQLite3**,
care simulează un magazin tip coffee shop.  
	Este concepută ca o aplicație complet funcțională pentru gestionarea comenzilor, produselor și utilizatorilor,
cu două roluri distincte: **Administrator** și **Client**.

	Scopul proiectului este de a exemplifica arhitectura unui sistem comercial real (POS) într-un format simplu, intuitiv și ușor de extins.
		
# Povestea din spatele proiectului House of Caramel 

	Ideea proiectului House of Caramel mi-a venit întâmplător, într-o după-amiază în care beam o cafea cu aromă de caramel.
	M-am gândit cât de plăcut e gustul acela dulce-amărui, echilibrat, care te relaxează instant. Apoi mi-a venit întrebarea:
„Cum ar fi să existe un loc virtual dedicat complet acestui gust?”
Așa s-a născut conceptul de magazin digital specializat în produse pe bază de caramel — băuturi, prăjituri, înghețate, popcorn
 și tot ce ține de această aromă unică. Pentru mine, caramelul nu e doar un ingredient, ci o mică bucurie zilnică. Are ceva cald,
liniștitor, dar totodată elegant și rafinat.
	Am vrut ca aplicația să transmită exact acea stare — o combinație de simplitate, rafinament și confort. De aceea am ales o temă
vizuală în nuanțe de bej, maro și crem, care să amintească de caramelul topit.
	Proiectul House of Caramel nu este doar o aplicație de gestiune. Este o poveste digitală despre pasiune, detaliu și plăcerea lucrurilor
făcute cu suflet. M-am gândit că dacă mie îmi place caramelul atât de mult, cu siguranță mai sunt și alții care ar aprecia o lume creată în jurul lui.
Așa am transformat o simplă idee într-un proiect real — un mic magazin virtual unde fiecare produs poartă puțin din gustul meu preferat: caramelul.

## 🔶 Funcționalități principale  


- **Autentificare pe roluri** — acces diferit pentru **Admin** și **Client** (login simplu cu user/parolă).  
- **Gestionare produse** — adăugare, modificare, ștergere și activare/dezactivare produse.  
- **Catalog vizual pentru client** — listare, filtrare și căutare produse disponibile.  
- **Coș de cumpărături** — adăugare, ștergere, modificare cantitate, calcul automat total și TVA.  
- **Salvare comenzi în SQLite** — generare automată a tabelelor și salvarea istoricului de cumpărături.  
- **Exporturi rapide** — bonuri **TXT** și rapoarte **CSV**.  
- **Panou de administrare complet** — listă clienți, total vânzări, sume per comandă, statusuri și exporturi.  
- **Design caramel elegant** — interfață caldă, cu paletă în tonuri de bej, maro și crem.  

---

## 🔧 Tehnologii folosite  

| Categoria | Modul / Librărie | Descriere |
|------------|------------------|------------|
| 	Interfață grafică | **Tkinter / ttk** | Crearea ferestrelor, formularelor și componentelor UI |
| 	Bază de date | **sqlite3** | Tabele: users, products, orders, order_items |
| 	Datetime | **datetime** | Înregistrarea comenzilor cu data și ora curentă |
| 	Export date | **csv**, **io** | Generare bonuri și rapoarte CSV/TXT |
| 	Stilizare | **custom theme caramel** | Stil vizual coerent pentru toate ferestrele |

---

## 📁 Structura proiectului

```
house-of-caramel/
├── main.py                   # Punctul de pornire al aplicației
├── app/
│   ├── database.py           # Baza de date SQLite (CRUD complet)
│   ├── login.py              # Autentificare utilizatori
│   ├── admin_panel.py        # Panou de administrare
│   ├── main_window.py        # Interfața Client
│   ├── theme.py              # Paleta caramel + stiluri TTK
│   └── __init__.py
├── products.db               # Baza de date (creată automat)
└── data/
    ├── raport_clienti.csv
    ├── bonuri/
    └── exports/
```

---

## ⚙️ Instalare și rulare  

1. Instalează **Python 3.10+**.  
2. Deschide terminalul și execută:
   ```bash
   python main.py
   ```
3. La prima pornire, aplicația creează automat baza de date (`products.db`).  
4. Login implicit:
   - **Admin:** `admin / 1234`  
   - **Client:** cont nou creat din panoul Admin.  

---

## 🧩 Structură logică  

- **Users** — stochează conturile și rolurile (admin/client).  
- **Products** — lista produselor disponibile.  
- **Orders / Order_Items** — comenzile și liniile aferente.  
- **Foreign Keys active** → ștergerea unui client elimină comenzile aferente.  

---

## 📊 Raportare  

- Adminul poate vizualiza toate comenzile clienților.  
- Export automat în **CSV** pentru rapoarte.  
- Bonuri **TXT** generate la finalizarea comenzilor.  

---

## 👤 Autor  

**Autor:** Mocanu Liviu Catalain  
**Proiect:** House of Caramel — IT School  
**Tehnologii:** Python, Tkinter, SQLite  

