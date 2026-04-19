import tkinter as tk
from tkinter import ttk
from tkinter import messagebox


class SecondWindow:

    def __init__(self):
        self.win = tk.Toplevel()
        self.win.title("Second Window")

        ttk.Label(self.win, text="This is the second window of\
                   the monitoring station GUi").grid(row=0, column=0)

    def close_cmd(self):
        self.win.destroy()