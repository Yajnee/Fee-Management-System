import tkinter as tk
from tkinter import ttk, messagebox
import pymysql


class FeeManagement:
    def __init__(self, root):
        self.root = root
        self.root.title("Fee Management System")

        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+0+0")

        # ================= THEME =================
        BG = "#f1f3f6"
        CARD_BG = "#ffffff"
        PRIMARY = "#2563eb"
        PRIMARY_HOVER = "#1e40af"
        SECONDARY = "#0f172a"
        TEXT = "#0f172a"
        MUTED = "#6b7280"
        BORDER = "#e5e7eb"

        self.root.configure(bg=BG)

        # ================= HEADER =================
        header = tk.Frame(root, bg=SECONDARY, height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Fee Management System",
            bg=SECONDARY,
            fg="white",
            font=("Segoe UI", 22, "bold")
        ).pack(side="left", padx=40, pady=18)

        # ================= LEFT CARD =================
        left = tk.Frame(
            root,
            bg=CARD_BG,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        left.place(x=60, y=120, width=380, height=460)

        tk.Label(
            left, text="Roll Number",
            bg=CARD_BG, fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20, pady=(30, 6))

        self.roll_entry = self.styled_entry(left, "Enter Roll Number")
        self.roll_entry.pack(fill="x", padx=20, ipady=8)

        tk.Label(
            left, text="Fee Amount",
            bg=CARD_BG, fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20, pady=(20, 6))

        self.fee_entry = self.styled_entry(left, "Enter Amount")
        self.fee_entry.pack(fill="x", padx=20, ipady=8)

        # Submit button
        self.submit_btn = tk.Button(
            left,
            text="Submit Payment",
            command=self.submit_fee,
            bg=PRIMARY,
            fg="white",
            font=("Segoe UI", 11, "bold"),
            bd=0,
            cursor="hand2",
            activebackground=PRIMARY_HOVER
        )
        self.submit_btn.pack(fill="x", padx=20, pady=(30, 12), ipady=10)
        self.add_hover(self.submit_btn, PRIMARY_HOVER, PRIMARY)

        # Show all button
        show_btn = tk.Button(
            left,
            text="View All Records",
            command=self.show_all,
            bg="#e5e7eb",
            fg=TEXT,
            font=("Segoe UI", 11),
            bd=0,
            cursor="hand2",
            activebackground="#d1d5db"
        )
        show_btn.pack(fill="x", padx=20, ipady=10)

        # ================= RIGHT CARD =================
        right = tk.Frame(
            root,
            bg=CARD_BG,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        right.place(x=480, y=120, width=820, height=460)

        tk.Label(
            right,
            text="Fee Records",
            bg=CARD_BG,
            fg=TEXT,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        # ================= TABLE =================
        style = ttk.Style()
        style.theme_use("default")

        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=30,
            background="white",
            fieldbackground="white",
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#f3f4f6",
            foreground=TEXT
        )
        style.map("Treeview", background=[("selected", "#dbeafe")])

        table_frame = tk.Frame(right, bg=CARD_BG)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        scroll_y = tk.Scrollbar(table_frame, orient="vertical")
        scroll_y.pack(side="right", fill="y")

        self.table = ttk.Treeview(
            table_frame,
            columns=("roll", "name", "total", "paid", "remaining"),
            show="headings",
            yscrollcommand=scroll_y.set
        )
        scroll_y.config(command=self.table.yview)

        for col, txt in zip(
            ("roll", "name", "total", "paid", "remaining"),
            ("ROLL", "NAME", "TOTAL FEE", "PAID", "REMAINING")
        ):
            self.table.heading(col, text=txt)
            self.table.column(col, anchor="center", width=150)

        self.table.pack(fill="both", expand=True)

    # ================= UTILITIES =================
    def styled_entry(self, parent, placeholder):
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            bd=0,
            highlightthickness=1,
            highlightbackground="#e5e7eb",
            highlightcolor="#2563eb"
        )
        entry.insert(0, placeholder)
        entry.bind("<FocusIn>", lambda e: self.clear_placeholder(entry, placeholder))
        return entry

    def clear_placeholder(self, entry, text):
        if entry.get() == text:
            entry.delete(0, tk.END)

    def add_hover(self, widget, hover_bg, normal_bg):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover_bg))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal_bg))

    # ================= DATABASE =================
    def db_connect(self):
        return pymysql.connect(
            host="localhost",
            user="root",
            password="1234",
            database="fee_db"
        )

    # ================= SHOW SINGLE =================
    def show_single(self, roll):
        con = cur = None
        try:
            con = self.db_connect()
            cur = con.cursor()
            cur.execute("SELECT * FROM fee WHERE rollNo=%s", (roll,))
            row = cur.fetchone()

            self.table.delete(*self.table.get_children())
            if row:
                self.table.insert("", tk.END, values=row)

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            if cur: cur.close()
            if con: con.close()

    # ================= SUBMIT FEE =================
    def submit_fee(self):
        if not self.roll_entry.get().isdigit() or not self.fee_entry.get().isdigit():
            messagebox.showerror("Error", "Enter valid numeric values")
            return

        roll = int(self.roll_entry.get())
        fee = int(self.fee_entry.get())
        self.submit_btn.config(state="disabled")

        con = cur = None
        try:
            con = self.db_connect()
            cur = con.cursor()

            cur.execute(
                "SELECT name, paid_fee, remaining FROM fee WHERE rollNo=%s",
                (roll,)
            )
            row = cur.fetchone()

            if not row:
                messagebox.showerror("Error", "Roll number not found")
                return

            if fee <= 0 or fee > row[2]:
                messagebox.showerror("Error", "Invalid fee amount")
                return

            cur.execute(
                "UPDATE fee SET paid_fee=%s, remaining=%s WHERE rollNo=%s",
                (row[1] + fee, row[2] - fee, roll)
            )
            con.commit()

            messagebox.showinfo("Success", f"Payment recorded for {row[0]}")
            self.show_single(roll)

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cur: cur.close()
            if con: con.close()
            self.roll_entry.delete(0, tk.END)
            self.fee_entry.delete(0, tk.END)
            self.submit_btn.config(state="normal")

    # ================= SHOW ALL =================
    def show_all(self):
        con = cur = None
        try:
            con = self.db_connect()
            cur = con.cursor()
            cur.execute("SELECT * FROM fee")
            rows = cur.fetchall()

            self.table.delete(*self.table.get_children())
            for i, row in enumerate(rows):
                tag = "even" if i % 2 == 0 else "odd"
                self.table.insert("", tk.END, values=row, tags=(tag,))

            self.table.tag_configure("even", background="#ffffff")
            self.table.tag_configure("odd", background="#f9fafb")

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            if cur: cur.close()
            if con: con.close()


# ================= RUN =================
if __name__ == "__main__":
    root = tk.Tk()
    FeeManagement(root)
    root.mainloop()
