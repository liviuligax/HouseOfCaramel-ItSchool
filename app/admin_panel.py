# app/admin_panel.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os, csv
from datetime import datetime

from app.database import list_clients, create_client, delete_client
import app.database as db  # funcții DB pentru comenzi/produse
from app.theme import apply_caramel, soft_background, PALETTE as THEME  # 🔗 tema unificată

TVA_RATE = 0.21


# ---------- RAPORT din DB (NU din CSV) ----------
def _read_aggregated_report():
    """
    Agregă din DB:
      client, produse_total, total_RON, ultima_comanda_ts, nr_comenzi, ticket_mediu_RON
    """
    conn = db.connect()
    c = conn.cursor()
    c.execute("""
        SELECT
            o.client_username                              AS client,
            COALESCE(SUM(oi.qty), 0)                       AS items_total,
            COALESCE(SUM(o.total), 0.0)                    AS total_sum,
            MAX(o.created_at)                              AS last_ts,
            COUNT(DISTINCT o.id)                           AS orders_cnt,
            CASE WHEN COUNT(DISTINCT o.id)=0
                 THEN 0.0
                 ELSE COALESCE(SUM(o.total),0.0) * 1.0 / COUNT(DISTINCT o.id)
            END                                            AS avg_ticket
        FROM orders o
        LEFT JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.client_username
        ORDER BY total_sum DESC
    """)
    rows = c.fetchall()
    conn.close()
    return [
        (r[0], int(r[1] or 0), float(r[2] or 0.0), r[3] or "-", int(r[4] or 0), float(r[5] or 0.0))
        for r in rows
    ]


# ---------- conturi ----------
def refresh_client_list(listbox):
    listbox.delete(0, tk.END)
    try:
        for username in list_clients():
            listbox.insert(tk.END, username)
    except Exception as e:
        messagebox.showerror("Eroare", f"Nu pot încărca lista de clienți.\n{e}")


def create_client_account(username, password, confirm, listbox):
    username = (username or "").strip()
    password = (password or "").strip()
    confirm  = (confirm  or "").strip()
    if not username or not password or not confirm:
        messagebox.showwarning("Eroare", "Toate câmpurile sunt obligatorii.")
        return
    if password != confirm:
        messagebox.showerror("Eroare", "Parolele nu coincid.")
        return
    try:
        create_client(username, password)
        refresh_client_list(listbox)
        messagebox.showinfo("Succes", f"Contul '{username}' a fost creat.")
    except Exception as e:
        messagebox.showerror("Eroare", f"Nu pot crea contul.\n{e}")


def delete_client_account(username, listbox):
    username = (username or "").strip()
    if not username:
        messagebox.showwarning("Eroare", "Introdu un nume de client.")
        return
    try:
        delete_client(username)
        refresh_client_list(listbox)
        messagebox.showinfo("Succes", f"Contul '{username}' a fost șters.")
    except Exception as e:
        messagebox.showerror("Eroare", f"Nu pot șterge contul.\n{e}")


