import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Optional

from postgres_driver import PostgresDBDriver
import backend


class BookingApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Booking Admin")
        self.geometry("900x600")

        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True)

        self.user_tab = ttk.Frame(nb)
        self.table_tab = ttk.Frame(nb)
        self.booking_tab = ttk.Frame(nb)
        self.avail_tab = ttk.Frame(nb)

        nb.add(self.user_tab, text="Users")
        nb.add(self.table_tab, text="Tables")
        nb.add(self.booking_tab, text="Bookings")
        nb.add(self.avail_tab, text="Availability")

        self._build_users_tab()
        self._build_tables_tab()
        self._build_bookings_tab()
        self._build_availability_tab()

    # ---------------- Users ----------------
    def _build_users_tab(self) -> None:
        frame = self.user_tab

        left = ttk.Frame(frame)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

        ttk.Label(left, text="Email").pack()
        self.user_email = ttk.Entry(left, width=30)
        self.user_email.pack()

        ttk.Label(left, text="First name").pack()
        self.user_first = ttk.Entry(left, width=30)
        self.user_first.pack()

        ttk.Label(left, text="Last name").pack()
        self.user_last = ttk.Entry(left, width=30)
        self.user_last.pack()

        btn_frame = ttk.Frame(left)
        btn_frame.pack(pady=8)
        ttk.Button(btn_frame, text="Create", command=self.create_user).grid(row=0, column=0, padx=4)
        ttk.Button(btn_frame, text="Update", command=self.update_user).grid(row=0, column=1, padx=4)
        ttk.Button(btn_frame, text="Delete", command=self.delete_user).grid(row=0, column=2, padx=4)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_users).grid(row=0, column=3, padx=4)

        right = ttk.Frame(frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.users_list = tk.Listbox(right)
        self.users_list.pack(fill=tk.BOTH, expand=True)
        self.users_list.bind("<<ListboxSelect>>", self.on_user_select)

        self.refresh_users()

    def create_user(self) -> None:
        email = self.user_email.get().strip()
        if not email:
            messagebox.showerror("Error", "Email required")
            return
        user = backend.User(id=None, email=email, first_name=self.user_first.get().strip() or None, last_name=self.user_last.get().strip() or None)
        with PostgresDBDriver() as db:
            try:
                uid = backend.create_user(db, user)
                messagebox.showinfo("Created", f"User id={uid}")
                self.refresh_users()
            except Exception as e:
                messagebox.showerror("DB Error", str(e))

    def refresh_users(self) -> None:
        self.users_list.delete(0, tk.END)
        with PostgresDBDriver() as db:
            for u in backend.list_users(db):
                self.users_list.insert(tk.END, f"{u.id}: {u.email} ({u.first_name or ''} {u.last_name or ''})")
        # refresh combobox values for bookings
        try:
            self._refresh_user_combo()
        except Exception:
            pass

    def on_user_select(self, evt) -> None:
        sel = self.users_list.curselection()
        if not sel:
            return
        text = self.users_list.get(sel[0])
        uid = int(text.split(":", 1)[0])
        with PostgresDBDriver() as db:
            u = backend.get_user(db, uid)
        if u:
            self.user_email.delete(0, tk.END)
            self.user_email.insert(0, u.email)
            self.user_first.delete(0, tk.END)
            if u.first_name:
                self.user_first.insert(0, u.first_name)
            self.user_last.delete(0, tk.END)
            if u.last_name:
                self.user_last.insert(0, u.last_name)

    def update_user(self) -> None:
        sel = self.users_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a user first")
            return
        uid = int(self.users_list.get(sel[0]).split(":", 1)[0])
        updates = {"email": self.user_email.get().strip(), "first_name": self.user_first.get().strip(), "last_name": self.user_last.get().strip()}
        with PostgresDBDriver() as db:
            backend.update_user(db, uid, updates)
        self.refresh_users()

    def delete_user(self) -> None:
        sel = self.users_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a user first")
            return
        uid = int(self.users_list.get(sel[0]).split(":", 1)[0])
        if messagebox.askyesno("Confirm", "Delete user?"):
            with PostgresDBDriver() as db:
                backend.delete_user(db, uid)
            self.refresh_users()

    # ---------------- Tables ----------------
    def _build_tables_tab(self) -> None:
        frame = self.table_tab
        left = ttk.Frame(frame)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

        ttk.Label(left, text="Number").pack()
        self.table_number = ttk.Entry(left, width=20)
        self.table_number.pack()

        ttk.Label(left, text="Seats").pack()
        self.table_seats = ttk.Entry(left, width=20)
        self.table_seats.pack()

        ttk.Label(left, text="Status").pack()
        self.table_status = ttk.Entry(left, width=20)
        self.table_status.pack()

        btn_frame = ttk.Frame(left)
        btn_frame.pack(pady=8)
        ttk.Button(btn_frame, text="Create", command=self.create_table).grid(row=0, column=0, padx=4)
        ttk.Button(btn_frame, text="Update", command=self.update_table).grid(row=0, column=1, padx=4)
        ttk.Button(btn_frame, text="Delete", command=self.delete_table).grid(row=0, column=2, padx=4)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_tables).grid(row=0, column=3, padx=4)

        right = ttk.Frame(frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.tables_list = tk.Listbox(right)
        self.tables_list.pack(fill=tk.BOTH, expand=True)
        self.tables_list.bind("<<ListboxSelect>>", self.on_table_select)
        self.refresh_tables()

    def create_table(self) -> None:
        try:
            number = int(self.table_number.get())
            seats = int(self.table_seats.get())
        except ValueError:
            messagebox.showerror("Error", "Number and seats must be integers")
            return
        status = self.table_status.get().strip() or "available"
        t = backend.DiningTable(id=None, number=number, seats=seats, status=status)
        with PostgresDBDriver() as db:
            try:
                tid = backend.create_table_record(db, t)
                messagebox.showinfo("Created", f"Table id={tid}")
                self.refresh_tables()
            except Exception as e:
                messagebox.showerror("DB Error", str(e))

    def refresh_tables(self) -> None:
        self.tables_list.delete(0, tk.END)
        with PostgresDBDriver() as db:
            for t in backend.list_tables(db):
                self.tables_list.insert(tk.END, f"{t.id}: #{t.number} seats={t.seats} [{t.status}]")
        # refresh combobox values for bookings
        try:
            self._refresh_table_combo()
        except Exception:
            pass

    def on_table_select(self, evt) -> None:
        sel = self.tables_list.curselection()
        if not sel:
            return
        text = self.tables_list.get(sel[0])
        tid = int(text.split(":", 1)[0])
        with PostgresDBDriver() as db:
            t = backend.get_table(db, tid)
        if t:
            self.table_number.delete(0, tk.END)
            self.table_number.insert(0, str(t.number))
            self.table_seats.delete(0, tk.END)
            self.table_seats.insert(0, str(t.seats))
            self.table_status.delete(0, tk.END)
            self.table_status.insert(0, t.status)

    def update_table(self) -> None:
        sel = self.tables_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a table first")
            return
        tid = int(self.tables_list.get(sel[0]).split(":", 1)[0])
        try:
            updates = {"number": int(self.table_number.get()), "seats": int(self.table_seats.get()), "status": self.table_status.get().strip()}
        except ValueError:
            messagebox.showerror("Error", "Number and seats must be integers")
            return
        with PostgresDBDriver() as db:
            backend.update_table_record(db, tid, updates)
        self.refresh_tables()

    def delete_table(self) -> None:
        sel = self.tables_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a table first")
            return
        tid = int(self.tables_list.get(sel[0]).split(":", 1)[0])
        if messagebox.askyesno("Confirm", "Delete table?"):
            with PostgresDBDriver() as db:
                backend.delete_table_record(db, tid)
            self.refresh_tables()

    # ---------------- Helpers for booking UI ----------------
    def _set_placeholder(self, entry: tk.Entry, text: str) -> None:
        def _on_in(e):
            if entry.get() == text:
                entry.delete(0, tk.END)

        def _on_out(e):
            if not entry.get():
                entry.insert(0, text)

        entry.insert(0, text)
        entry.bind("<FocusIn>", _on_in)
        entry.bind("<FocusOut>", _on_out)

    def _refresh_user_combo(self) -> None:
        vals = []
        with PostgresDBDriver() as db:
            for u in backend.list_users(db):
                vals.append(f"{u.id}: {u.email}")
        self._user_combo_values = vals
        try:
            self.booking_user["values"] = vals
        except Exception:
            pass

    def _refresh_table_combo(self) -> None:
        vals = []
        with PostgresDBDriver() as db:
            for t in backend.list_tables(db):
                vals.append(f"{t.id}: #{t.number} seats={t.seats}")
        self._table_combo_values = vals
        try:
            self.booking_table["values"] = vals
        except Exception:
            pass

    def check_booking_availability(self) -> None:
        try:
            table_id = int(self.booking_table.get().split(":", 1)[0])
            start = datetime.fromisoformat(self.booking_start.get())
            end = datetime.fromisoformat(self.booking_end.get())
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return
        with PostgresDBDriver() as db:
            ok = backend.is_table_available(db, table_id, start, end)
        messagebox.showinfo("Availability", "Available" if ok else "Not available")

    # ---------------- Bookings ----------------
    def _build_bookings_tab(self) -> None:
        frame = self.booking_tab
        left = ttk.Frame(frame)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

        ttk.Label(left, text="User").pack()
        self.booking_user = ttk.Combobox(left, width=30)
        self.booking_user.pack()

        ttk.Label(left, text="Table").pack()
        self.booking_table = ttk.Combobox(left, width=30)
        self.booking_table.pack()

        ttk.Label(left, text="Start (ISO)").pack()
        self.booking_start = ttk.Entry(left, width=30)
        self.booking_start.pack()

        ttk.Label(left, text="End (ISO)").pack()
        self.booking_end = ttk.Entry(left, width=30)
        self.booking_end.pack()

        ttk.Label(left, text="Status").pack()
        self.booking_status = ttk.Entry(left, width=20)
        self.booking_status.pack()

        btn_frame = ttk.Frame(left)
        btn_frame.pack(pady=8)
        ttk.Button(btn_frame, text="Create", command=self.create_booking).grid(row=0, column=0, padx=4)
        ttk.Button(btn_frame, text="Update", command=self.update_booking).grid(row=0, column=1, padx=4)
        ttk.Button(btn_frame, text="Delete", command=self.delete_booking).grid(row=0, column=2, padx=4)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh_bookings).grid(row=0, column=3, padx=4)
        ttk.Button(btn_frame, text="Check availability", command=self.check_booking_availability).grid(row=0, column=4, padx=6)

        right = ttk.Frame(frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.bookings_list = tk.Listbox(right)
        self.bookings_list.pack(fill=tk.BOTH, expand=True)
        self.bookings_list.bind("<<ListboxSelect>>", self.on_booking_select)
        self.refresh_bookings()
        # placeholders for start/end
        hint = "YYYY-MM-DDTHH:MM"
        self._set_placeholder(self.booking_start, hint)
        self._set_placeholder(self.booking_end, hint)
        # prepare combobox values
        self._user_combo_values = []
        self._table_combo_values = []
        self._refresh_user_combo()
        self._refresh_table_combo()

    def create_booking(self) -> None:
        try:
            user_id = int(self.booking_user.get().split(":", 1)[0])
            table_id = int(self.booking_table.get().split(":", 1)[0])
            start = datetime.fromisoformat(self.booking_start.get())
            end = datetime.fromisoformat(self.booking_end.get())
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return
        status = self.booking_status.get().strip() or "pending"
        b = backend.Booking(id=None, user_id=user_id, table_id=table_id, start_time=start, end_time=end, status=status)
        with PostgresDBDriver() as db:
            try:
                bid = backend.create_booking(db, b)
                messagebox.showinfo("Created", f"Booking id={bid}")
                self.refresh_bookings()
            except Exception as e:
                messagebox.showerror("DB Error", str(e))

    def refresh_bookings(self) -> None:
        self.bookings_list.delete(0, tk.END)
        with PostgresDBDriver() as db:
            for b in backend.list_bookings(db):
                self.bookings_list.insert(tk.END, f"{b.id}: user={b.user_id} table={b.table_id} {b.start_time} -> {b.end_time} [{b.status}]")

    def on_booking_select(self, evt) -> None:
        sel = self.bookings_list.curselection()
        if not sel:
            return
        text = self.bookings_list.get(sel[0])
        bid = int(text.split(":", 1)[0])
        with PostgresDBDriver() as db:
            b = backend.get_booking(db, bid)
        if b:
            # set combobox selections by matching prefix "{id}:"
            uid_prefix = f"{b.user_id}:"
            for v in getattr(self, "_user_combo_values", []):
                if v.startswith(uid_prefix):
                    self.booking_user.set(v)
                    break
            tid_prefix = f"{b.table_id}:"
            for v in getattr(self, "_table_combo_values", []):
                if v.startswith(tid_prefix):
                    self.booking_table.set(v)
                    break
            self.booking_start.delete(0, tk.END)
            self.booking_start.insert(0, b.start_time.isoformat())
            self.booking_end.delete(0, tk.END)
            self.booking_end.insert(0, b.end_time.isoformat())
            self.booking_status.delete(0, tk.END)
            self.booking_status.insert(0, b.status)

    def update_booking(self) -> None:
        sel = self.bookings_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a booking first")
            return
        bid = int(self.bookings_list.get(sel[0]).split(":", 1)[0])
        try:
            updates = {
                "user_id": int(self.booking_user.get().split(":", 1)[0]),
                "table_id": int(self.booking_table.get().split(":", 1)[0]),
                "start_time": datetime.fromisoformat(self.booking_start.get()),
                "end_time": datetime.fromisoformat(self.booking_end.get()),
                "status": self.booking_status.get().strip(),
            }
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return
        with PostgresDBDriver() as db:
            backend.update_booking(db, bid, updates)
        self.refresh_bookings()

    def delete_booking(self) -> None:
        sel = self.bookings_list.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a booking first")
            return
        bid = int(self.bookings_list.get(sel[0]).split(":", 1)[0])
        if messagebox.askyesno("Confirm", "Delete booking?"):
            with PostgresDBDriver() as db:
                backend.delete_booking(db, bid)
            self.refresh_bookings()

    # ---------------- Availability ----------------
    def _build_availability_tab(self) -> None:
        frame = self.avail_tab
        ttk.Label(frame, text="Table ID").pack(padx=8, pady=4)
        self.av_table_id = ttk.Entry(frame, width=20)
        self.av_table_id.pack(padx=8)

        ttk.Label(frame, text="Start (ISO)").pack(padx=8, pady=4)
        self.av_start = ttk.Entry(frame, width=40)
        self.av_start.pack(padx=8)

        ttk.Label(frame, text="End (ISO)").pack(padx=8, pady=4)
        self.av_end = ttk.Entry(frame, width=40)
        self.av_end.pack(padx=8)

        ttk.Button(frame, text="Check Availability", command=self.check_availability).pack(pady=12)

    def check_availability(self) -> None:
        try:
            table_id = int(self.av_table_id.get())
            start = datetime.fromisoformat(self.av_start.get())
            end = datetime.fromisoformat(self.av_end.get())
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")
            return
        with PostgresDBDriver() as db:
            ok = backend.is_table_available(db, table_id, start, end)
        messagebox.showinfo("Availability", "Available" if ok else "Not available")


def main() -> None:
    app = BookingApp()
    app.mainloop()


if __name__ == "__main__":
    main()
