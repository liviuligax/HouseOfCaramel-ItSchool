# app/login.py
import tkinter as tk
from tkinter import ttk, messagebox
from app.database import init_db, verify_login
from app.admin_panel import open_admin_panel
from app.main_window import open_client_window
from app.theme import apply_caramel, soft_background  # 🔗 tema unificată

APP = "House of Caramel"

# ---------- Helpers UI ----------
def set_placeholder(entry: ttk.Entry, text: str):
    def on_focus_in(_):
        if entry.get() == text:
            entry.delete(0, tk.END)
    def on_focus_out(_):
        if not entry.get().strip():
            entry.insert(0, text)
    entry.insert(0, text)
    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

def toggle_eye(entry: ttk.Entry, var: tk.BooleanVar, btn: ttk.Button):
    entry.config(show="" if var.get() else "•")
    btn.config(text="🙈" if var.get() else "👁")

class WindowRegistry:
    """Evidență ferestre Toplevel deschise (Admin/Client)."""
    def __init__(self, root):
        self.root = root
        self._wins = {}   # key(int) -> {"win": win, "title": str, "role": str, "owner": str}

    def add(self, win: tk.Toplevel, role: str, owner: str):
        if not isinstance(win, tk.Toplevel):
            return
        key = id(win)
        self._wins[key] = {
            "win": win,
            "title": win.title() or f"{role} — {owner}",
            "role": role,
            "owner": owner,
        }
        def _on_close():
            try:
                win.destroy()
            finally:
                self._wins.pop(key, None)
        win.protocol("WM_DELETE_WINDOW", _on_close)

    def list(self):
        dead = [k for k, v in self._wins.items() if not v["win"].winfo_exists()]
        for k in dead:
            self._wins.pop(k, None)
        return list(self._wins.items())

    def bring_to_front(self, keys):
        for k in keys:
            v = self._wins.get(k)
            if v and v["win"].winfo_exists():
                v["win"].deiconify()
                v["win"].lift()
                try:
                    v["win"].focus_force()
                except Exception:
                    pass

    def close(self, keys):
        for k in keys:
            v = self._wins.pop(k, None)
            if v and v["win"].winfo_exists():
                try:
                    v["win"].destroy()
                except Exception:
                    pass

    def close_all(self):
        self.close(list(self._wins.keys()))

def open_window_manager(parent, registry: WindowRegistry):
    """Dialog pentru administrarea ferestrelor deschise."""
    dlg = tk.Toplevel(parent)
    dlg.title("Ferestre deschise")
    dlg.geometry("560x380")
    dlg.transient(parent)
    dlg.grab_set()

    cols = ("role", "owner", "title")
    tree = ttk.Treeview(dlg, columns=cols, show="headings", height=12)
    tree.heading("role", text="Rol")
    tree.heading("owner", text="Utilizator")
    tree.heading("title", text="Titlu fereastră")
    tree.column("role", width=90, anchor="center")
    tree.column("owner", width=140, anchor="center")
    tree.column("title", width=300, anchor="w")
    tree.pack(fill="both", expand=True, padx=8, pady=8)

    def refresh():
        tree.delete(*tree.get_children())
        for key, info in registry.list():
            tree.insert("", "end", iid=str(key), values=(info["role"], info["owner"], info["title"]))

    def selected_keys():
        return [int(i) for i in tree.selection()]

    btns = ttk.Frame(dlg); btns.pack(fill="x", padx=8, pady=(0, 8))
    ttk.Button(btns, text="Adu în față",
               command=lambda: registry.bring_to_front(selected_keys())).pack(side="left")
    ttk.Button(btns, text="Închide selectate",
               command=lambda: (registry.close(selected_keys()), refresh())).pack(side="left", padx=6)
    ttk.Button(btns, text="Închide toate",
               command=lambda: (registry.close_all(), refresh())).pack(side="left", padx=6)
    ttk.Button(btns, text="Reîmprospătează", command=refresh).pack(side="right")

    tree.bind("<Double-1>", lambda _e: registry.bring_to_front(selected_keys()))
    refresh()

