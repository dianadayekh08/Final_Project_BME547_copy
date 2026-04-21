import tkinter as tk
from tkinter import ttk


class ThirdWindow:

    def __init__(self):
        self.win = tk.Toplevel()
        self.win.title("Third Window")

        ttk.Label(self.win, text="This is Window 3").grid(row=0, column=0)

        ttk.Button(self.win, text="Close",
                   command=self.close_cmd).grid(row=1, column=0)

    def close_cmd(self):
        self.win.destroy()