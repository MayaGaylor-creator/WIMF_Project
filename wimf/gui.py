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
        stats_frame.pack(fill="x", padx=20, pady=10)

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


            content = tk.Frame(card, bg="white")
            content.pack(expand=True, pady=10)

            tk.Label(
                content,
                text=f"{title}:",
                bg="white",
                fg="#555555",
                font=("Segoe UI", 12)
            ).pack(side="left", padx=(10, 8))

            tk.Label(
                content,
                textvariable=variable,
                bg="white",
                fg="#183c35",
                font=("Segoe UI", 20, "bold")
            ).pack(side="left", padx=(0, 10))



        # Inventory toolbar
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=20, pady=5)

        ttk.Button(
            toolbar,
            text="Add Item",
            command=self.show_add_item
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Edit Item",
            command=self.show_edit_item
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Delete Item",
            command=self.delete_item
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


        # Red Exit button style
        style.configure(
            "Exit.TButton",
            background="#b91c1c",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=(20, 8)
        )

        style.map(
            "Exit.TButton",
            background=[
                ("pressed", "#7f1d1d"),
                ("active", "#991b1b")
            ],
            foreground=[
                ("active", "white")
            ]
        )

        # Exit button
        ttk.Button(
            toolbar,
            text="Exit",
            style="Exit.TButton",
            command=self.exit_application
        ).pack(side="left", padx=(40, 3))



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
            selectmode="browse",
            height=8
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
            pady=(0, 10),
            before=table_frame,
            side="bottom"
        )


        ttk.Button(
            reports_frame,
            text="Location Reports",
            command=self.show_location_reports
        ).pack(side="left", padx=5)

        ttk.Button(
            reports_frame,
            text="Low-Stock Report",
            command=self.show_low_stock_report
        ).pack(side="left", padx=5)

        ttk.Button(
            reports_frame,
            text="Shopping List",
            command=self.show_shopping_list
        ).pack(side="left", padx=5)


        # Status bar
        status_frame = tk.Frame(
            self.root,
            bg="#e5e7eb"
        )

        status_frame.pack(
            fill="x",
            side="bottom",
            before=reports_frame
        )

        tk.Label(
            status_frame,
            text="Database connected",
            fg="#15803d",
            bg="#e5e7eb"
        ).pack(side="left", padx=15, pady=8)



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



    def delete_item(self):
        """Delete the selected grocery item."""

        selected = self.inventory_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Item Selected",
                "Please select a grocery item to delete.",
                parent=self.root
            )
            return

        values = self.inventory_table.item(
            selected[0], "values"
        )

        item_id = int(values[0])
        item_name = values[1]

        confirmed = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete "
            f"'{item_name}'?\n\n"
            "This action cannot be undone.",
            icon="warning",
            parent=self.root
        )

        if not confirmed:
            return

        try:
            deleted = self.storage.delete_item(item_id)

            if not deleted:
                messagebox.showerror(
                    "Delete Failed",
                    "The selected item no longer exists.",
                    parent=self.root
                )
                self.refresh_inventory()
                return

        except Exception as error:
            messagebox.showerror(
                "Delete Failed",
                str(error),
                parent=self.root
            )
            return

        messagebox.showinfo(
            "Success",
            f"'{item_name}' was deleted successfully!",
            parent=self.root
        )

        self.refresh_inventory()



    def show_edit_item(self):
        """Open the selected grocery item for editing."""

        selected = self.inventory_table.selection()

        if not selected:
            messagebox.showwarning(
                "No Item Selected",
                "Please select a grocery item to edit.",
                parent=self.root
            )
            return

        values = self.inventory_table.item(
            selected[0], "values"
        )

        item_id = int(values[0])

        try:
            item = self.storage.get_item_by_id(item_id)

            if item is None:
                messagebox.showerror(
                    "Item Not Found",
                    "The selected item no longer exists.",
                    parent=self.root
                )
                self.refresh_inventory()
                return

            self.show_add_item(item)

        except Exception as error:
            messagebox.showerror(
                "Edit Failed",
                str(error),
                parent=self.root
            )




    def show_add_item(self, item=None):
        """Display the Add or Edit Grocery Item window."""

        editing = item is not None

        form_title = (
            "Edit Grocery Item"
            if editing else "Add Grocery Item"
        )

        window = tk.Toplevel(self.root)
        window.title(form_title)
        window.geometry("600x650")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        frame = ttk.Frame(window, padding=20)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)

        ttk.Label(
            frame,
            text=form_title,
            font=("Segoe UI", 20, "bold")
        ).grid(
            row=0, column=0, columnspan=3,
            pady=(0, 20)
        )

        # Barcode lookup
        ttk.Label(
            frame, text="Barcode:"
        ).grid(row=1, column=0, sticky="w", pady=5)

        barcode_entry = ttk.Entry(frame)
        barcode_entry.grid(
            row=1, column=1, sticky="ew", padx=10
        )

        entries = {}

        fields = [
            ("Product Name", "GroceryItem_name"),
            ("Description", "GroceryItem_desc"),
            ("Price ($)", "GroceryItem_price"),
            ("Quantity", "GroceryItem_quantity"),
            ("Low-Stock Warning", "GroceryItem_warning"),
            ("Maximum Quantity", "GroceryItem_max"),
            ("Location", "GroceryItem_location"),
            ("Stores", "GroceryItem_stores"),
            ("Package Size", "GroceryItem_size")
        ]

        for row, (label, key) in enumerate(fields, start=2):

            ttk.Label(
                frame, text=f"{label}:"
            ).grid(
                row=row, column=0,
                sticky="w", pady=8
            )

            if key == "GroceryItem_location":
                entry = ttk.Combobox(
                    frame,
                    values=["fridge", "frozen", "pantry"],
                    state="readonly"
                )
                entry.set("fridge")

            else:
                entry = ttk.Entry(frame)

            entry.grid(
                row=row, column=1, columnspan=2,
                sticky="ew", padx=10, pady=5
            )

            entries[key] = entry


        # Populate existing item or use default values
        if editing:
            for key, entry in entries.items():
                value = getattr(item, key, None)

                if key == "GroceryItem_location":
                    entry.set(str(value or "fridge"))
                else:
                    entry.delete(0, tk.END)
                    entry.insert(
                        0,
                        str(value) if value is not None else ""
                    )

        else:
            entries["GroceryItem_price"].insert(0, "0.00")
            entries["GroceryItem_quantity"].insert(0, "1")
            entries["GroceryItem_warning"].insert(0, "1")
            entries["GroceryItem_max"].insert(0, "5")




        def save_item():
            """Validate and save the grocery item."""

            from wimf.validate import (
                ValidateGroceryItem,
                ValidateGroceryItemUpdate
            )

            item_data = {
                key: entry.get().strip()
                for key, entry in entries.items()
            }

            try:
                if editing:
                    validated_item = ValidateGroceryItemUpdate(
                        item,
                        item_data
                    )
                else:
                    validated_item = ValidateGroceryItem(
                        item_data
                    )

                if validated_item is None:
                    messagebox.showerror(
                        "Validation Error",
                        "Please check your entries.\n\n"
                        "Ensure the product name is provided, "
                        "numeric values are valid, and quantity "
                        "and warning do not exceed the maximum.",
                        parent=window
                    )
                    return

                if editing:
                    updated_item = self.storage.update_item(
                        item.GroceryItem_id,
                        validated_item
                    )

                    if updated_item is None:
                        messagebox.showerror(
                            "Update Failed",
                            "The selected item no longer exists.",
                            parent=window
                        )
                        return

                    success_message = (
                        "Grocery item updated successfully!"
                    )

                else:
                    self.storage.create_item(validated_item)

                    success_message = (
                        "Grocery item added successfully!"
                    )

            except Exception as error:
                messagebox.showerror(
                    "Save Failed",
                    str(error),
                    parent=window
                )
                return

            messagebox.showinfo(
                "Success",
                success_message,
                parent=window
            )

            window.destroy()
            self.refresh_inventory()



        def lookup_barcode():
            """Retrieve product information from Open Food Facts."""

            barcode = barcode_entry.get().strip()

            if not barcode or not barcode.isdigit():
                messagebox.showwarning(
                    "Invalid Barcode",
                    "Please enter a valid numeric barcode.",
                    parent=window
                )
                return

            try:
                product = self.functions.FetchGroceryItemFromBarcode(
                    barcode
                )

                if not product:
                    messagebox.showwarning(
                        "Product Not Found",
                        "No product information was found.\n\n"
                        "You can enter the product manually.",
                        parent=window
                    )
                    return

                fields_to_fill = [
                    "GroceryItem_name",
                    "GroceryItem_size",
                    "GroceryItem_stores"
                ]

                for key in fields_to_fill:
                    value = product.get(key)

                    if value:
                        entries[key].delete(0, tk.END)
                        entries[key].insert(0, str(value))

                messagebox.showinfo(
                    "Product Found",
                    "Product information retrieved successfully!\n\n"
                    "Complete the remaining fields before saving.",
                    parent=window
                )

            except Exception as error:
                messagebox.showerror(
                    "Barcode Lookup Failed",
                    str(error),
                    parent=window
                )



        # Barcode lookup button
        ttk.Button(
            frame,
            text="Lookup Barcode",
            command=lookup_barcode
        ).grid(row=1, column=2)

        # Form buttons
        button_frame = ttk.Frame(frame)
        button_frame.grid(
            row=11, column=0, columnspan=3,
            pady=20
        )

        ttk.Button(
            button_frame,
            text="Save Changes" if editing else "Save Item",
            command=save_item
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy
        ).pack(side="left", padx=10)

        barcode_entry.focus()


    def show_location_reports(self):
        """Display inventory reports by storage location."""

        from wimf.reports import GenerateLocationReports

        window = tk.Toplevel(self.root)
        window.title("Location Inventory Reports")
        window.geometry("1150x500")
        window.minsize(800, 400)
        window.transient(self.root)
        window.grab_set()

        # Header
        header = tk.Frame(window, bg="#183c35")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Location Inventory Reports",
            font=("Segoe UI", 20, "bold"),
            bg="#183c35",
            fg="white"
        ).pack(anchor="w", padx=20, pady=(12, 0))

        tk.Label(
            header,
            text="View inventory by storage location",
            bg="#183c35",
            fg="#d2e8df"
        ).pack(anchor="w", padx=20, pady=(0, 12))

        # Location selection
        controls = ttk.Frame(window, padding=10)
        controls.pack(fill="x")

        location = tk.StringVar(value="fridge")

        for label, value in [
            ("Fridge", "fridge"),
            ("Freezer", "frozen"),
            ("Pantry", "pantry")
        ]:
            ttk.Radiobutton(
                controls,
                text=label,
                variable=location,
                value=value,
                command=lambda: refresh_report()
            ).pack(side="left", padx=15)

        # Report statistics
        summary = tk.StringVar()

        ttk.Label(
            window,
            textvariable=summary,
            font=("Segoe UI", 12, "bold")
        ).pack(pady=5)

        # Bottom buttons
        buttons = ttk.Frame(window, padding=10)
        buttons.pack(side="bottom", fill="x")

        # Report table
        table_frame = ttk.Frame(window)
        table_frame.pack(
            expand=True,
            fill="both",
            padx=15,
            pady=10
        )

        columns = self.inventory_table["columns"]

        report_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        for column in columns:
            report_table.heading(
                column,
                text=self.inventory_table.heading(
                    column, "text"
                )
            )

            report_table.column(
                column,
                width=self.inventory_table.column(
                    column, "width"
                ),
                minwidth=40,
                anchor="center"
            )

        report_table.tag_configure(
            "low_stock",
            background="#ffe4e4",
            foreground="#b91c1c"
        )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=report_table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=report_table.xview
        )

        report_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        report_table.grid(
            row=0, column=0, sticky="nsew"
        )

        vertical.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal.grid(
            row=1, column=0, sticky="ew"
        )

        def refresh_report():
            """Display items for the selected location."""

            try:
                items = [
                    item
                    for item in self.storage.get_all_items()
                    if item.GroceryItem_location == location.get()
                ]

            except Exception as error:
                messagebox.showerror(
                    "Report Failed",
                    str(error),
                    parent=window
                )
                return

            for row in report_table.get_children():
                report_table.delete(row)

            total_value = 0

            location_names = {
                "fridge": "Fridge",
                "frozen": "Freezer",
                "pantry": "Pantry"
            }

            for item in items:
                low_stock = (
                    item.GroceryItem_quantity
                    <= item.GroceryItem_warning
                )

                total_value += (
                    item.GroceryItem_price
                    * item.GroceryItem_quantity
                )

                report_table.insert(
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
                        location_names.get(
                            item.GroceryItem_location,
                            item.GroceryItem_location
                        ),
                        item.GroceryItem_stores or "",
                        item.GroceryItem_size or "",
                        "Low Stock" if low_stock else "In Stock"
                    ),
                    tags=("low_stock",) if low_stock else ()
                )

            summary.set(
                f"Total Products: {len(items)}"
                f"     |     Inventory Value: ${total_value:,.2f}"
            )

        def export_reports():
            """Generate all three location CSV reports."""

            try:
                directory = GenerateLocationReports()

                messagebox.showinfo(
                    "Export Successful",
                    "All three location reports were "
                    "exported successfully!\n\n"
                    f"Saved to:\n{directory}",
                    parent=window
                )

            except Exception as error:
                messagebox.showerror(
                    "Export Failed",
                    str(error),
                    parent=window
                )

        ttk.Button(
            buttons,
            text="Export All Location Reports",
            command=export_reports
        ).pack(side="left", padx=10)

        ttk.Button(
            buttons,
            text="Close",
            command=window.destroy
        ).pack(side="right", padx=10)

        refresh_report()


    def show_low_stock_report(self):
        """Display grocery items requiring replenishment."""

        from wimf.reports import GenerateLowStockReport

        try:
            items = [
                item
                for item in self.storage.get_all_items()
                if item.GroceryItem_quantity
                <= item.GroceryItem_warning
            ]

        except Exception as error:
            messagebox.showerror(
                "Report Failed",
                str(error),
                parent=self.root
            )
            return

        window = tk.Toplevel(self.root)
        window.title("Low-Stock Report")
        window.geometry("900x450")
        window.minsize(700, 350)
        window.transient(self.root)
        window.grab_set()

        # Header
        header = tk.Frame(window, bg="#183c35")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Low-Stock Report",
            font=("Segoe UI", 20, "bold"),
            bg="#183c35",
            fg="white"
        ).pack(anchor="w", padx=20, pady=(12, 0))

        tk.Label(
            header,
            text="Grocery items requiring replenishment",
            bg="#183c35",
            fg="#d2e8df"
        ).pack(anchor="w", padx=20, pady=(0, 12))

        # Report summary
        ttk.Label(
            window,
            text=f"Items Requiring Replenishment: {len(items)}",
            font=("Segoe UI", 14, "bold"),
            foreground="#b91c1c" if items else "#15803d"
        ).pack(pady=15)

        # Bottom buttons
        buttons = ttk.Frame(window, padding=10)
        buttons.pack(side="bottom", fill="x")

        # Report table
        table_frame = ttk.Frame(window)
        table_frame.pack(
            expand=True,
            fill="both",
            padx=15,
            pady=10
        )

        columns = (
            "id",
            "name",
            "size",
            "quantity",
            "warning",
            "location"
        )

        report_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        headings = [
            ("id", "ID", 50),
            ("name", "Product", 250),
            ("size", "Package Size", 120),
            ("quantity", "Qty", 70),
            ("warning", "Warning", 90),
            ("location", "Location", 100)
        ]

        for column, heading, width in headings:
            report_table.heading(column, text=heading)

            report_table.column(
                column,
                width=width,
                minwidth=40,
                anchor="center"
            )

        report_table.tag_configure(
            "low_stock",
            background="#ffe4e4",
            foreground="#b91c1c"
        )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=report_table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=report_table.xview
        )

        report_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        report_table.grid(
            row=0, column=0, sticky="nsew"
        )

        vertical.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal.grid(
            row=1, column=0, sticky="ew"
        )

        location_names = {
            "fridge": "Fridge",
            "frozen": "Freezer",
            "pantry": "Pantry"
        }

        # Populate low-stock items
        for item in items:
            report_table.insert(
                "",
                "end",
                values=(
                    item.GroceryItem_id,
                    item.GroceryItem_name,
                    item.GroceryItem_size or "",
                    item.GroceryItem_quantity,
                    item.GroceryItem_warning,
                    location_names.get(
                        item.GroceryItem_location,
                        item.GroceryItem_location
                    )
                ),
                tags=("low_stock",)
            )

        def export_report():
            """Export the original low-stock CSV report."""

            try:
                output_file = GenerateLowStockReport()

                messagebox.showinfo(
                    "Export Successful",
                    "Low-stock report exported successfully!\n\n"
                    f"Saved to:\n{output_file}",
                    parent=window
                )

            except Exception as error:
                messagebox.showerror(
                    "Export Failed",
                    str(error),
                    parent=window
                )

        ttk.Button(
            buttons,
            text="Export Low-Stock CSV",
            command=export_report
        ).pack(side="left", padx=10)

        ttk.Button(
            buttons,
            text="Close",
            command=window.destroy
        ).pack(side="right", padx=10)


    def show_shopping_list(self):
        """Create a shopping list and estimate purchase costs."""

        import csv
        from pathlib import Path
        from decimal import Decimal

        try:
            items = self.storage.get_all_items()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.root
            )
            return

        if not items:
            messagebox.showwarning(
                "Inventory Empty",
                "Add grocery items before creating a shopping list.",
                parent=self.root
            )
            return

        products = {
            f"{item.GroceryItem_id} - {item.GroceryItem_name}": item
            for item in items
        }

        shopping_items = {}

        window = tk.Toplevel(self.root)
        window.title("Shopping List")
        window.geometry("1050x600")
        window.minsize(850, 500)
        window.transient(self.root)
        window.grab_set()

        # Header
        header = tk.Frame(window, bg="#183c35")
        header.pack(fill="x")

        tk.Label(
            header,
            text="Shopping List",
            font=("Segoe UI", 20, "bold"),
            bg="#183c35",
            fg="white"
        ).pack(anchor="w", padx=20, pady=(12, 0))

        tk.Label(
            header,
            text="Plan grocery purchases and estimate costs",
            bg="#183c35",
            fg="#d2e8df"
        ).pack(anchor="w", padx=20, pady=(0, 12))

        # Product selection
        controls = ttk.LabelFrame(
            window,
            text="Add Grocery Item",
            padding=15
        )
        controls.pack(fill="x", padx=15, pady=10)

        ttk.Label(
            controls,
            text="Select Product:"
        ).grid(row=0, column=0, sticky="w", padx=5)

        product_var = tk.StringVar()

        product_box = ttk.Combobox(
            controls,
            textvariable=product_var,
            values=list(products.keys()),
            state="readonly",
            width=45
        )
        product_box.grid(
            row=0, column=1,
            columnspan=3,
            sticky="ew", padx=5
        )

        product_details = tk.StringVar()

        ttk.Label(
            controls,
            textvariable=product_details,
            font=("Segoe UI", 11, "bold")
        ).grid(
            row=1, column=0,
            columnspan=4,
            sticky="w", pady=12
        )

        ttk.Label(
            controls,
            text="Quantity to Buy:"
        ).grid(row=2, column=0, sticky="w", padx=5)

        quantity_entry = ttk.Entry(controls, width=10)
        quantity_entry.insert(0, "1")
        quantity_entry.grid(
            row=2, column=1,
            sticky="w", padx=5
        )

        def update_product_details(event=None):
            item = products.get(product_var.get())

            if item is None:
                return

            product_details.set(
                f"Unit Price: ${item.GroceryItem_price:.2f}"
                f"     |     Current Quantity: "
                f"{item.GroceryItem_quantity}"
                f"     |     Maximum Quantity: "
                f"{item.GroceryItem_max}"
            )

        product_box.bind(
            "<<ComboboxSelected>>",
            update_product_details
        )

        # Bottom controls
        buttons = ttk.Frame(window, padding=10)
        buttons.pack(side="bottom", fill="x")

        # Grand total
        grand_total_var = tk.StringVar(
            value="Grand Total: $0.00"
        )

        ttk.Label(
            window,
            textvariable=grand_total_var,
            font=("Segoe UI", 18, "bold"),
            foreground="#183c35"
        ).pack(side="bottom", pady=10)

        # Shopping list table
        table_frame = ttk.Frame(window)
        table_frame.pack(
            expand=True,
            fill="both",
            padx=15,
            pady=10
        )

        columns = (
            "id",
            "name",
            "price",
            "current",
            "maximum",
            "purchase",
            "total"
        )

        shopping_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=6
        )

        headings = [
            ("id", "ID", 50),
            ("name", "Product", 230),
            ("price", "Unit Price", 100),
            ("current", "Current Qty", 110),
            ("maximum", "Maximum Qty", 110),
            ("purchase", "Quantity to Buy", 120),
            ("total", "Total Price", 120)
        ]

        for column, heading, width in headings:
            shopping_table.heading(
                column, text=heading
            )
            shopping_table.column(
                column,
                width=width,
                minwidth=40,
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=shopping_table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=shopping_table.xview
        )

        shopping_table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        shopping_table.grid(
            row=0, column=0, sticky="nsew"
        )

        vertical.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal.grid(
            row=1, column=0, sticky="ew"
        )

        def refresh_shopping_list():
            """Refresh the shopping table and grand total."""

            for row in shopping_table.get_children():
                shopping_table.delete(row)

            grand_total = Decimal("0.00")

            for item in shopping_items.values():

                shopping_table.insert(
                    "",
                    "end",
                    values=(
                        item["GroceryItem_id"],
                        item["GroceryItem_name"],
                        f'${item["Unit Price"]:.2f}',
                        item["Current Quantity"],
                        item["Maximum Quantity"],
                        item["Quantity to Buy"],
                        f'${item["Total Price"]:.2f}'
                    )
                )

                grand_total += item["Total Price"]

            grand_total_var.set(
                f"Grand Total: ${grand_total:,.2f}"
            )

        def add_to_list():
            """Validate and add a planned purchase."""

            item = products.get(product_var.get())

            if item is None:
                messagebox.showwarning(
                    "No Product Selected",
                    "Please select a grocery item.",
                    parent=window
                )
                return

            item_id = item.GroceryItem_id

            if item_id in shopping_items:
                messagebox.showwarning(
                    "Duplicate Item",
                    "This product is already on your shopping list.\n\n"
                    "Remove it first to change the purchase quantity.",
                    parent=window
                )
                return

            try:
                purchase_quantity = int(
                    quantity_entry.get().strip()
                )

                if purchase_quantity <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showwarning(
                    "Invalid Quantity",
                    "Enter a whole number greater than zero.",
                    parent=window
                )
                return

            projected_quantity = (
                item.GroceryItem_quantity
                + purchase_quantity
            )

            if projected_quantity > item.GroceryItem_max:

                confirmed = messagebox.askyesno(
                    "Maximum Quantity Warning",
                    f"This purchase would bring "
                    f"{item.GroceryItem_name} to "
                    f"{projected_quantity} units.\n\n"
                    f"Maximum quantity: "
                    f"{item.GroceryItem_max}\n\n"
                    "Add this purchase anyway?",
                    icon="warning",
                    parent=window
                )

                if not confirmed:
                    return

            unit_price = Decimal(
                str(item.GroceryItem_price)
            )

            shopping_items[item_id] = {
                "GroceryItem_id": item_id,
                "GroceryItem_name": item.GroceryItem_name,
                "Unit Price": unit_price,
                "Current Quantity": item.GroceryItem_quantity,
                "Maximum Quantity": item.GroceryItem_max,
                "Quantity to Buy": purchase_quantity,
                "Total Price": unit_price * purchase_quantity
            }

            refresh_shopping_list()

            # Reset purchase quantity for the next item
            quantity_entry.delete(0, tk.END)
            quantity_entry.insert(0, "1")

        def remove_from_list():
            """Remove a selected planned purchase."""

            selected = shopping_table.selection()

            if not selected:
                messagebox.showwarning(
                    "No Item Selected",
                    "Select an item to remove.",
                    parent=window
                )
                return

            values = shopping_table.item(
                selected[0], "values"
            )

            item_id = int(values[0])

            shopping_items.pop(item_id, None)

            refresh_shopping_list()

        def clear_list():
            """Clear all planned purchases."""

            if not shopping_items:
                return

            if messagebox.askyesno(
                "Clear Shopping List",
                "Remove all items from the shopping list?",
                parent=window
            ):
                shopping_items.clear()
                refresh_shopping_list()

        def export_shopping_list():
            """Export the shopping list to CSV."""

            if not shopping_items:
                messagebox.showwarning(
                    "Shopping List Empty",
                    "Add at least one item before exporting.",
                    parent=window
                )
                return

            try:
                report_directory = (
                    Path(__file__).resolve().parent.parent
                    / "Reports"
                )

                report_directory.mkdir(
                    parents=True,
                    exist_ok=True
                )

                output_file = (
                    report_directory / "ShoppingList.csv"
                )

                fields = [
                    "GroceryItem_id",
                    "GroceryItem_name",
                    "Unit Price",
                    "Current Quantity",
                    "Maximum Quantity",
                    "Quantity to Buy",
                    "Total Price"
                ]

                grand_total = sum(
                    (
                        item["Total Price"]
                        for item in shopping_items.values()
                    ),
                    Decimal("0.00")
                )

                with output_file.open(
                    "w",
                    newline="",
                    encoding="utf-8"
                ) as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=fields
                    )

                    writer.writeheader()

                    for item in shopping_items.values():

                        csv_item = item.copy()

                        csv_item["Unit Price"] = (
                            f'{item["Unit Price"]:.2f}'
                        )

                        csv_item["Total Price"] = (
                            f'{item["Total Price"]:.2f}'
                        )

                        writer.writerow(csv_item)

                    writer.writerow({
                        "GroceryItem_name": "GRAND TOTAL",
                        "Total Price": f"{grand_total:.2f}"
                    })

                messagebox.showinfo(
                    "Export Successful",
                    "Shopping list exported successfully!\n\n"
                    f"Grand Total: ${grand_total:,.2f}\n\n"
                    f"Saved to:\n{output_file}",
                    parent=window
                )

            except Exception as error:
                messagebox.showerror(
                    "Export Failed",
                    str(error),
                    parent=window
                )

        ttk.Button(
            controls,
            text="Add to List",
            command=add_to_list
        ).grid(row=2, column=2, padx=5)

        ttk.Button(
            buttons,
            text="Export Shopping List CSV",
            command=export_shopping_list
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Remove Selected",
            command=remove_from_list
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Clear List",
            command=clear_list
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Close",
            command=window.destroy
        ).pack(side="right", padx=5)

        product_box.current(0)
        update_product_details()
        refresh_shopping_list()



    def exit_application(self):
        """Confirm before closing the application."""

        if messagebox.askyesno(
            "Exit WIMF",
            "Are you sure you want to exit WIMF?",
            parent=self.root
        ):
            self.root.destroy()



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