def start_login():
    # Inițializează DB (creează tabele + seed dacă lipsesc)
    init_db()

    root = tk.Tk()
    root.title(f"{APP} — Portal")
    root.geometry("860x500")
    root.minsize(820, 460)

    registry = WindowRegistry(root)

    # 🔗 Tema unificată Caramel & Coffee
    colors = apply_caramel(root)
    soft_background(root, colors)

    # ====== Header ======
    header = ttk.Frame(root, style="BG.TFrame", padding=(12, 10))
    header.pack(fill="x")
    ttk.Label(header, text=f"🏠 {APP}", style="Title.TLabel").pack(anchor="center")
    ttk.Label(header,
              text="Deschide ferestre Admin și Client în paralel. Portalul rămâne deschis.",
              style="Hint.TLabel").pack(anchor="center", pady=(2, 0))

    # Toolbar
    toolbar = ttk.Frame(root, style="BG.TFrame", padding=(12, 0))
    toolbar.pack(fill="x")
    ttk.Button(toolbar, text="🔎 Ferestre deschise…",
               style="TButton",
               command=lambda: open_window_manager(root, registry)).pack(side="left")
    ttk.Button(toolbar, text="✖ Închide toate ferestrele",
               style="TButton",
               command=registry.close_all).pack(side="left", padx=(8, 0))

    # ====== Conținut (card) ======
    container = ttk.Frame(root, style="BG.TFrame", padding=12)
    container.pack(fill="both", expand=True)

    # umbră subtilă (offset)
    shadow = ttk.Frame(container, style="Card.TFrame")
    shadow.place(relx=0.5, rely=0.5, anchor="c", width=760, height=340, x=3, y=3)

    card = ttk.Frame(container, style="Card.TFrame")
    card.place(relx=0.5, rely=0.5, anchor="c", width=760, height=340)

    # layout pe card
    card.grid_columnconfigure(0, weight=1, uniform="col")
    card.grid_columnconfigure(1, weight=1, uniform="col")
    for r in range(5):
        card.grid_rowconfigure(r, weight=0)
    card.grid_rowconfigure(4, weight=1)

    # titluri mici pe card
    ttk.Label(card, text="Admin", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w", padx=18, pady=(16, 6))
    ttk.Label(card, text="Client", style="CardTitle.TLabel").grid(row=0, column=1, sticky="w", padx=18, pady=(16, 6))
    ttk.Label(card, text="Folosește user/parolă. Enter pentru login. 👁 arată/ascunde parola.",
              style="CardHint.TLabel").grid(row=1, column=0, columnspan=2, sticky="w", padx=18, pady=(0, 4))

    # ====== Panou Admin ======
    admin_box = ttk.Frame(card, style="Card.TFrame", padding=(18, 6))
    admin_box.grid(row=2, column=0, sticky="nsew")

    ttk.Label(admin_box, text="User", style="CardHint.TLabel").grid(row=0, column=0, sticky="w")
    a_user = ttk.Entry(admin_box, width=28)
    a_user.grid(row=1, column=0, sticky="ew", pady=(2, 6))
    set_placeholder(a_user, "admin")

    ttk.Label(admin_box, text="Parolă", style="CardHint.TLabel").grid(row=2, column=0, sticky="w")
    a_pass_var = tk.StringVar()
    a_pass = ttk.Entry(admin_box, show="•", width=28, textvariable=a_pass_var)
    a_pass.grid(row=3, column=0, sticky="ew", pady=(2, 0))
    a_show = tk.BooleanVar(value=False)
    a_eye = ttk.Button(admin_box, text="👁", width=3,
                       command=lambda: (a_show.set(not a_show.get()), toggle_eye(a_pass, a_show, a_eye)))
    a_eye.place(in_=a_pass, relx=1.0, x=-4, rely=0.5, y=0, anchor="e")

    a_caps = ttk.Label(admin_box, text="", style="Error.TLabel")
    a_caps.grid(row=4, column=0, sticky="w", pady=(2, 0))

    a_err = ttk.Label(admin_box, text="", style="Error.TLabel")
    a_err.grid(row=5, column=0, sticky="w", pady=(2, 0))

    a_btn = ttk.Button(admin_box, text="Intră ca Admin", style="TButton")
    a_btn.grid(row=6, column=0, sticky="ew", pady=(10, 4))

    # ====== Panou Client ======
    client_box = ttk.Frame(card, style="Card.TFrame", padding=(18, 6))
    client_box.grid(row=2, column=1, sticky="nsew")

    ttk.Label(client_box, text="User", style="CardHint.TLabel").grid(row=0, column=0, sticky="w")
    c_user = ttk.Entry(client_box, width=28)
    c_user.grid(row=1, column=0, sticky="ew", pady=(2, 6))
    set_placeholder(c_user, "ex: nume_client")

    ttk.Label(client_box, text="Parolă", style="CardHint.TLabel").grid(row=2, column=0, sticky="w")
    c_pass_var = tk.StringVar()
    c_pass = ttk.Entry(client_box, show="•", width=28, textvariable=c_pass_var)
    c_pass.grid(row=3, column=0, sticky="ew", pady=(2, 0))
    c_show = tk.BooleanVar(value=False)
    c_eye = ttk.Button(client_box, text="👁", width=3,
                       command=lambda: (c_show.set(not c_show.get()), toggle_eye(c_pass, c_show, c_eye)))
    c_eye.place(in_=c_pass, relx=1.0, x=-4, rely=0.5, y=0, anchor="e")

    c_caps = ttk.Label(client_box, text="", style="Error.TLabel")
    c_caps.grid(row=4, column=0, sticky="w", pady=(2, 0))

    c_err = ttk.Label(client_box, text="", style="Error.TLabel")
    c_err.grid(row=5, column=0, sticky="w", pady=(2, 0))

    c_btn = ttk.Button(client_box, text="Intră ca Client", style="TButton")
    c_btn.grid(row=6, column=0, sticky="ew", pady=(10, 4))

    # ====== Logica ======
    def validate_buttons(*_):
        # activează butoanele doar când câmpurile sunt completate
        a_ok = bool(a_user.get().strip()) and bool(a_pass.get().strip())   # ← permite 'admin'
        c_ok = c_user.get().strip() not in ("", "ex: nume_client") and bool(c_pass.get().strip())
        a_btn.state(["!disabled"] if a_ok else ["disabled"])
        c_btn.state(["!disabled"] if c_ok else ["disabled"])

    def check_caps(entry: ttk.Entry, label: ttk.Label):
        txt = entry.get()
        label.config(text="Caps Lock activ?" if txt.isalpha() and txt.isupper() else "")

    a_pass_var.trace_add("write", lambda *_: (validate_buttons(), check_caps(a_pass, a_caps)))
    c_pass_var.trace_add("write", lambda *_: (validate_buttons(), check_caps(c_pass, c_caps)))
    a_user.bind("<KeyRelease>", lambda _e: validate_buttons())
    c_user.bind("<KeyRelease>", lambda _e: validate_buttons())
    validate_buttons()

    def do_admin_login():
        u, p = a_user.get().strip(), a_pass.get().strip()
        if not u or not p:   # ← eliminat blocajul pentru 'admin'
            a_err.config(text="Completează user și parolă.")
            return
        acc = verify_login(u, p)
        if not acc or acc["role"] != "admin":
            a_err.config(text="Date incorecte sau rol invalid.")
            return
        a_err.config(text="")
        win = open_admin_panel(current_user=u, parent=root)
        if isinstance(win, tk.Toplevel):
            registry.add(win, role="admin", owner=u)

    def do_client_login():
        u, p = c_user.get().strip(), c_pass.get().strip()
        if not u or not p or u == "ex: nume_client":
            c_err.config(text="Completează user și parolă.")
            return
        acc = verify_login(u, p)
        if not acc or acc["role"] != "client":
            c_err.config(text="Date incorecte sau rol invalid.")
            return
        c_err.config(text="")
        win = open_client_window(current_user=u, parent=root)
        if isinstance(win, tk.Toplevel):
            registry.add(win, role="client", owner=u)

    a_btn.config(command=do_admin_login)
    c_btn.config(command=do_client_login)

    # Enter pe câmpuri
    a_user.bind("<Return>", lambda _e: do_admin_login())
    a_pass.bind("<Return>", lambda _e: do_admin_login())
    c_user.bind("<Return>", lambda _e: do_client_login())
    c_pass.bind("<Return>", lambda _e: do_client_login())

    root.mainloop()

if __name__ == "__main__":
    start_login()
