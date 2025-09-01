# app/theme.py
import tkinter as tk
from tkinter import ttk

# Paleta unică – caramel & coffee
PALETTE = {
    "BG":           "#f4e3c1",  # latte/caramel deschis (fundal)
    "CARD":         "#fff7e9",  # crem cald (carduri)
    "TEXT":         "#4b2e2e",  # espresso (text)
    "MUTED":        "#7a5c4d",  # hint
    "ACCENT":       "#d4a373",  # caramel auriu (butoane/accent)
    "ACCENT_HOVER": "#c08457",  # hover
    "BORDER":       "#e3caa5",  # contur fin
    "DANGER":       "#d9534f",  # roșu discret (acțiuni destructive)
}


def apply_caramel(root) -> dict:
    """
    Aplică stilurile ttk pe baza paletei și setează fundalul ferestrei.
    Returnează paleta ca dict pentru folosire cu widget-urile tk clasice.
    """
    colors = PALETTE.copy()

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        # dacă tema nu există pe platformă, continuăm cu cea curentă
        pass

    # Fundal fereastră
    root.configure(bg=colors["BG"])

    # --------- Frame-uri & LabelFrame-uri ---------
    style.configure("BG.TFrame", background=colors["BG"])
    style.configure("Card.TFrame", background=colors["CARD"])

    style.configure(
        "Card.TLabelframe",
        background=colors["CARD"],
        foreground=colors["TEXT"],
        bordercolor=colors["BORDER"],
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=colors["CARD"],
        foreground=colors["TEXT"],
    )

    # --------- Labeluri ---------
    style.configure("TLabel", background=colors["CARD"], foreground=colors["TEXT"])
    style.configure("Title.TLabel", background=colors["BG"], foreground=colors["TEXT"], font=("Segoe UI", 18, "bold"))
    style.configure("Hint.TLabel", background=colors["BG"], foreground=colors["MUTED"], font=("Segoe UI", 10))
    style.configure("CardTitle.TLabel", background=colors["CARD"], foreground=colors["TEXT"], font=("Segoe UI", 12, "bold"))
    style.configure("CardHint.TLabel", background=colors["CARD"], foreground=colors["MUTED"], font=("Segoe UI", 9))
    style.configure("Error.TLabel", background=colors["CARD"], foreground="#b94a48", font=("Segoe UI", 9))

    # --------- Entry / Combobox ---------
    # notă: unele opțiuni vizuale depind de tema 'clam'
    style.configure(
        "TEntry",
        fieldbackground="#fffdf7",
        foreground=colors["TEXT"],
        bordercolor=colors["BORDER"],
        lightcolor=colors["BORDER"],
        darkcolor=colors["BORDER"],
        insertcolor=colors["TEXT"],
    )
    style.map("TEntry", bordercolor=[("focus", colors["ACCENT"])])

    style.configure(
        "TCombobox",
        fieldbackground="#fffdf7",
        foreground=colors["TEXT"],
        bordercolor=colors["BORDER"],
    )

    # --------- Butoane ---------
    # folosim același aspect pentru TButton, Login.TButton și Mgr.TButton
    for btn_style in ("TButton", "Login.TButton", "Mgr.TButton"):
        style.configure(
            btn_style,
            padding=8 if btn_style != "Login.TButton" else 10,
            background=colors["ACCENT"],
            foreground="white",
        )
        style.map(
            btn_style,
            background=[("active", colors["ACCENT_HOVER"]), ("pressed", "#b37c44")],
            foreground=[("disabled", "#dddddd")],
        )

    # --------- Treeview ---------
    style.configure(
        "Treeview",
        background="#fffdf7",
        fieldbackground="#fffdf7",
        foreground=colors["TEXT"],
        bordercolor=colors["BORDER"],
        rowheight=22,
    )
    style.configure(
        "Treeview.Heading",
        background=colors["CARD"],
        foreground=colors["TEXT"],
        bordercolor=colors["BORDER"],
    )
    # selecția să fie lizibilă pe tema caramel
    style.map(
        "Treeview",
        background=[("selected", colors["ACCENT"])],
        foreground=[("selected", "white")],
    )

    return colors


def soft_background(parent, colors: dict):
    """
    Desenează un fundal discret cu „pete” calde (cappuccino).
    Îl poziționează pe toată fereastra. Returnează canvasul pentru referință.
    Important: apelează această funcție ÎNAINTE de a crea restul conținutului,
    ca restul widget-urilor să fie deasupra canvasului.
    """
    c = tk.Canvas(parent, bg=colors["BG"], highlightthickness=0, borderwidth=0)
    c.place(relx=0, rely=0, relwidth=1, relheight=1)

    # Pete calde, foarte subtile (nu acoperă conținutul, fiind create înaintea lui)
    c.create_oval(-260, -180, 220, 300, fill="#f8e9cd", outline="")
    c.create_oval(520, 260, 1000, 700, fill="#f2d7b0", outline="")
    return c
