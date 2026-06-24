"""
ui/styles.py
------------
Centralised ttk styling so every screen looks consistent without
repeating style code. Call apply_styles(root) once, right after the
root Tk window is created.
"""

import tkinter as tk
from tkinter import ttk

from config import COLORS


def apply_styles(root: tk.Tk):
    root.configure(bg=COLORS["bg"])

    style = ttk.Style(root)
    # 'clam' theme takes background/foreground overrides well across platforms
    style.theme_use("clam")

    style.configure(
        "TFrame", background=COLORS["bg"]
    )
    style.configure(
        "Card.TFrame", background=COLORS["card_bg"], relief="flat"
    )
    style.configure(
        "TLabel", background=COLORS["bg"], foreground=COLORS["text"], font=("Segoe UI", 10)
    )
    style.configure(
        "Card.TLabel", background=COLORS["card_bg"], foreground=COLORS["text"], font=("Segoe UI", 10)
    )
    style.configure(
        "Heading.TLabel", background=COLORS["bg"], foreground=COLORS["primary"],
        font=("Segoe UI", 18, "bold")
    )
    style.configure(
        "SubHeading.TLabel", background=COLORS["bg"], foreground=COLORS["muted"],
        font=("Segoe UI", 11)
    )
    style.configure(
        "StatValue.TLabel", background=COLORS["card_bg"], foreground=COLORS["primary"],
        font=("Segoe UI", 22, "bold")
    )
    style.configure(
        "StatLabel.TLabel", background=COLORS["card_bg"], foreground=COLORS["muted"],
        font=("Segoe UI", 10)
    )

    style.configure(
        "Primary.TButton", background=COLORS["accent"], foreground="white",
        font=("Segoe UI", 10, "bold"), padding=8, borderwidth=0
    )
    style.map("Primary.TButton", background=[("active", COLORS["primary_light"])])

    style.configure(
        "Danger.TButton", background=COLORS["danger"], foreground="white",
        font=("Segoe UI", 10, "bold"), padding=6, borderwidth=0
    )
    style.map("Danger.TButton", background=[("active", "#9b2c2c")])

    style.configure(
        "Success.TButton", background=COLORS["success"], foreground="white",
        font=("Segoe UI", 10, "bold"), padding=6, borderwidth=0
    )
    style.map("Success.TButton", background=[("active", "#276749")])

    style.configure(
        "Sidebar.TFrame", background=COLORS["primary"]
    )
    style.configure(
        "Sidebar.TButton", background=COLORS["primary"], foreground="white",
        font=("Segoe UI", 11), padding=10, borderwidth=0, anchor="w"
    )
    style.map(
        "Sidebar.TButton",
        background=[("active", COLORS["primary_light"])],
    )
    style.configure(
        "SidebarActive.TButton", background=COLORS["accent"], foreground="white",
        font=("Segoe UI", 11, "bold"), padding=10, borderwidth=0, anchor="w"
    )

    style.configure(
        "Treeview", background="white", fieldbackground="white",
        foreground=COLORS["text"], rowheight=28, font=("Segoe UI", 10)
    )
    style.configure(
        "Treeview.Heading", background=COLORS["primary"], foreground="white",
        font=("Segoe UI", 10, "bold")
    )
    style.map("Treeview", background=[("selected", COLORS["accent"])])

    style.configure("TEntry", padding=6)
    style.configure("TCombobox", padding=6)
    style.configure("TNotebook", background=COLORS["bg"])
    style.configure("TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10, "bold"))

    return style
