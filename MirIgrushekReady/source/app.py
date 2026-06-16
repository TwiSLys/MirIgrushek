import sqlite3
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk


if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "mir_igrushek.db"
RESOURCES_DIR = BASE_DIR / "resources"

COLOR_BG = "#FFFFFF"
COLOR_PANEL = "#F5DEB3"
COLOR_ACCENT = "#DEB887"
COLOR_DISCOUNT = "#FFDEAD"
COLOR_EMPTY = "#D7ECFF"


class Database:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

    def fetch_all(self, query, params=()):
        return self.connection.execute(query, params).fetchall()

    def fetch_one(self, query, params=()):
        return self.connection.execute(query, params).fetchone()

    def execute(self, query, params=()):
        cursor = self.connection.execute(query, params)
        self.connection.commit()
        return cursor

    def close(self):
        self.connection.close()


class MirIgrushekApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db = Database(DB_PATH)
        self.user = None
        self.edit_window = None
        self.photo_cache = {}

        self.title("МирИгрушек")
        self.geometry("1180x760")
        self.minsize(980, 620)
        self.configure(bg=COLOR_BG)
        self.option_add("*Font", "Arial 10")
        self.set_icon()
        self.show_login()

    def set_icon(self):
        icon_path = RESOURCES_DIR / "icon.ico"
        if icon_path.exists():
            self.iconbitmap(icon_path)

    def clear(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.user = None
        self.clear()
        self.title("МирИгрушек - вход")

        page = tk.Frame(self, bg=COLOR_BG)
        page.pack(fill="both", expand=True)

        form = tk.Frame(page, bg=COLOR_PANEL, padx=28, pady=24)
        form.place(relx=0.5, rely=0.5, anchor="center")

        logo = self.load_image(RESOURCES_DIR / "icon.png", (120, 120))
        if logo:
            tk.Label(form, image=logo, bg=COLOR_PANEL).pack(pady=(0, 10))
            form.logo = logo

        tk.Label(form, text="МирИгрушек", bg=COLOR_PANEL, font=("Arial", 20, "bold")).pack()
        tk.Label(form, text="Авторизация", bg=COLOR_PANEL, font=("Arial", 13)).pack(pady=(4, 18))

        tk.Label(form, text="Логин", bg=COLOR_PANEL, anchor="w").pack(fill="x")
        login_entry = tk.Entry(form, width=34)
        login_entry.pack(pady=(2, 10))

        tk.Label(form, text="Пароль", bg=COLOR_PANEL, anchor="w").pack(fill="x")
        password_entry = tk.Entry(form, show="*", width=34)
        password_entry.pack(pady=(2, 16))

        def login():
            login_value = login_entry.get().strip()
            password_value = password_entry.get().strip()
            row = self.db.fetch_one(
                """
                SELECT users.id, users.full_name, users.login, roles.name AS role
                FROM users
                JOIN roles ON roles.id = users.role_id
                WHERE users.login = ? AND users.password = ?
                """,
                (login_value, password_value),
            )
            if not row:
                messagebox.showerror(
                    "Ошибка входа",
                    "Проверьте логин и пароль. Данные должны совпадать с базой.",
                )
                return
            self.user = dict(row)
            self.show_main()

        tk.Button(form, text="Войти", bg=COLOR_ACCENT, command=login, width=24).pack(pady=(0, 8))
        tk.Button(form, text="Войти как гость", command=self.show_guest, width=24).pack()

        login_entry.bind("<Return>", lambda _: password_entry.focus_set())
        password_entry.bind("<Return>", lambda _: login())

    def show_guest(self):
        self.user = {"id": None, "full_name": "Гость", "role": "Гость"}
        self.show_main()

    def show_main(self):
        self.clear()
        self.title("МирИгрушек - товары")

        header = tk.Frame(self, bg=COLOR_PANEL, padx=16, pady=10)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Список товаров",
            bg=COLOR_PANEL,
            font=("Arial", 16, "bold"),
        ).pack(side="left")

        user_text = f"{self.user['full_name']} | {self.user['role']}"
        tk.Label(header, text=user_text, bg=COLOR_PANEL).pack(side="right", padx=(0, 12))
        tk.Button(header, text="Выйти", command=self.show_login).pack(side="right")

        actions = tk.Frame(self, bg=COLOR_BG, padx=16, pady=10)
        actions.pack(fill="x")

        self.search_var = tk.StringVar()
        self.supplier_var = tk.StringVar(value="Все поставщики")
        self.sort_var = tk.StringVar(value="Без сортировки")

        manager_tools = self.can_filter()
        if manager_tools:
            tk.Label(actions, text="Поиск", bg=COLOR_BG).pack(side="left")
            search_entry = tk.Entry(actions, textvariable=self.search_var, width=32)
            search_entry.pack(side="left", padx=(6, 14))
            search_entry.bind("<KeyRelease>", lambda _: self.refresh_products())

            tk.Label(actions, text="Поставщик", bg=COLOR_BG).pack(side="left")
            supplier_box = ttk.Combobox(
                actions,
                textvariable=self.supplier_var,
                values=self.supplier_options(),
                width=22,
                state="readonly",
            )
            supplier_box.pack(side="left", padx=(6, 14))
            supplier_box.bind("<<ComboboxSelected>>", lambda _: self.refresh_products())

            tk.Label(actions, text="Сортировка", bg=COLOR_BG).pack(side="left")
            sort_box = ttk.Combobox(
                actions,
                textvariable=self.sort_var,
                values=[
                    "Без сортировки",
                    "Цена по возрастанию",
                    "Цена по убыванию",
                    "Остаток по возрастанию",
                    "Остаток по убыванию",
                ],
                width=23,
                state="readonly",
            )
            sort_box.pack(side="left", padx=(6, 14))
            sort_box.bind("<<ComboboxSelected>>", lambda _: self.refresh_products())

        if self.is_admin():
            tk.Button(actions, text="Добавить товар", bg=COLOR_ACCENT, command=self.add_product).pack(
                side="left", padx=(0, 8)
            )
            tk.Button(actions, text="Удалить товар", command=self.delete_product).pack(side="left")

        if self.is_manager_or_admin():
            tk.Button(actions, text="Заказы", bg=COLOR_ACCENT, command=self.show_orders).pack(side="right")

        table_frame = tk.Frame(self, bg=COLOR_BG, padx=16, pady=8)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "article",
            "name",
            "category",
            "supplier",
            "manufacturer",
            "price",
            "discount",
            "stock",
            "unit",
        )
        self.product_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        headings = {
            "article": "Артикул",
            "name": "Наименование",
            "category": "Категория",
            "supplier": "Поставщик",
            "manufacturer": "Производитель",
            "price": "Цена",
            "discount": "Скидка",
            "stock": "Остаток",
            "unit": "Ед.",
        }
        widths = {
            "article": 90,
            "name": 330,
            "category": 150,
            "supplier": 130,
            "manufacturer": 130,
            "price": 90,
            "discount": 70,
            "stock": 70,
            "unit": 60,
        }
        for column in columns:
            self.product_table.heading(column, text=headings[column])
            self.product_table.column(column, width=widths[column], anchor="w")

        self.product_table.tag_configure("discount", background=COLOR_DISCOUNT)
        self.product_table.tag_configure("empty", background=COLOR_EMPTY)
        self.product_table.bind("<<TreeviewSelect>>", lambda _: self.show_product_details())
        self.product_table.bind("<Double-1>", lambda _: self.edit_selected_product())

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.product_table.yview)
        self.product_table.configure(yscrollcommand=scroll.set)
        self.product_table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        details = tk.Frame(self, bg=COLOR_BG, padx=16, pady=10)
        details.pack(fill="x")
        self.photo_label = tk.Label(details, bg=COLOR_BG, width=150, height=100)
        self.photo_label.pack(side="left", padx=(0, 14))
        self.details_text = tk.Text(details, height=6, wrap="word", bg=COLOR_BG)
        self.details_text.pack(side="left", fill="x", expand=True)
        self.details_text.configure(state="disabled")

        self.refresh_products()

    def can_filter(self):
        return self.user["role"] in ("Менеджер", "Администратор")

    def is_manager_or_admin(self):
        return self.user["role"] in ("Менеджер", "Администратор")

    def is_admin(self):
        return self.user["role"] == "Администратор"

    def supplier_options(self):
        rows = self.db.fetch_all("SELECT name FROM suppliers ORDER BY name")
        return ["Все поставщики"] + [row["name"] for row in rows]

    def product_query(self):
        query = """
            SELECT products.*, categories.name AS category, suppliers.name AS supplier,
                   manufacturers.name AS manufacturer
            FROM products
            JOIN categories ON categories.id = products.category_id
            JOIN suppliers ON suppliers.id = products.supplier_id
            JOIN manufacturers ON manufacturers.id = products.manufacturer_id
        """
        filters = []
        params = []

        if self.can_filter():
            search = self.search_var.get().strip().lower()
            if search:
                filters.append(
                    """
                    (lower(products.article) LIKE ? OR lower(products.name) LIKE ?
                     OR lower(products.unit) LIKE ? OR lower(products.description) LIKE ?
                     OR lower(categories.name) LIKE ? OR lower(suppliers.name) LIKE ?
                     OR lower(manufacturers.name) LIKE ?)
                    """
                )
                params.extend([f"%{search}%"] * 7)

            supplier = self.supplier_var.get()
            if supplier != "Все поставщики":
                filters.append("suppliers.name = ?")
                params.append(supplier)

        if filters:
            query += " WHERE " + " AND ".join(filters)

        sort_map = {
            "Цена по возрастанию": "products.price ASC",
            "Цена по убыванию": "products.price DESC",
            "Остаток по возрастанию": "products.stock ASC",
            "Остаток по убыванию": "products.stock DESC",
        }
        sort_value = self.sort_var.get() if self.can_filter() else "Без сортировки"
        query += " ORDER BY " + sort_map.get(sort_value, "products.name ASC")
        return query, params

    def refresh_products(self):
        for item in self.product_table.get_children():
            self.product_table.delete(item)

        query, params = self.product_query()
        for row in self.db.fetch_all(query, params):
            tags = []
            if row["stock"] == 0:
                tags.append("empty")
            elif row["discount"] > 17:
                tags.append("discount")
            price_text = self.price_text(row["price"], row["discount"])
            self.product_table.insert(
                "",
                "end",
                iid=row["article"],
                values=(
                    row["article"],
                    row["name"],
                    row["category"],
                    row["supplier"],
                    row["manufacturer"],
                    price_text,
                    f"{row['discount']}%",
                    row["stock"],
                    row["unit"],
                ),
                tags=tags,
            )
        self.clear_details()

    def price_text(self, price, discount):
        if discount <= 0:
            return f"{price:.2f}"
        final_price = price * (1 - discount / 100)
        return f"{price:.2f} -> {final_price:.2f}"

    def selected_article(self):
        selected = self.product_table.selection()
        return selected[0] if selected else None

    def show_product_details(self):
        article = self.selected_article()
        if not article:
            self.clear_details()
            return

        row = self.db.fetch_one(
            """
            SELECT products.*, categories.name AS category, suppliers.name AS supplier,
                   manufacturers.name AS manufacturer
            FROM products
            JOIN categories ON categories.id = products.category_id
            JOIN suppliers ON suppliers.id = products.supplier_id
            JOIN manufacturers ON manufacturers.id = products.manufacturer_id
            WHERE products.article = ?
            """,
            (article,),
        )
        image = self.load_product_image(row["photo_path"])
        self.photo_label.configure(image=image, text="" if image else "Нет фото")
        self.photo_label.image = image

        final_price = row["price"] * (1 - row["discount"] / 100)
        text = (
            f"Артикул: {row['article']}\n"
            f"{row['name']}\n"
            f"Категория: {row['category']}; поставщик: {row['supplier']}; производитель: {row['manufacturer']}\n"
            f"Цена: {row['price']:.2f}; итоговая цена: {final_price:.2f}; скидка: {row['discount']}%; "
            f"остаток: {row['stock']} {row['unit']}\n"
            f"{row['description'] or ''}"
        )
        self.details_text.configure(state="normal")
        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", text)
        self.details_text.configure(state="disabled")

    def clear_details(self):
        if hasattr(self, "photo_label"):
            self.photo_label.configure(image="", text="")
        if hasattr(self, "details_text"):
            self.details_text.configure(state="normal")
            self.details_text.delete("1.0", "end")
            self.details_text.configure(state="disabled")

    def load_image(self, path, size):
        if not path.exists():
            return None
        cache_key = (str(path), size)
        if cache_key not in self.photo_cache:
            image = Image.open(path)
            image.thumbnail(size)
            self.photo_cache[cache_key] = ImageTk.PhotoImage(image)
        return self.photo_cache[cache_key]

    def load_product_image(self, relative_path):
        path = RESOURCES_DIR / relative_path if relative_path else RESOURCES_DIR / "picture.png"
        if not path.exists():
            path = RESOURCES_DIR / "picture.png"
        return self.load_image(path, (150, 100))

    def add_product(self):
        self.open_product_form()

    def edit_selected_product(self):
        if not self.is_admin():
            return
        article = self.selected_article()
        if not article:
            messagebox.showinfo("Товар", "Выберите товар для редактирования.")
            return
        self.open_product_form(article)

    def open_product_form(self, article=None):
        if self.edit_window and self.edit_window.winfo_exists():
            messagebox.showwarning("Редактирование", "Уже открыта форма редактирования товара.")
            self.edit_window.focus_set()
            return

        product = None
        if article:
            product = self.db.fetch_one("SELECT * FROM products WHERE article = ?", (article,))

        window = tk.Toplevel(self)
        self.edit_window = window
        window.title("Редактирование товара" if product else "Добавление товара")
        window.geometry("560x600")
        window.configure(bg=COLOR_BG)
        window.transient(self)
        window.grab_set()

        fields = {}
        photo_var = tk.StringVar(value=product["photo_path"] if product else "")

        form = tk.Frame(window, bg=COLOR_BG, padx=16, pady=14)
        form.pack(fill="both", expand=True)

        def add_entry(label, key, value="", readonly=False):
            tk.Label(form, text=label, bg=COLOR_BG).pack(anchor="w")
            entry = tk.Entry(form)
            entry.insert(0, "" if value is None else str(value))
            if readonly:
                entry.configure(state="readonly")
            entry.pack(fill="x", pady=(2, 8))
            fields[key] = entry

        add_entry("Артикул", "article", product["article"] if product else "", readonly=bool(product))
        add_entry("Наименование", "name", product["name"] if product else "")
        add_entry("Единица измерения", "unit", product["unit"] if product else "шт.")
        add_entry("Цена", "price", product["price"] if product else "")
        add_entry("Количество на складе", "stock", product["stock"] if product else "0")
        add_entry("Скидка, %", "discount", product["discount"] if product else "0")

        category_box = self.lookup_box(form, "Категория", "categories", product["category_id"] if product else None)
        supplier_box = self.lookup_box(form, "Поставщик", "suppliers", product["supplier_id"] if product else None)
        manufacturer_box = self.lookup_box(form, "Производитель", "manufacturers", product["manufacturer_id"] if product else None)

        tk.Label(form, text="Описание", bg=COLOR_BG).pack(anchor="w")
        description = tk.Text(form, height=4, wrap="word")
        description.insert("1.0", product["description"] if product else "")
        description.pack(fill="x", pady=(2, 8))

        photo_line = tk.Frame(form, bg=COLOR_BG)
        photo_line.pack(fill="x", pady=(0, 10))
        tk.Label(photo_line, textvariable=photo_var, bg=COLOR_BG).pack(side="left", fill="x", expand=True)

        def choose_photo():
            chosen = filedialog.askopenfilename(
                title="Выберите фото товара",
                filetypes=[("Изображения", "*.png;*.jpg;*.jpeg")],
            )
            if chosen:
                photo_var.set(chosen)

        tk.Button(photo_line, text="Выбрать фото", command=choose_photo).pack(side="right")

        buttons = tk.Frame(form, bg=COLOR_BG)
        buttons.pack(fill="x", pady=(8, 0))

        def save():
            try:
                article_value = fields["article"].get().strip()
                name_value = fields["name"].get().strip()
                unit_value = fields["unit"].get().strip()
                price_value = float(fields["price"].get().replace(",", "."))
                stock_value = int(fields["stock"].get())
                discount_value = int(fields["discount"].get())

                if not article_value or not name_value or not unit_value:
                    raise ValueError("Заполните артикул, наименование и единицу измерения.")
                if price_value < 0 or stock_value < 0 or not 0 <= discount_value <= 100:
                    raise ValueError("Цена, остаток и скидка должны быть в допустимых пределах.")

                photo_path = self.save_photo(photo_var.get(), product["photo_path"] if product else None)
                params = (
                    name_value,
                    unit_value,
                    price_value,
                    supplier_box.selected_id(),
                    manufacturer_box.selected_id(),
                    category_box.selected_id(),
                    discount_value,
                    stock_value,
                    description.get("1.0", "end").strip(),
                    photo_path,
                )
                if product:
                    self.db.execute(
                        """
                        UPDATE products
                        SET name = ?, unit = ?, price = ?, supplier_id = ?, manufacturer_id = ?,
                            category_id = ?, discount = ?, stock = ?, description = ?, photo_path = ?
                        WHERE article = ?
                        """,
                        params + (article_value,),
                    )
                else:
                    self.db.execute(
                        """
                        INSERT INTO products(article, name, unit, price, supplier_id, manufacturer_id,
                                             category_id, discount, stock, description, photo_path)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (article_value,) + params,
                    )
                self.refresh_products()
                window.destroy()
                messagebox.showinfo("Товар", "Данные товара сохранены.")
            except sqlite3.IntegrityError as error:
                messagebox.showerror("Ошибка сохранения", f"Проверьте уникальность артикула.\n{error}")
            except ValueError as error:
                messagebox.showerror("Ошибка ввода", str(error))

        tk.Button(buttons, text="Сохранить", bg=COLOR_ACCENT, command=save).pack(side="left")
        tk.Button(buttons, text="Отмена", command=window.destroy).pack(side="left", padx=8)

    def lookup_box(self, parent, label, table, selected_id=None):
        title_column = "address" if table == "pickup_points" else "name"
        rows = self.db.fetch_all(f"SELECT id, {title_column} AS title FROM {table} ORDER BY {title_column}")
        values = [f"{row['id']} | {row['title']}" for row in rows]
        tk.Label(parent, text=label, bg=COLOR_BG).pack(anchor="w")
        combo = ttk.Combobox(parent, values=values, state="readonly")
        if selected_id:
            for index, value in enumerate(values):
                if value.startswith(f"{selected_id} |"):
                    combo.current(index)
                    break
        else:
            combo.current(0)
        combo.pack(fill="x", pady=(2, 8))
        combo.selected_id = lambda: int(combo.get().split("|", 1)[0].strip())
        return combo

    def save_photo(self, source, old_relative_path):
        if not source:
            return old_relative_path
        source_path = Path(source)
        if not source_path.exists():
            return source
        products_dir = RESOURCES_DIR / "products"
        products_dir.mkdir(exist_ok=True)
        target = products_dir / source_path.name
        if source_path.resolve() != target.resolve():
            image = Image.open(source_path)
            image.thumbnail((300, 200))
            image.save(target)
        if old_relative_path and old_relative_path != f"products/{target.name}":
            old_path = RESOURCES_DIR / old_relative_path
            if old_path.exists():
                old_path.unlink()
        return f"products/{target.name}"

    def delete_product(self):
        article = self.selected_article()
        if not article:
            messagebox.showinfo("Удаление", "Выберите товар.")
            return
        used = self.db.fetch_one("SELECT id FROM order_items WHERE product_article = ? LIMIT 1", (article,))
        if used:
            messagebox.showwarning("Удаление запрещено", "Товар присутствует в заказе, поэтому удалить его нельзя.")
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранный товар?"):
            self.db.execute("DELETE FROM products WHERE article = ?", (article,))
            self.refresh_products()

    def show_orders(self):
        self.clear()
        self.title("МирИгрушек - заказы")

        header = tk.Frame(self, bg=COLOR_PANEL, padx=16, pady=10)
        header.pack(fill="x")
        tk.Label(header, text="Заказы", bg=COLOR_PANEL, font=("Arial", 16, "bold")).pack(side="left")
        tk.Label(header, text=f"{self.user['full_name']} | {self.user['role']}", bg=COLOR_PANEL).pack(
            side="right", padx=(0, 12)
        )
        tk.Button(header, text="Назад", command=self.show_main).pack(side="right")

        actions = tk.Frame(self, bg=COLOR_BG, padx=16, pady=10)
        actions.pack(fill="x")
        if self.is_admin():
            tk.Button(actions, text="Добавить заказ", bg=COLOR_ACCENT, command=self.open_order_form).pack(
                side="left", padx=(0, 8)
            )
            tk.Button(actions, text="Удалить заказ", command=self.delete_order).pack(side="left")

        columns = ("id", "status", "point", "order_date", "delivery_date", "customer", "code", "items")
        self.order_table = ttk.Treeview(self, columns=columns, show="headings")
        headings = {
            "id": "Номер",
            "status": "Статус",
            "point": "Пункт выдачи",
            "order_date": "Дата заказа",
            "delivery_date": "Дата выдачи",
            "customer": "Клиент",
            "code": "Код",
            "items": "Состав",
        }
        widths = {"id": 70, "status": 100, "point": 220, "order_date": 110, "delivery_date": 110, "customer": 190, "code": 80, "items": 280}
        for column in columns:
            self.order_table.heading(column, text=headings[column])
            self.order_table.column(column, width=widths[column], anchor="w")
        self.order_table.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.order_table.bind("<Double-1>", lambda _: self.edit_selected_order())
        self.refresh_orders()

    def refresh_orders(self):
        for item in self.order_table.get_children():
            self.order_table.delete(item)
        rows = self.db.fetch_all(
            """
            SELECT orders.id, orders.order_date, orders.delivery_date, orders.receive_code,
                   pickup_points.address, order_statuses.name AS status, users.full_name AS customer
            FROM orders
            JOIN pickup_points ON pickup_points.id = orders.pickup_point_id
            JOIN order_statuses ON order_statuses.id = orders.status_id
            LEFT JOIN users ON users.id = orders.customer_id
            ORDER BY orders.id
            """
        )
        for row in rows:
            items = self.order_items_text(row["id"])
            self.order_table.insert(
                "",
                "end",
                iid=row["id"],
                values=(
                    row["id"],
                    row["status"],
                    row["address"],
                    row["order_date"] or "",
                    row["delivery_date"] or "",
                    row["customer"] or "",
                    row["receive_code"],
                    items,
                ),
            )

    def order_items_text(self, order_id):
        rows = self.db.fetch_all(
            "SELECT product_article, quantity FROM order_items WHERE order_id = ? ORDER BY id",
            (order_id,),
        )
        return ", ".join(f"{row['product_article']} x {row['quantity']}" for row in rows)

    def selected_order_id(self):
        selected = self.order_table.selection()
        return int(selected[0]) if selected else None

    def edit_selected_order(self):
        if not self.is_admin():
            return
        order_id = self.selected_order_id()
        if order_id:
            self.open_order_form(order_id)

    def open_order_form(self, order_id=None):
        order = None
        if order_id:
            order = self.db.fetch_one("SELECT * FROM orders WHERE id = ?", (order_id,))

        window = tk.Toplevel(self)
        window.title("Редактирование заказа" if order else "Добавление заказа")
        window.geometry("620x430")
        window.configure(bg=COLOR_BG)
        window.transient(self)
        window.grab_set()

        form = tk.Frame(window, bg=COLOR_BG, padx=16, pady=14)
        form.pack(fill="both", expand=True)

        id_var = tk.StringVar(value=str(order["id"]) if order else "")
        order_date = tk.StringVar(value=order["order_date"] if order else "")
        delivery_date = tk.StringVar(value=order["delivery_date"] if order else "")
        code_var = tk.StringVar(value=str(order["receive_code"]) if order else "")

        self.label_entry(form, "Номер заказа", id_var, readonly=bool(order))
        status_box = self.lookup_box(form, "Статус", "order_statuses", order["status_id"] if order else None)
        point_box = self.lookup_box(form, "Пункт выдачи", "pickup_points", order["pickup_point_id"] if order else None)
        self.label_entry(form, "Дата заказа (ГГГГ-ММ-ДД)", order_date)
        self.label_entry(form, "Дата выдачи (ГГГГ-ММ-ДД)", delivery_date)
        self.label_entry(form, "Код получения", code_var)

        tk.Label(form, text="Клиент", bg=COLOR_BG).pack(anchor="w")
        customers = self.db.fetch_all(
            """
            SELECT users.id, users.full_name
            FROM users JOIN roles ON roles.id = users.role_id
            WHERE roles.name = 'Авторизированный клиент'
            ORDER BY users.full_name
            """
        )
        customer_values = [""] + [f"{row['id']} | {row['full_name']}" for row in customers]
        customer_box = ttk.Combobox(form, values=customer_values, state="readonly")
        customer_box.current(0)
        if order and order["customer_id"]:
            for index, value in enumerate(customer_values):
                if value.startswith(f"{order['customer_id']} |"):
                    customer_box.current(index)
                    break
        customer_box.pack(fill="x", pady=(2, 8))

        tk.Label(form, text="Состав заказа: Артикул, количество, Артикул, количество", bg=COLOR_BG).pack(anchor="w")
        items_text = tk.Entry(form)
        items_text.insert(0, self.order_items_plain(order_id) if order else "")
        items_text.pack(fill="x", pady=(2, 12))

        def save():
            try:
                new_id = int(id_var.get())
                code = int(code_var.get())
                customer_id = None
                if customer_box.get():
                    customer_id = int(customer_box.get().split("|", 1)[0])
                item_pairs = self.parse_order_items(items_text.get())
                if not item_pairs:
                    raise ValueError("Добавьте хотя бы один товар в заказ.")

                params = (
                    new_id,
                    order_date.get().strip() or None,
                    delivery_date.get().strip() or None,
                    point_box.selected_id(),
                    customer_id,
                    code,
                    status_box.selected_id(),
                )
                if order:
                    self.db.execute(
                        """
                        UPDATE orders
                        SET order_date = ?, delivery_date = ?, pickup_point_id = ?,
                            customer_id = ?, receive_code = ?, status_id = ?
                        WHERE id = ?
                        """,
                        params[1:] + (new_id,),
                    )
                    self.db.execute("DELETE FROM order_items WHERE order_id = ?", (new_id,))
                else:
                    self.db.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", params)

                for article, quantity in item_pairs:
                    self.db.execute(
                        "INSERT INTO order_items(order_id, product_article, quantity) VALUES (?, ?, ?)",
                        (new_id, article, quantity),
                    )
                self.refresh_orders()
                window.destroy()
                messagebox.showinfo("Заказ", "Данные заказа сохранены.")
            except sqlite3.IntegrityError as error:
                messagebox.showerror("Ошибка сохранения", f"Проверьте номер заказа и артикулы.\n{error}")
            except ValueError as error:
                messagebox.showerror("Ошибка ввода", str(error))

        button_line = tk.Frame(form, bg=COLOR_BG)
        button_line.pack(fill="x")
        tk.Button(button_line, text="Сохранить", bg=COLOR_ACCENT, command=save).pack(side="left")
        tk.Button(button_line, text="Отмена", command=window.destroy).pack(side="left", padx=8)

    def label_entry(self, parent, label, variable, readonly=False):
        tk.Label(parent, text=label, bg=COLOR_BG).pack(anchor="w")
        entry = tk.Entry(parent, textvariable=variable)
        if readonly:
            entry.configure(state="readonly")
        entry.pack(fill="x", pady=(2, 8))
        return entry

    def order_items_plain(self, order_id):
        rows = self.db.fetch_all(
            "SELECT product_article, quantity FROM order_items WHERE order_id = ? ORDER BY id",
            (order_id,),
        )
        parts = []
        for row in rows:
            parts.extend([row["product_article"], str(row["quantity"])])
        return ", ".join(parts)

    def parse_order_items(self, value):
        parts = [part.strip() for part in value.split(",") if part.strip()]
        if len(parts) % 2:
            raise ValueError("Состав заказа должен содержать пары: артикул и количество.")
        result = []
        for article, quantity_text in zip(parts[0::2], parts[1::2]):
            quantity = int(quantity_text)
            if quantity <= 0:
                raise ValueError("Количество товара должно быть больше нуля.")
            exists = self.db.fetch_one("SELECT article FROM products WHERE article = ?", (article,))
            if not exists:
                raise ValueError(f"Товар с артикулом {article} не найден.")
            result.append((article, quantity))
        return result

    def delete_order(self):
        order_id = self.selected_order_id()
        if not order_id:
            messagebox.showinfo("Удаление", "Выберите заказ.")
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранный заказ?"):
            self.db.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            self.refresh_orders()

    def destroy(self):
        self.db.close()
        super().destroy()


if __name__ == "__main__":
    if not DB_PATH.exists():
        messagebox.showerror("База данных", "Файл mir_igrushek.db не найден рядом с приложением.")
    else:
        app = MirIgrushekApp()
        app.mainloop()
