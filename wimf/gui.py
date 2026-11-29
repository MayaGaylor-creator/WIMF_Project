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
        """Display the main inventory dashboard."""

        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        self.root.minsize(950, 550)

        # Import after successful database authentication
        from wimf import storage, functions

        self.storage = storage
        self.functions = functions

        # Application colors
        self.root.configure(bg="#f5f6f8")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold")
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=8
        )

        # Header
        header = tk.Frame(self.root, bg="#183c35")
        header.pack(fill="x")

        tk.Label(
            header,
            text="What's in My Fridge?",
            font=("Segoe UI", 24, "bold"),
            bg="#183c35",
            fg="white"
        ).pack(anchor="w", padx=20, pady=(15, 0))

        tk.Label(
            header,
            text="Grocery Inventory Management System",
            font=("Segoe UI", 11),
            bg="#183c35",
            fg="#d2e8df"
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # Dashboard statistics
        stats_frame = tk.Frame(self.root, bg="#f5f6f8")
        stats_frame.pack(fill="x", padx=20, pady=15)

        self.total_products = tk.StringVar(value="0")
        self.low_stock = tk.StringVar(value="0")
        self.inventory_value = tk.StringVar(value="$0.00")

        statistics = [
            ("Total Products", self.total_products),
            ("Low-Stock Items", self.low_stock),
            ("Inventory Value", self.inventory_value)
        ]

        for title, variable in statistics:
            card = tk.Frame(
                stats_frame,
                bg="white",
                highlightbackground="#dddddd",
                highlightthickness=1
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=5
            )

            tk.Label(
                card,
                text=title,
                bg="white",
                fg="#555555",
                font=("Segoe UI", 11)
            ).pack(pady=(12, 0))

            tk.Label(
                card,
                textvariable=variable,
                bg="white",
                fg="#183c35",
                font=("Segoe UI", 24, "bold")
            ).pack(pady=(0, 12))

        # Inventory toolbar
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=20, pady=5)

        ttk.Button(
            toolbar,
            text="Add Item",
            state="disabled"
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Edit Item",
            state="disabled"
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Delete Item",
            state="disabled"
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Refresh",
            command=self.refresh_inventory
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Export CSV",
            command=self.export_inventory
        ).pack(side="left", padx=3)

        # Inventory table
        table_frame = ttk.Frame(self.root)
        table_frame.pack(
            expand=True,
            fill="both",
            padx=20,
            pady=10
        )

        columns = (
            "id",
            "name",
            "description",
            "price",
            "quantity",
            "warning",
            "maximum",
            "location",
            "stores",
            "size",
            "status"
        )

        self.inventory_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        headings = [
            ("id", "ID", 45),
            ("name", "Product", 160),
            ("description", "Description", 160),
            ("price", "Price", 75),
            ("quantity", "Qty", 55),
            ("warning", "Warning", 75),
            ("maximum", "Max", 55),
            ("location", "Location", 85),
            ("stores", "Stores", 150),
            ("size", "Package Size", 100),
            ("status", "Status", 90)
        ]

        for column, heading, width in headings:
            self.inventory_table.heading(
                column,
                text=heading
            )

            self.inventory_table.column(
                column,
                width=width,
                minwidth=40,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.inventory_table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.inventory_table.xview
        )

        self.inventory_table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.inventory_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        # Low-stock highlighting
        self.inventory_table.tag_configure(
            "low_stock",
            background="#ffe4e4",
            foreground="#b91c1c"
        )

        self.inventory_table.tag_configure(
            "in_stock",
            background="white",
            foreground="#222222"
        )

        # Reports section
        reports_frame = ttk.LabelFrame(
            self.root,
            text="Reports",
            padding=10
        )

        reports_frame.pack(
            fill="x",
            padx=20,
            pady=10
        )

        for report in [
            "Location Reports",
            "Low-Stock Report",
            "Shopping List"
        ]:
            ttk.Button(
                reports_frame,
                text=report,
                state="disabled"
            ).pack(side="left", padx=5)

        # Status bar
        status_frame = tk.Frame(
            self.root,
            bg="#e5e7eb"
        )

        status_frame.pack(fill="x", side="bottom")

        tk.Label(
            status_frame,
            text="Database connected",
            fg="#15803d",
            bg="#e5e7eb"
        ).pack(side="left", padx=15, pady=8)

        ttk.Button(
            status_frame,
            text="Exit",
            command=self.root.destroy
        ).pack(side="right", padx=10, pady=5)

        self.refresh_inventory()

    def refresh_inventory(self):
        """Retrieve and display live grocery inventory."""

        try:
            items = self.storage.get_all_items()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )
            return

        # Clear existing table rows
        for row in self.inventory_table.get_children():
            self.inventory_table.delete(row)

        low_stock_count = 0
        total_value = 0

        locations = {
            "fridge": "Fridge",
            "frozen": "Freezer",
            "pantry": "Pantry"
        }

        for item in items:

            is_low_stock = (
                    item.GroceryItem_quantity
                    <= item.GroceryItem_warning
            )

            if is_low_stock:
                low_stock_count += 1
                status = "Low Stock"
                tag = "low_stock"
            else:
                status = "In Stock"
                tag = "in_stock"

            total_value += (
                    item.GroceryItem_price
                    * item.GroceryItem_quantity
            )

            self.inventory_table.insert(
                "",
                "end",
                values=(
                    item.GroceryItem_id,
                    item.GroceryItem_name,
                    item.GroceryItem_desc or "",
                    f"${item.GroceryItem_price:.2f}",
                    item.GroceryItem_quantity,
                    item.GroceryItem_warning,
                    item.GroceryItem_max,
                    locations.get(
                        item.GroceryItem_location,
                        item.GroceryItem_location
                    ),
                    item.GroceryItem_stores or "",
                    item.GroceryItem_size or "",
                    status
                ),
                tags=(tag,)
            )

        self.total_products.set(str(len(items)))
        self.low_stock.set(str(low_stock_count))
        self.inventory_value.set(f"${total_value:,.2f}")

    def export_inventory(self):
        """Export inventory using the original CSV function."""

        try:
            output_file = self.functions.ViewAllGroceryItems()

            messagebox.showinfo(
                "Export Successful",
                f"Inventory exported successfully!\n\n"
                f"File location:\n{output_file}"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                str(error)
            )

def main():
    root = tk.Tk()
    WIMFApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
