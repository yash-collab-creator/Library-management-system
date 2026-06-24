"""
ui/widgets.py
-------------
Small reusable widgets used across multiple screens, so each page file
stays focused on layout/logic rather than boilerplate widget setup.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import COLORS


class StatCard(ttk.Frame):
    """A small KPI card used on the dashboards, e.g. 'Total Books: 120'."""

    def __init__(self, parent, label, value, accent=None, **kwargs):
        super().__init__(parent, style="Card.TFrame", padding=16, **kwargs)
        accent = accent or COLORS["accent"]

        bar = tk.Frame(self, bg=accent, width=4)
        bar.pack(side="left", fill="y")

        text_frame = ttk.Frame(self, style="Card.TFrame")
        text_frame.pack(side="left", fill="both", expand=True, padx=(12, 0))

        self.value_label = ttk.Label(text_frame, text=str(value), style="StatValue.TLabel")
        self.value_label.pack(anchor="w")
        ttk.Label(text_frame, text=label, style="StatLabel.TLabel").pack(anchor="w")

    def set_value(self, value):
        self.value_label.config(text=str(value))


class DataTable(ttk.Frame):
    """
    A Treeview wrapper that takes (columns, widths) and exposes
    .load(rows) to repopulate it from a list of dicts.
    """

    def __init__(self, parent, columns, widths=None, height=12, **kwargs):
        super().__init__(parent, **kwargs)
        self.columns = columns
        widths = widths or [120] * len(columns)

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            container, columns=columns, show="headings", height=height
        )
        for col, w in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")

        vsb = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        # tag colors for highlighting overdue / due-soon rows
        self.tree.tag_configure("overdue", background="#fed7d7")
        self.tree.tag_configure("due_soon", background="#feebc8")
        self.tree.tag_configure("ok", background="white")

    def load(self, rows, row_to_values, row_tag=None):
        """
        rows: list of dict
        row_to_values: function(row) -> tuple of values matching self.columns
        row_tag: optional function(row) -> tag name for color coding
        """
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            values = row_to_values(row)
            tag = row_tag(row) if row_tag else ""
            self.tree.insert("", "end", values=values, tags=(tag,) if tag else ())

    def get_selected_index(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.index(sel[0])

    def clear(self):
        self.tree.delete(*self.tree.get_children())


def labeled_entry(parent, label_text, row, column=0, show=None, width=28, columnspan=1):
    """Helper to place a Label + Entry pair on a grid and return the Entry widget."""
    ttk.Label(parent, text=label_text).grid(row=row, column=column, sticky="w", pady=6, padx=(0, 8))
    entry = ttk.Entry(parent, width=width, show=show)
    entry.grid(row=row, column=column + 1, sticky="we", pady=6, columnspan=columnspan)
    return entry


def info(title, message):
    messagebox.showinfo(title, message)


def error(title, message):
    messagebox.showerror(title, message)


def warning(title, message):
    messagebox.showwarning(title, message)


def confirm(title, message) -> bool:
    return messagebox.askyesno(title, message)
