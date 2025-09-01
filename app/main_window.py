# app/main_window.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from app.database import fetch_products, add_product, create_order
from app.theme import apply_caramel, soft_background, PALETTE as THEME  # tema + paletă centralizată
import datetime
import os
import csv
import sys

# TVA standard
TVA_RATE = 0.21  # 21%

# Sunet (doar Windows)
try:
    import winsound
    def play_beep():
        winsound.MessageBeep()
except ImportError:
    def play_beep():
        # beep simplu cross-platform
        try:
            sys.stdout.write('\a')
            sys.stdout.flush()
        except Exception:
            pass

# === MENIU COMPLET (prețurile sunt FĂRĂ TVA) ===
MENU = {
    "cafele": [
        ("Cafea Caramel Macchiato", 16.0),
        ("Cafea Vanilla-Caramel Latte", 17.0),
        ("Cafea Caramel Cold Brew", 15.0),
        ("Cafea Hazelnut & Caramel Shot", 14.0),
        ("Cafea Classic Espresso", 8.0),
        ("Cafea Classic Coffee", 10.0),
    ],
    "popcorn": [
        ("Popcorn Golden Salted Caramel", 12.0),
        ("Popcorn Crackin’ Caramel Pop", 14.0),
    ],
    "croissante": [
        ("Croissant cu Caramel Sărat", 11.0),
        ("French Butter Croissant", 9.0),
        ("Croissant cu Cremă de Vanilie", 12.0),
        ("Croissant cu Cremă de Ciocolată", 12.0),
    ],
    "brioșe": [
        ("Salted Caramel Muffin", 10.0),
        ("Caramel Crunch Cupcake", 11.0),
    ],
    "înghețată": [
        ("Înghețată de Caramel Sărat", 8.0),
        ("Înghețată de Ciocolată", 9.0),
        ("Înghețată de Mentă", 9.0),
        ("Înghețată de Căpșuni", 9.0),
        ("Înghețată de Fistic", 10.0),
    ],
    "băuturi caramelizate (reci)": [
        ("Dark Caramel Fizz (caramel + cola)", 13.0),
        ("Frosted Caramel Chill (blend rece de caramel)", 14.0),
        ("Amber Caramel Rush (cu alcool, servită rece)", 18.0),
    ],
    "băuturi răcoritoare fără alcool": [
        ("Berry Splash Fizz (căpșuni + zmeură + apă minerală)", 13.0),
        ("Tropical Ice Bliss (mango + ananas + piersică)", 14.0),
        ("Cherry Vanilla Chill (vișine + vanilie + gheață)", 13.0),
        ("Watermelon Breeze Cooler (pepene roșu + mentă + lime)", 13.0),
        ("Grapefruit Spark Ice (dulce-amărui, acidulat)", 12.0),
    ],
    "băuturi răcoritoare cu alcool": [
        ("Summer Spritz (prosecco + apă minerală + portocală)", 20.0),
        ("Cuba Libre Classic (rom + cola + lime)", 19.0),
        ("Caramel Sunset (caramel + vodka + portocală)", 21.0),
        ("Frozen Peach Vodka (piersică blenduită cu vodkă și gheață)", 22.0),
    ],
}

CATEGORIES = ["toate"] + list(MENU.keys())
REPORT_LOG = "raport_clienti_log.csv"