# ---------- UI ----------
# primește parent și creează Toplevel; NU folosim Tk și NU rulăm mainloop aici.
def open_admin_panel(current_user, parent=None):
    root = tk.Toplevel(parent) if parent else tk.Toplevel()
    root.title(f"🛠 Admin Panel - House of Carmel (logat: {current_user})")
    root.geometry("1000x760")
    root.minsize(900, 680)

    # 🔗 Tema unificată
    colors = apply_caramel(root)
    soft_background(root, colors)

    # Folosite la widget-urile tk clasice
    BG            = THEME["BG"]
    CARD          = THEME["CARD"]
    TEXT          = THEME["TEXT"]
    ACCENT        = THEME["ACCENT"]
    ACCENT_HOVER  = THEME["ACCENT_HOVER"]
    DANGER        = THEME["DANGER"]
    BORDER        = THEME["BORDER"]

    # grid: două coloane sus, raport jos
    for c in (0, 1):
        root.grid_columnconfigure(c, weight=1, uniform="cols")
    root.grid_rowconfigure(2, weight=1)

    # titlu
    tk.Label(root, text="🛠 Admin Panel - House of Carmel",
             font=("Arial", 16, "bold"), bg=BG, fg=TEXT)\
        .grid(row=0, column=0, columnspan=2, pady=(10, 6), sticky="n")

    # ===== STÂNGA: crearea conturilor =====
    left = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    left.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=(0, 6))
    left.grid_columnconfigure(0, weight=1)

    tk.Label(left, text="✏️ Creează cont client", font=("Arial", 12, "bold"),
             bg=CARD, fg=TEXT).grid(row=0, column=0, sticky="w", pady=(0, 8))

    form = tk.Frame(left, bg=CARD)
    form.grid(row=1, column=0, sticky="w")
    tk.Label(form, text="Username", bg=CARD, fg=TEXT).grid(row=0, column=0, sticky="w")
    entry_username = tk.Entry(form, width=28, fg=TEXT, bg="white", highlightcolor=ACCENT, highlightthickness=1)
    entry_username.grid(row=1, column=0, sticky="w", pady=2)
    tk.Label(form, text="Parolă", bg=CARD, fg=TEXT).grid(row=2, column=0, sticky="w", pady=(6, 0))
    entry_password = tk.Entry(form, show="*", width=28, fg=TEXT, bg="white", highlightcolor=ACCENT, highlightthickness=1)
    entry_password.grid(row=3, column=0, sticky="w", pady=2)
    tk.Label(form, text="Confirmă parola", bg=CARD, fg=TEXT).grid(row=4, column=0, sticky="w", pady=(6, 0))
    entry_confirm = tk.Entry(form, show="*", width=28, fg=TEXT, bg="white", highlightcolor=ACCENT, highlightthickness=1)
    entry_confirm.grid(row=5, column=0, sticky="w", pady=2)

    tk.Label(left, text="👥 Clienți existenți:", bg=CARD, fg=TEXT, font=("Arial", 10, "bold"))\
        .grid(row=2, column=0, sticky="w", pady=(10, 4))

    list_wrap = tk.Frame(left, bg=CARD)
    list_wrap.grid(row=3, column=0, sticky="w", pady=(0, 6))
    list_wrap.grid_columnconfigure(0, weight=0)

    scrollbar = tk.Scrollbar(list_wrap, orient="vertical")
    client_listbox = tk.Listbox(list_wrap, height=6, width=48, yscrollcommand=scrollbar.set,
                                bg="white", fg=TEXT, highlightcolor=ACCENT, highlightthickness=1)
    client_listbox.grid(row=0, column=0, sticky="w")
    scrollbar.config(command=client_listbox.yview)
    scrollbar.grid(row=0, column=1, sticky="ns", padx=(6, 0))

    tk.Button(left, text="✅ Creează cont",
              command=lambda: create_client_account(entry_username.get(),
                                                    entry_password.get(),
                                                    entry_confirm.get(),
                                                    client_listbox),
              bg=ACCENT, fg="white", activebackground=ACCENT_HOVER)\
        .grid(row=4, column=0, pady=(2, 0), sticky="n")

    # ===== DREAPTA: ștergere cont =====
    right = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    right.grid(row=1, column=1, sticky="n", padx=(6, 12), pady=(0, 6))
    tk.Label(right, text="🗑 Șterge cont client", font=("Arial", 12, "bold"),
             bg=CARD, fg=TEXT).grid(row=0, column=0, sticky="w", pady=(0, 8))
    tk.Label(right, text="Username", bg=CARD, fg=TEXT).grid(row=1, column=0, sticky="w")
    entry_delete_user = tk.Entry(right, width=28, fg=TEXT, bg="white", highlightcolor=ACCENT, highlightthickness=1)
    entry_delete_user.grid(row=2, column=0, sticky="w", pady=2)
    tk.Button(right, text="🗑 Șterge cont",
              command=lambda: delete_client_account(entry_delete_user.get(), client_listbox),
              bg=DANGER, fg="white", activebackground="#c94541")\
        .grid(row=3, column=0, sticky="w", pady=(6, 0))

    # ===== RAPORT jos =====
    rpt_frame = tk.LabelFrame(root, text="📊 Raport clienți (din DB)", bg=CARD, fg=TEXT,
                              highlightthickness=1, highlightbackground=BORDER)
    rpt_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=12, pady=(6, 0))
    rpt_frame.grid_rowconfigure(0, weight=1)
    rpt_frame.grid_columnconfigure(0, weight=1)

    rpt_tree = ttk.Treeview(rpt_frame, columns=("client", "items", "total", "last", "orders", "avg"),
                            show="headings", height=12)
    rpt_tree.heading("client", text="Client")
    rpt_tree.heading("items",  text="Produse")
    rpt_tree.heading("total",  text="Total (RON)")
    rpt_tree.heading("last",   text="Ultima comandă")
    rpt_tree.heading("orders", text="# Comenzi")
    rpt_tree.heading("avg",    text="Ticket mediu (RON)")
    rpt_tree.column("client", width=220, anchor="w")
    rpt_tree.column("items",  width=90, anchor="center")
    rpt_tree.column("total",  width=110, anchor="e")
    rpt_tree.column("last",   width=160, anchor="w")
    rpt_tree.column("orders", width=100, anchor="center")
    rpt_tree.column("avg",    width=140, anchor="e")

    ysb = ttk.Scrollbar(rpt_frame, orient="vertical", command=rpt_tree.yview)
    xsb = ttk.Scrollbar(rpt_frame, orient="horizontal", command=rpt_tree.xview)
    rpt_tree.configure(yscroll=ysb.set, xscroll=xsb.set)
    rpt_tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=8)
    ysb.grid(row=0, column=1, sticky="ns", pady=8, padx=(0, 8))
    xsb.grid(row=1, column=0, sticky="ew", padx=(8, 8), pady=(0, 8))

    # dublu-click → deschide comenzile clientului
    def _on_client_double_click(_):
        sel = rpt_tree.focus()
        if not sel:
            return
        vals = rpt_tree.item(sel, "values") or []
        if not vals:
            return
        _open_client_orders(vals[0])
    rpt_tree.bind("<Double-1>", _on_client_double_click)

    # butoane raport
    rpt_btns = tk.Frame(root, bg=BG)
    rpt_btns.grid(row=3, column=0, columnspan=2, sticky="w", padx=12, pady=(6, 0))
    tk.Button(rpt_btns, text="🔄 Refresh raport", command=lambda: _load_report(),
              bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left")
    tk.Button(rpt_btns, text="📄 Export raport CSV (detaliat)",
              command=lambda: _export_report_csv_detailed(),
              bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left", padx=8)
    tk.Button(rpt_btns, text="📦 Deschide comenzile clientului selectat",
              command=lambda: (_open_client_orders(rpt_tree.item(rpt_tree.focus(), "values")[0])
                               if rpt_tree.focus() else messagebox.showwarning("Info", "Selectează un client.")),
              bg=ACCENT, fg="white", activebackground=ACCENT_HOVER)\
        .pack(side="left", padx=8)

    tk.Button(root, text="⛔ Închide", command=root.destroy,
              bg="#8e8e8e", fg="white", activebackground="#7a7a7a")\
        .grid(row=4, column=0, columnspan=2, pady=12)

    # ------- funcții raport -------
    def _load_report():
        rows = _read_aggregated_report()
        rpt_tree.delete(*rpt_tree.get_children())
        if not rows:
            rpt_tree.insert("", "end", values=("—", 0, "0.00", "—", 0, "0.00"))
            return
        for client, items, total, last_ts, orders_count, avg_ticket in rows:
            rpt_tree.insert("", "end",
                            values=(client, int(items), f"{float(total):.2f}",
                                    last_ts or "-", int(orders_count), f"{avg_ticket:.2f}"))

    def _export_report_csv_detailed():
        rows = _read_aggregated_report()
        if not rows:
            messagebox.showinfo("Info", "Nu există date de raport.")
            return
        ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile=f"Raport_Clienti_{ts}.csv", title="Salvează raportul (CSV)")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["client", "produse_total", "total_RON", "ultima_comanda_ts", "nr_comenzi", "ticket_mediu_RON"])
                for client, items, total, last_ts, orders_count, avg_ticket in rows:
                    w.writerow([client, int(items), f"{float(total):.2f}",
                                last_ts or "-", int(orders_count), f"{avg_ticket:.2f}"])
            messagebox.showinfo("Succes", f"Raport CSV salvat:\n{os.path.abspath(path)}")
        except Exception as e:
            messagebox.showerror("Eroare", f"Nu am putut salva fișierul CSV.\n{e}")

    # ------- fereastra cu comenzile unui client -------
    def _open_client_orders(username: str):
        # verific funcții necesare
        for fn in ("fetch_orders_by_username", "fetch_order_items", "update_order_status",
                   "update_order_totals", "delete_order_item", "replace_order_item_with_product",
                   "recalc_order_totals", "fetch_products", "fetch_order_header"):
            if not hasattr(db, fn):
                messagebox.showwarning("Funcții lipsă",
                                       "Lipsesc funcții în app.database pentru drill-down/edita comenzi.")
                return

        win = tk.Toplevel(root)
        win.title(f"Comenzi — {username}")
        win.geometry("980x620")
        win.configure(bg=BG)

        # Comenzi
        orders_frame = tk.LabelFrame(win, text="Comenzi", bg=CARD, fg=TEXT,
                                     highlightthickness=1, highlightbackground=BORDER)
        orders_frame.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        orders_tree = ttk.Treeview(
            orders_frame, columns=("id", "date", "subtotal", "tva", "total", "status"),
            show="headings", height=8
        )
        for col, text, anchor, width in [
            ("id", "ID", "center", 70),
            ("date", "Data", "w", 160),
            ("subtotal", "Subtotal", "e", 100),
            ("tva", "TVA", "e", 90),
            ("total", "Total", "e", 100),
            ("status", "Status", "w", 120),
        ]:
            orders_tree.heading(col, text=text)
            orders_tree.column(col, width=width, anchor=anchor)
        orders_tree.pack(fill="both", expand=True, padx=8, pady=6)

        # Articole
        items_frame = tk.LabelFrame(win, text="Articole comandă", bg=CARD, fg=TEXT,
                                    highlightthickness=1, highlightbackground=BORDER)
        items_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        items_tree = ttk.Treeview(
            items_frame,
            columns=("item_id", "product", "qty", "price_no_vat", "line_total_no_vat"),
            show="headings", height=8
        )
        for col, text, anchor, width in [
            ("item_id", "ID linie", "center", 80),
            ("product", "Produs", "w", 360),
            ("qty", "Cant", "center", 70),
            ("price_no_vat", "PU fără TVA", "e", 120),
            ("line_total_no_vat", "Total linie (fără TVA)", "e", 160),
        ]:
            items_tree.heading(col, text=text)
            items_tree.column(col, width=width, anchor=anchor)
        items_tree.pack(fill="both", expand=True, padx=8, pady=6)

        # Butoane acțiuni
        btns = tk.Frame(win, bg=BG); btns.pack(fill="x", padx=8, pady=(0, 8))
        tk.Button(btns, text="🔄 Refresh", command=lambda: load_orders(),
                  bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left")
        tk.Button(btns, text="📄 Export CSV (comenzile clientului)",
                  command=lambda: export_orders_csv(),
                  bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left", padx=6)
        tk.Button(btns, text="🗑 Șterge produs selectat",
                  command=lambda: delete_selected_item(),
                  bg=DANGER, fg="white", activebackground="#c94541").pack(side="left", padx=6)
        tk.Button(btns, text="🔁 Înlocuiește produs",
                  command=lambda: replace_selected_item(),
                  bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left", padx=6)
        tk.Button(btns, text="✅ Finalizează comanda (bon CSV)",
                  command=lambda: finalize_selected_order(),
                  bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="left", padx=6)
        tk.Button(btns, text="✏️ Editează total",
                  command=lambda: edit_selected_order(),
                  bg=ACCENT, fg="white", activebackground=ACCENT_HOVER).pack(side="right", padx=6)
        tk.Button(btns, text="🚫 Anulează comandă",
                  command=lambda: cancel_selected_order(),
                  bg=DANGER, fg="white", activebackground="#c94541").pack(side="right")

        def load_orders():
            orders_tree.delete(*orders_tree.get_children())
            try:
                orders = db.fetch_orders_by_username(username)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot încărca comenzile.\n{e}")
                return
            def _key(o): return o.get("date") or o.get("created_at") or ""
            for o in sorted(orders, key=_key, reverse=True):
                orders_tree.insert("", "end", iid=str(o["id"]),
                                   values=(o["id"], o.get("date") or o.get("created_at") or "-",
                                           f'{float(o.get("subtotal",0)):0.2f}',
                                           f'{float(o.get("tva",0)):0.2f}',
                                           f'{float(o.get("total",0)):0.2f}',
                                           o.get("status","—")))
            show_items_for_selection()

        def show_items_for_selection(*_):
            items_tree.delete(*items_tree.get_children())
            sel = orders_tree.focus()
            if not sel:
                return
            order_id = int(sel)
            try:
                items = db.fetch_order_items(order_id)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot încărca articolele.\n{e}")
                return
            for it in items:
                qty = int(it.get("qty", 0))
                price = float(it.get("price", 0))
                items_tree.insert("", "end", iid=str(it["id"]),
                                  values=(it["id"], it.get("name","-"), qty,
                                          f"{price:.2f}", f"{qty*price:.2f}"))

        def _refresh_main_report_safely():
            try:
                _load_report()
            except Exception:
                pass

        def recalc_and_reload(order_id: int):
            try:
                db.recalc_order_totals(order_id, TVA_RATE)
                load_orders()
                orders_tree.selection_set(str(order_id))
                orders_tree.focus(str(order_id))
                show_items_for_selection()
                _refresh_main_report_safely()
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu am putut recalcula totalurile.\n{e}")

        def cancel_selected_order():
            sel = orders_tree.focus()
            if not sel:
                messagebox.showwarning("Info", "Selectează o comandă.")
                return
            order_id = int(sel)
            if messagebox.askyesno("Confirmare", f"Sigur anulezi comanda #{order_id}?"):
                try:
                    db.update_order_status(order_id, "anulata")
                    recalc_and_reload(order_id)
                    messagebox.showinfo("Succes", f"Comanda #{order_id} a fost anulată.")
                except Exception as e:
                    messagebox.showerror("Eroare", f"Nu pot anula comanda.\n{e}")

        def edit_selected_order():
            sel = orders_tree.focus()
            if not sel:
                messagebox.showwarning("Info", "Selectează o comandă.")
                return
            order_id = int(sel)
            vals = orders_tree.item(sel, "values")
            cur_subtotal = float(vals[2]); cur_tva = float(vals[3]); cur_total = float(vals[4])

            dlg = tk.Toplevel(win); dlg.title(f"Editează total — #{order_id}"); dlg.geometry("320x200")
            tk.Label(dlg, text="Subtotal (fără TVA):").pack(anchor="w", padx=10, pady=(10, 2))
            e_sub = tk.Entry(dlg); e_sub.pack(fill="x", padx=10); e_sub.insert(0, f"{cur_subtotal:.2f}")

            tk.Label(dlg, text="TVA:").pack(anchor="w", padx=10, pady=(10, 2))
            e_tva = tk.Entry(dlg); e_tva.pack(fill="x", padx=10); e_tva.insert(0, f"{cur_tva:.2f}")

            tk.Label(dlg, text="Total (cu TVA):").pack(anchor="w", padx=10, pady=(10, 2))
            e_tot = tk.Entry(dlg); e_tot.pack(fill="x", padx=10); e_tot.insert(0, f"{cur_total:.2f}")

            def _save():
                try:
                    new_sub = float(e_sub.get()); new_tva = float(e_tva.get()); new_tot = float(e_tot.get())
                except ValueError:
                    messagebox.showerror("Eroare", "Valorile trebuie să fie numerice.")
                    return
                try:
                    db.update_order_totals(order_id, new_sub, new_tva, new_tot)
                    dlg.destroy(); load_orders(); _refresh_main_report_safely()
                    messagebox.showinfo("Succes", f"Comanda #{order_id} a fost actualizată.")
                except Exception as e:
                    messagebox.showerror("Eroare", f"Nu pot actualiza comanda.\n{e}")

            tk.Button(dlg, text="💾 Salvează", command=_save).pack(pady=12)

        def delete_selected_item():
            sel_order = orders_tree.focus()
            sel_item = items_tree.focus()
            if not sel_order or not sel_item:
                messagebox.showwarning("Info", "Selectează o comandă și un produs.")
                return
            order_id = int(sel_order); order_item_id = int(sel_item)
            if not messagebox.askyesno("Confirmare", "Ștergi produsul selectat din comandă?"):
                return
            try:
                db.delete_order_item(order_item_id)
                recalc_and_reload(order_id)
                messagebox.showinfo("Succes", "Produs șters. Totalurile refăcute.")
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot șterge produsul.\n{e}")

        def replace_selected_item():
            sel_order = orders_tree.focus()
            sel_item = items_tree.focus()
            if not sel_order or not sel_item:
                messagebox.showwarning("Info", "Selectează o comandă și un produs.")
                return
            order_id = int(sel_order); order_item_id = int(sel_item)

            dlg = tk.Toplevel(win); dlg.title("Înlocuiește produs"); dlg.geometry("420x220")
            tk.Label(dlg, text="Produs nou:").pack(anchor="w", padx=10, pady=(10, 2))
            try:
                prods = db.fetch_products(only_available=True)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot încărca produsele.\n{e}"); dlg.destroy(); return
            display_list = [f"{p['name']} ({p['category']}) — {p['price']:.2f} RON" for p in prods]
            id_by_index = {i: prods[i]["id"] for i in range(len(prods))}
            combo_new = ttk.Combobox(dlg, values=display_list, state="readonly")
            combo_new.pack(fill="x", padx=10)
            if display_list: combo_new.current(0)

            tk.Label(dlg, text="Cantitate nouă (opțional):").pack(anchor="w", padx=10, pady=(8, 2))
            qty_entry = tk.Entry(dlg); qty_entry.pack(fill="x", padx=10); qty_entry.insert(0, "")

            def _do_replace():
                idx = combo_new.current()
                if idx < 0:
                    messagebox.showwarning("Info", "Alege un produs nou."); return
                new_pid = id_by_index[idx]
                new_qty = None
                txt = qty_entry.get().strip()
                if txt:
                    try:
                        new_qty = int(txt)
                        if new_qty <= 0: raise ValueError
                    except Exception:
                        messagebox.showerror("Eroare", "Cantitatea trebuie să fie întreg pozitiv."); return
                try:
                    db.replace_order_item_with_product(order_item_id, new_pid, new_qty=new_qty)
                    recalc_and_reload(order_id)
                    messagebox.showinfo("Succes", "Produs înlocuit. Totalurile refăcute."); dlg.destroy()
                except Exception as e:
                    messagebox.showerror("Eroare", f"Nu pot înlocui produsul.\n{e}")

            ttk.Button(dlg, text="💾 Înlocuiește", command=_do_replace).pack(pady=12)

        def export_orders_csv():
            try:
                orders = db.fetch_orders_by_username(username)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot încărca comenzile pentru export.\n{e}")
                return
            ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                                initialfile=f"Comenzi_{username}_{ts}.csv",
                                                title="Salvează comenzile clientului (CSV)")
            if not path:
                return
            try:
                with open(path, "w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(["order_id", "date", "status", "subtotal", "tva", "total",
                                "item_id", "item_name", "qty", "pu_fara_tva", "line_total_fara_tva"])
                    for o in orders:
                        order_id = o["id"]
                        date_val = o.get("date") or o.get("created_at") or "-"
                        try:
                            items = db.fetch_order_items(order_id)
                        except Exception:
                            items = []
                        if not items:
                            w.writerow([order_id, date_val, o.get("status","—"),
                                        f'{float(o.get("subtotal",0)):0.2f}',
                                        f'{float(o.get("tva",0)):0.2f}',
                                        f'{float(o.get("total",0)):0.2f}',
                                        "-", "-", 0, f"{0.00:.2f}", f"{0.00:.2f}"])
                        else:
                            for it in items:
                                qty = int(it.get("qty", 0)); price = float(it.get("price", 0))
                                w.writerow([order_id, date_val, o.get("status","—"),
                                            f'{float(o.get("subtotal",0)):0.2f}',
                                            f'{float(o.get("tva",0)):0.2f}',
                                            f'{float(o.get("total",0)):0.2f}',
                                            it.get("id","-"), it.get("name","-"), qty,
                                            f"{price:.2f}", f"{qty*price:.2f}"])
                messagebox.showinfo("Succes", f"CSV salvat: {os.path.abspath(path)}")
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu am putut salva CSV-ul.\n{e}")

        def finalize_selected_order():
            """Recalculează, marchează 'finalizata' și generează BON CSV în bonuri_finale/."""
            sel = orders_tree.focus()
            if not sel:
                messagebox.showwarning("Info", "Selectează o comandă."); return
            order_id = int(sel)

            # 1) recalcul
            try:
                db.recalc_order_totals(order_id, TVA_RATE)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu am putut recalcula totalurile.\n{e}"); return

            # 2) status
            try:
                db.update_order_status(order_id, "finalizata")
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu pot marca drept finalizată.\n{e}"); return

            # 3) bon CSV
            try:
                hdr = db.fetch_order_header(order_id)   # id, client_username, created_at, subtotal, tva, total, status
                items = db.fetch_order_items(order_id)
                os.makedirs("bonuri_finale", exist_ok=True)
                ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                safe_user = (hdr.get("client_username") or username).replace("/", "_").replace("\\", "_")
                fname = f"bonuri_finale/bon_{safe_user}_{order_id}_{ts}.csv"
                with open(fname, "w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(["HOUSE OF CARMEL — BON FINAL"])
                    w.writerow(["Comandă ID", order_id])
                    w.writerow(["Client", safe_user])
                    w.writerow(["Data", hdr.get("created_at", "-")])
                    w.writerow([])
                    w.writerow(["Produs", "Cant", "PU fără TVA", "Total linie (fără TVA)"])
                    for it in items:
                        qty = int(it.get("qty", 0)); price = float(it.get("price", 0))
                        w.writerow([it.get("name","-"), qty, f"{price:.2f}", f"{qty*price:.2f}"])
                    w.writerow([])
                    w.writerow(["Subtotal", f"{float(hdr.get('subtotal',0)):.2f}"])
                    w.writerow(["TVA", f"{float(hdr.get('tva',0)):.2f}"])
                    w.writerow(["TOTAL (cu TVA)", f"{float(hdr.get('total',0)):.2f}"])
                    w.writerow(["Status", hdr.get("status","-")])
                messagebox.showinfo("Succes", f"✅ Bon final generat:\n{os.path.abspath(fname)}")
                recalc_and_reload(order_id)
            except Exception as e:
                messagebox.showerror("Eroare", f"Nu am putut salva bonul CSV.\n{e}")

        orders_tree.bind("<<TreeviewSelect>>", show_items_for_selection)
        load_orders()

    # init
    refresh_client_list(client_listbox)
    _load_report()

    # IMPORTANT: nu rulăm mainloop aici; returnăm fereastra pentru managerul din portal.
    return root
