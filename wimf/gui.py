import tkinter as tk
from tkinter import ttk, messagebox
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from wimf.config import (
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_DB,
    set_database_credentials,
)


class WIMFApp:

    def __init__(self, root):
        self.root = root
        self.root.title("What's in My Fridge? (WIMF)")
        self.root.geometry("450x350")
        self.root.resizable(False, False)

        self.show_login()

    def show_login(self):
        """Display the database login window."""

        self.login_frame = ttk.Frame(self.root, padding=30)
        self.login_frame.pack(expand=True, fill="both")

        ttk.Label(
            self.login_frame,
            text="What's in My Fridge?",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=(10, 5))

        ttk.Label(
            self.login_frame,
            text="Grocery Inventory Management System"
        ).pack(pady=(0, 20))

        ttk.Label(
            self.login_frame,
            text="MySQL Username"
        ).pack(anchor="w")

        self.username_entry = ttk.Entry(self.login_frame)
        self.username_entry.insert(0, "root")
        self.username_entry.pack(fill="x", pady=(5, 15))

        ttk.Label(
            self.login_frame,
            text="MySQL Password"
        ).pack(anchor="w")

        self.password_entry = ttk.Entry(
            self.login_frame,
            show="*"
        )
        self.password_entry.pack(fill="x", pady=(5, 20))

        ttk.Button(
            self.login_frame,
            text="Connect to Database",
            command=self.login
        ).pack(fill="x")

        self.password_entry.focus()
        self.root.bind("<Return>", lambda event: self.login())

    def login(self):
        """Validate the MySQL database connection."""

        username = self.username_entry.get().strip() or "root"
        password = self.password_entry.get()

        database_url = URL.create(
            drivername="mysql+pymysql",
            username=username,
            password=password,
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            database=MYSQL_DB
        )

        test_engine = None

        try:
            test_engine = create_engine(
                database_url,
                connect_args={"connect_timeout": 5}
            )

            with test_engine.connect() as connection:
                connection.execute(text("SELECT 1"))

        except Exception:
            messagebox.showerror(
                "Connection Failed",
                "Unable to connect to MySQL.\n\n"
                "Check your username, password, "
                "and MySQL server."
            )
            return

        finally:
            if test_engine is not None:
                test_engine.dispose()

        set_database_credentials(username, password)

        self.root.unbind("<Return>")
        self.login_frame.destroy()

        self.show_dashboard()

    def show_dashboard(self):
        """Display the main application dashboard."""

        self.root.geometry("1100x650")
        self.root.resizable(True, True)

        ttk.Label(
            self.root,
            text="What's in My Fridge?",
            font=("Segoe UI", 26, "bold")
        ).pack(pady=30)

        ttk.Label(
            self.root,
            text="Database connected successfully!",
            foreground="green",
            font=("Segoe UI", 14)
        ).pack(pady=10)

        ttk.Button(
            self.root,
            text="Exit Application",
            command=self.root.destroy
        ).pack(pady=20)


def main():
    root = tk.Tk()
    WIMFApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()