def open_client_window(current_user, parent=None):
    # IMPORTANT: Toplevel, nu Tk – ca să poți rula mai multe ferestre în paralel
    root = tk.Toplevel(parent) if parent else tk.Toplevel()
    root.title(f"Magazin — Client: {current_user}")
    root.geometry("1220x640")

    # Tema caramel centralizată
    colors = apply_caramel(root)
    soft_background(root, colors)

    # ===== Stânga: filtre + produse =====
    left = ttk.Frame(root, padding=8, style="Card.TFrame")
    left.pack(side="left", fill="both", expand=True)

    top = ttk.Frame(left, style="Card.TFrame")
    top.pack(fill="x")
    ttk.Label(top, text=f"Bun venit, {current_user}").pack(side="left")

    # Căutare produs
    search_var = tk.StringVar()
    search_entry = ttk.Entry(left, textvariable=search_var)
    search_entry.pack(fill="x", pady=(4, 4))
    search_entry.insert(0, "Caută produs...")

    def on_search_focus_in(event):
        if search_entry.get() == "Caută produs...":
            search_entry.delete(0, tk.END)

    def on_search_focus_out(event):
        if search_entry.get().strip() == "":
            search_entry.insert(0, "Caută produs...")

    search_entry.bind("<FocusIn>", on_search_focus_in)
    search_entry.bind("<FocusOut>", on_search_focus_out)

    ttk.Label(left, text="Categorie").pack(anchor="w", pady=(8, 2))
    combo = ttk.Combobox(left, values=CATEGORIES, state="readonly")
    combo.current(0)
    combo.pack(fill="x")

    # Listă produse
    products_tree = ttk.Treeview(
        left, columns=("name", "cat", "price_vat"), show="headings", height=18
    )
    products_tree.heading("name", text="Produs")
    products_tree.heading("cat", text="Categorie")
    products_tree.heading("price_vat", text="Preț (RON, cu TVA)")
    products_tree.column("name", width=360, anchor="w")
    products_tree.column("cat", width=220, anchor="center")
    products_tree.column("price_vat", width=140, anchor="e")
    products_tree.pack(fill="both", expand=True, pady=6)

    # ===== Dreapta: coș + raport =====
    right = ttk.Frame(root, padding=8, style="Card.TFrame")
    right.pack(side="right", fill="y")

    ttk.Label(right, text="Coș", font=("Arial", 11, "bold")).pack()

    cart_tree = ttk.Treeview(
        right,
        columns=("qty", "pu_no_vat", "pu_vat", "total_no_vat", "total_vat"),
        show="headings",
        height=12
    )
    for col, text in [
        ("qty", "Cant"),
        ("pu_no_vat", "PU (fără TVA)"),
        ("pu_vat", "PU (cu TVA)"),
        ("total_no_vat", "Total linie (fără TVA)"),
        ("total_vat", "Total linie (cu TVA)")
    ]:
        cart_tree.heading(col, text=text)
    cart_tree.column("qty", width=60, anchor="center")
    cart_tree.column("pu_no_vat", width=110, anchor="e")
    cart_tree.column("pu_vat", width=110, anchor="e")
    cart_tree.column("total_no_vat", width=150, anchor="e")
    cart_tree.column("total_vat", width=150, anchor="e")
    cart_tree.pack(pady=6)

    subtotal_var = tk.StringVar(value="Subtotal: 0.00 RON")
    tva_var = tk.StringVar(value=f"TVA (21%): 0.00 RON")
    total_var = tk.StringVar(value="Total cu TVA: 0.00 RON")
    ttk.Label(right, textvariable=subtotal_var).pack(pady=(6, 0))
    ttk.Label(right, textvariable=tva_var).pack()
    ttk.Label(right, textvariable=total_var).pack()

    # Mesaj finalizare (folosește stilurile din theme.py)
    success_label = ttk.Label(right, text="")
    success_label.pack(pady=(4, 4))

    btns = ttk.Frame(right, style="Card.TFrame"); btns.pack(pady=6)
    ttk.Button(btns, text="Adaugă", command=lambda: add_selected()).grid(row=0, column=0, padx=4)
    ttk.Button(btns, text="Șterge", command=lambda: remove_selected()).grid(row=0, column=1, padx=4)
    ttk.Button(btns, text="Finalizare", command=lambda: finalize()).grid(row=0, column=2, padx=4)

    # Raport ușor (CSV care persistă între sesiuni – informativ în UI client)
    report_frame = ttk.LabelFrame(right, text="Raport clienți (persistă între sesiuni)", style="Card.TLabelframe")
    report_frame.pack(fill="both", expand=False, pady=(10, 0))
    report_list = tk.Listbox(
        report_frame,
        height=10,
        width=62,
        bg=THEME["CARD"],
        fg=THEME["TEXT"],
        highlightcolor=THEME["ACCENT"],
        highlightthickness=1,
        relief="flat",
    )
    report_list.pack(fill="both", expand=True, padx=6, pady=6)
    report_btns = ttk.Frame(report_frame, style="Card.TFrame"); report_btns.pack(fill="x", padx=6, pady=(0, 6))
    ttk.Button(report_btns, text="🔄 Refresh", command=lambda: load_inline_report()).pack(side="left")
    ttk.Button(report_btns, text="📄 Export CSV", command=lambda: export_report_csv()).pack(side="left", padx=8)

    # ------- date interne -------
    products = []
    cart = []

    # ===== utils produse =====
    def seed_menu_if_needed():
        existing = fetch_products(only_available=False)
        existing_names = {p["name"] for p in existing}
        for cat, items in MENU.items():
            for name, price in items:
                if name not in existing_names:
                    add_product(name=name, category=cat, price=float(price), available=True)

    def load_products():
        nonlocal products
        seed_menu_if_needed()
        products = fetch_products(only_available=True)
        apply_filter()

    def apply_filter(*_):
        cat = combo.get()
        query = (search_var.get() or "").strip().lower()
        placeholder = "caută produs..."
        products_tree.delete(*products_tree.get_children())
        for p in products:
            name_ok = (query == "" or query == placeholder or query in p["name"].lower())
            cat_ok = (cat == "toate" or p["category"] == cat)
            if name_ok and cat_ok:
                price_vat = round(p["price"] * (1 + TVA_RATE), 2)
                products_tree.insert("", "end", iid=str(p["id"]),
                                     values=(p["name"], p["category"], f"{price_vat:.2f}"))

    # legături UX
    search_var.trace_add("write", lambda *_: apply_filter())
    combo.bind("<<ComboboxSelected>>", apply_filter)
    products_tree.bind("<Double-1>", lambda _e: add_selected())
    products_tree.bind("<Return>", lambda _e: add_selected())
    root.bind("<Control-f>", lambda _e: (search_entry.focus_set(), search_entry.select_range(0, tk.END)))

    # ===== coș =====
    def add_selected():
        sel = products_tree.focus()
        if not sel:
            messagebox.showwarning("Info", "Selectează un produs.")
            return
        p = next((x for x in products if str(x["id"]) == sel), None)
        if not p:
            return
        item = next((x for x in cart if x["id"] == p["id"]), None)
        if item:
            item["qty"] += 1
        else:
            cart.append({"id": p["id"], "name": p["name"], "price": p["price"], "qty": 1})
        play_beep()
        refresh_cart()

    def remove_selected():
        sel = cart_tree.focus()
        if not sel:
            return
        idx = int(sel)
        if 0 <= idx < len(cart):
            if cart[idx]["qty"] > 1:
                cart[idx]["qty"] -= 1
            else:
                cart.pop(idx)
            refresh_cart()

    def refresh_cart():
        cart_tree.delete(*cart_tree.get_children())
        subtotal = 0.0
        for i, it in enumerate(cart):
            pu_no_vat = it["price"]
            pu_vat = round(pu_no_vat * (1 + TVA_RATE), 2)
            total_no_vat = it["qty"] * pu_no_vat
            total_vat = round(total_no_vat * (1 + TVA_RATE), 2)
            subtotal += total_no_vat
            cart_tree.insert("", "end", iid=str(i),
                             values=(it["qty"], f"{pu_no_vat:.2f}", f"{pu_vat:.2f}",
                                     f"{total_no_vat:.2f}", f"{total_vat:.2f}"),
                             text=it["name"])
        tva = round(subtotal * TVA_RATE, 2)
        total_with_vat = round(subtotal + tva, 2)
        subtotal_var.set(f"Subtotal: {subtotal:.2f} RON")
        tva_var.set(f"TVA (21%): {tva:.2f} RON")
        total_var.set(f"Total cu TVA: {total_with_vat:.2f} RON")

    # ===== raport client (CSV simplu) =====
    def append_to_report_log(username, items_count, total_value_with_vat):
        new_file = not os.path.exists(REPORT_LOG)
        try:
            with open(REPORT_LOG, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new_file:
                    w.writerow(["username", "items", "total", "timestamp"])
                w.writerow([username, items_count, f"{total_value_with_vat:.2f}",
                            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        except Exception:
            # nu oprim fluxul dacă nu putem scrie raportul
            pass

    def read_aggregated_report():
        agg = {}
        if not os.path.exists(REPORT_LOG):
            return agg
        try:
            with open(REPORT_LOG, "r", newline="", encoding="utf-8") as f:
                r = csv.DictReader(f)
                for row in r:
                    u = (row.get("username") or "").strip()
                    if not u:
                        continue
                    items = int(float(row.get("items", 0) or 0))
                    total = float(row.get("total", 0) or 0)
                    if u not in agg:
                        agg[u] = {"items": 0, "total": 0.0}
                    agg[u]["items"] += items
                    agg[u]["total"] += total
        except Exception:
            return {}
        return agg

    def load_inline_report():
        report_list.delete(0, tk.END)
        agg = read_aggregated_report()
        if not agg:
            report_list.insert(tk.END, "Nu există încă date de raport.")
            return
        ordered = sorted(agg.items(), key=lambda kv: kv[1]["total"], reverse=True)
        for user, data in ordered:
            report_list.insert(tk.END, f"{user} a cumpărat în valoare de {data['total']:.2f} RON, produse {data['items']}")

    def export_report_csv():
        agg = read_aggregated_report()
        if not agg:
            messagebox.showinfo("Info", "Nu există date pentru raport.")
            return
        ts = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        default_name = f"Raport_Clienti_{ts}.csv"
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")],
                                            initialfile=default_name,
                                            title="Salvează raportul clienți (CSV)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["username", "items", "total_cu_TVA", "timestamp"])
                ordered = sorted(agg.items(), key=lambda kv: kv[1]["total"], reverse=True)
                for user, data in ordered:
                    writer.writerow([user, data["items"], f"{data['total']:.2f}",
                                     datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            messagebox.showinfo("Succes", f"Raport CSV salvat:\n{os.path.abspath(path)}")
        except Exception as e:
            messagebox.showerror("Eroare", f"Nu am putut salva fișierul CSV.\n{e}")

    # ===== finalizare comandă =====
    def finalize():
        if not cart:
            messagebox.showwarning("Info", "Coșul este gol.")
            return
        subtotal = sum(it["qty"] * it["price"] for it in cart)         # fără TVA
        tva = round(subtotal * TVA_RATE, 2)
        total_with_vat = round(subtotal + tva, 2)
        items_count = sum(it["qty"] for it in cart)

        # salvare în DB (orders + order_items)
        payload = [{"id": it["id"], "name": it["name"], "price": it["price"], "qty": it["qty"]} for it in cart]
        try:
            create_order(current_user, payload,
                         float(round(subtotal, 2)), float(tva), float(total_with_vat))
        except Exception as e:
            # continuăm cu bonul, dar semnalăm
            messagebox.showwarning("Avertizare", f"Comanda a fost plasată, dar salvarea în DB a eșuat.\n{e}")

        # bon TXT local
        now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"bon_{current_user}_{now}.txt"
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("🏠 HOUSE OF CARMEL – BON\n")
                f.write(f"Client: {current_user}\n")
                f.write(f"Data: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("Produse (PU fără TVA):\n")
                for it in cart:
                    line_total_no_vat = it["qty"] * it["price"]
                    f.write(f"- {it['name']} x {it['qty']} = {line_total_no_vat:.2f} RON\n")
                f.write("\n")
                f.write(f"Subtotal: {subtotal:.2f} RON\n")
                f.write(f"TVA (21%): {tva:.2f} RON\n")
                f.write(f"TOTAL cu TVA: {total_with_vat:.2f} RON\n")
            messagebox.showinfo("Succes", f"Comanda finalizată.\nBon salvat: {os.path.abspath(filename)}")
        except Exception as e:
            messagebox.showerror("Eroare", f"Nu am putut salva bonul.\n{e}")

        # mic jurnal CSV (pentru listuța din UI client)
        append_to_report_log(current_user, items_count, total_with_vat)
        load_inline_report()

        # reset coș + feedback
        cart.clear()
        refresh_cart()
        success_label.config(text="✅ Comanda a fost plasată")
        root.after(3000, lambda: success_label.config(text=""))

    # init
    load_products()
    load_inline_report()

    # IMPORTANT: fără mainloop aici. Returnăm fereastra pentru manager.
    return root
