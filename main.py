import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
import csv
import re
import os
from datetime import datetime

# --- ПАЛИТРА: розовый + голубой + белый ---
COLOR_WHITE = "#FFFFFF"        # Белый — основной фон
COLOR_PINK = "#FFB6C1"         # Розовый — шапка, акценты
COLOR_PINK_DARK = "#FF69B4"    # Темно-розовый — выделение
COLOR_BLUE = "#87CEEB"         # Голубой — кнопки, панель
COLOR_BLUE_DARK = "#5DADE2"    # Темно-голубой — заголовки таблицы
COLOR_TEXT = "#2C3E50"         # Текст

FONT_MAIN = ("Segoe UI", 11)
FONT_HEADER = ("Segoe UI", 18, "bold")
FONT_LABEL = ("Segoe UI", 11)
FONT_BTN = ("Segoe UI", 11, "bold")

# --- БД ---
DB_CONFIG = {
    "dbname": "partners_db",
    "user": "password1234",
    "password": "1234",
    "host": "localhost",
    "port": "5432"
}

def get_db_connection():
    try:
        return psycopg2.connect(**DB_CONFIG)
    except Exception as e:
        messagebox.showerror("Ошибка БД", f"Не удалось подключиться:\n{e}")
        return None

# Стиль таблицы
style = ttk.Style()
style.theme_use('clam')
style.configure("Treeview", background=COLOR_WHITE, foreground=COLOR_TEXT,
                fieldbackground=COLOR_WHITE, font=FONT_MAIN, rowheight=28)
style.configure("Treeview.Heading", background=COLOR_BLUE_DARK,
                foreground="white", font=FONT_BTN)
style.map("Treeview", background=[('selected', COLOR_PINK)])


class PartnerForm:
    """Окно добавления/редактирования партнёра"""

    def __init__(self, parent_app, partner_id=None):
        self.parent_app = parent_app
        self.partner_id = partner_id
        self.window = tk.Toplevel(parent_app.root)
        title = "Добавление партнёра" if not partner_id else "Редактирование партнёра"
        self.window.title(title)
        self.window.geometry("580x650")
        self.window.configure(bg=COLOR_WHITE)
        self.window.resizable(False, False)

        # Центрирование
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - 290
        y = (self.window.winfo_screenheight() // 2) - 325
        self.window.geometry(f"+{x}+{y}")

        self.create_widgets()
        if partner_id:
            self.load_partner_data()

    def create_widgets(self):
        # Розовая шапка
        header = tk.Frame(self.window, bg=COLOR_PINK, height=55)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=self.window.title(), font=("Segoe UI", 15, "bold"),
                 bg=COLOR_PINK, fg="white").pack(pady=15)

        # Голубая полоса-разделитель
        tk.Frame(self.window, bg=COLOR_BLUE, height=3).pack(fill="x")

        # Форма
        form_frame = tk.Frame(self.window, bg=COLOR_WHITE)
        form_frame.pack(fill="both", expand=True, padx=40, pady=20)

        def add_field(label_text, row):
            tk.Label(form_frame, text=label_text, bg=COLOR_WHITE,
                     fg=COLOR_TEXT, font=FONT_LABEL, anchor="w").grid(
                row=row, column=0, sticky="w", pady=(10, 2))
            entry = tk.Entry(form_frame, font=FONT_MAIN, bd=2, relief="solid",
                             width=32, highlightthickness=0)
            entry.grid(row=row, column=1, pady=(10, 2), ipady=5)
            return entry

        self.name_entry = add_field("Наименование:", 0)

        tk.Label(form_frame, text="Тип партнёра:", bg=COLOR_WHITE,
                 fg=COLOR_TEXT, font=FONT_LABEL, anchor="w").grid(
            row=1, column=0, sticky="w", pady=(10, 2))
        self.type_var = tk.StringVar()
        self.type_combo = ttk.Combobox(form_frame, textvariable=self.type_var,
                                       state="readonly", font=FONT_MAIN, width=30)
        self.type_combo.grid(row=1, column=1, pady=(10, 2), ipady=5)
        self.load_types()

        self.address_entry = add_field("Юридический адрес:", 2)
        self.inn_entry = add_field("ИНН:", 3)
        self.director_entry = add_field("ФИО директора:", 4)
        self.phone_entry = add_field("Телефон:", 5)
        self.email_entry = add_field("Email:", 6)
        self.rating_entry = add_field("Рейтинг (≥ 0):", 7)

        # Кнопки: розовая + голубая
        btn_frame = tk.Frame(self.window, bg=COLOR_WHITE)
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Сохранить", command=self.save_partner,
                  bg=COLOR_PINK, fg="white", font=FONT_BTN,
                  relief="flat", padx=25, pady=10, cursor="hand2",
                  activebackground=COLOR_PINK_DARK).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Назад", command=self.window.destroy,
                  bg=COLOR_BLUE, fg="white", font=FONT_BTN,
                  relief="flat", padx=25, pady=10, cursor="hand2",
                  activebackground=COLOR_BLUE_DARK).pack(side="left", padx=10)

    def load_types(self):
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM partner_type ORDER BY name")
            self.types = cursor.fetchall()
            self.type_combo["values"] = [t[1] for t in self.types]
            cursor.close()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить типы:\n{e}")
        finally:
            conn.close()

    def load_partner_data(self):
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            cursor.execute("""SELECT name, partner_type_id, legal_address, inn,
                              director_fio, phone, email, rating FROM partner WHERE id=%s""",
                           (self.partner_id,))
            row = cursor.fetchone()
            if row:
                self.name_entry.insert(0, row[0] or "")
                self.type_var.set(self.get_type_name(row[1]))
                self.address_entry.insert(0, row[2] or "")
                self.inn_entry.insert(0, row[3] or "")
                self.director_entry.insert(0, row[4] or "")
                self.phone_entry.insert(0, row[5] or "")
                self.email_entry.insert(0, row[6] or "")
                self.rating_entry.insert(0, str(row[7] or 0))
            cursor.close()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{e}")
        finally:
            conn.close()

    def get_type_name(self, type_id):
        for t in self.types:
            if t[0] == type_id: return t[1]
        return ""

    def get_type_id(self, type_name):
        for t in self.types:
            if t[1] == type_name: return t[0]
        return None

    def validate(self):
        """Валидация: email, телефон, рейтинг"""
        if not self.name_entry.get().strip():
            self.name_entry.focus()
            return False, "Наименование не может быть пустым"

        phone = self.phone_entry.get().strip()
        if phone and not re.match(r'^[\d\+\-\(\)\s]+$', phone):
            self.phone_entry.focus()
            return False, "Телефон может содержать только цифры, +, -, (, )"

        email = self.email_entry.get().strip()
        if email and ('@' not in email or '.' not in email.split('@')[-1]):
            self.email_entry.focus()
            return False, "Некорректный email: проверьте наличие @ и домена"

        rating_text = self.rating_entry.get().strip()
        if rating_text:
            try:
                if int(rating_text) < 0:
                    self.rating_entry.focus()
                    return False, "Рейтинг не может быть отрицательным"
            except ValueError:
                self.rating_entry.focus()
                return False, "Рейтинг должен быть целым числом"
        return True, ""

    def save_partner(self):
        ok, error = self.validate()
        if not ok:
            messagebox.showwarning("Ошибка ввода", error, icon="warning")
            return

        type_id = self.get_type_id(self.type_var.get())
        if not type_id:
            messagebox.showwarning("Ошибка", "Выберите тип партнёра", icon="warning")
            return

        rating = int(self.rating_entry.get()) if self.rating_entry.get().strip() else 0

        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            if self.partner_id:
                cursor.execute("""UPDATE partner SET name=%s, partner_type_id=%s,
                                  legal_address=%s, inn=%s, director_fio=%s,
                                  phone=%s, email=%s, rating=%s WHERE id=%s""",
                               (self.name_entry.get(), type_id, self.address_entry.get(),
                                self.inn_entry.get(), self.director_entry.get(),
                                self.phone_entry.get(), self.email_entry.get(),
                                rating, self.partner_id))
            else:
                cursor.execute("""INSERT INTO partner (name, partner_type_id, legal_address,
                                  inn, director_fio, phone, email, rating)
                                  VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                               (self.name_entry.get(), type_id, self.address_entry.get(),
                                self.inn_entry.get(), self.director_entry.get(),
                                self.phone_entry.get(), self.email_entry.get(), rating))
            conn.commit()
            cursor.close()
            messagebox.showinfo("Успех", "Данные партнёра сохранены", icon="info")
            self.window.destroy()
            self.parent_app.load_partners()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Ошибка", f"Не удалось сохранить:\n{e}", icon="error")
        finally:
            conn.close()


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Учёт партнёров производителя игрушек")
        self.root.geometry("1150x680")
        self.root.configure(bg=COLOR_WHITE)
        self.current_user = {"login": "admin", "role": "admin"}
        self.create_widgets()
        self.load_partners()

    def create_widgets(self):
        # === РОЗОВАЯ ШАПКА ===
        header = tk.Frame(self.root, bg=COLOR_PINK, height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Учёт партнёров производителя игрушек",
                 font=FONT_HEADER, bg=COLOR_PINK, fg="white").pack(pady=25)

        # Голубая полоса-разделитель
        tk.Frame(self.root, bg=COLOR_BLUE, height=4).pack(fill="x")

        # === ГОЛУБАЯ ПАНЕЛЬ ПОИСКА ===
        search_frame = tk.Frame(self.root, bg=COLOR_BLUE, height=60)
        search_frame.pack(fill="x")
        search_frame.pack_propagate(False)

        tk.Label(search_frame, text="Поиск:", bg=COLOR_BLUE, fg="white",
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=(30, 5), pady=15)
        self.search_var = tk.StringVar()
        tk.Entry(search_frame, textvariable=self.search_var, font=FONT_MAIN,
                 width=30, bd=2, relief="solid").pack(side="left", padx=5, pady=15, ipady=5)

        tk.Label(search_frame, text="Тип:", bg=COLOR_BLUE, fg="white",
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=(20, 5))
        self.type_var = tk.StringVar(value="Все")
        ttk.Combobox(search_frame, textvariable=self.type_var,
                     values=["Все", "ООО", "ЗАО", "ПАО", "ИП"],
                     state="readonly", font=FONT_MAIN, width=15).pack(side="left", padx=5, ipady=5)

        tk.Button(search_frame, text="Найти", command=self.load_partners,
                  bg=COLOR_PINK, fg="white", font=FONT_BTN, relief="flat",
                  padx=20, pady=5, cursor="hand2",
                  activebackground=COLOR_PINK_DARK).pack(side="left", padx=15, pady=15)

        # === БЕЛАЯ ОБЛАСТЬ С ТАБЛИЦЕЙ ===
        table_frame = tk.Frame(self.root, bg=COLOR_WHITE)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        columns = ("id", "name", "type", "address", "phone", "email", "rating")
        headers = ["ID", "Наименование", "Тип", "Адрес", "Телефон", "Email", "Рейтинг"]
        widths = [60, 260, 90, 320, 140, 200, 90]

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        for col, text, w in zip(columns, headers, widths):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w,
                             anchor="center" if col in ("id", "type", "rating") else "w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.open_edit_partner())

        # === НИЖНЯЯ ПАНЕЛЬ КНОПОК ===
        btn_frame = tk.Frame(self.root, bg=COLOR_WHITE)
        btn_frame.pack(fill="x", padx=30, pady=(0, 20))

        # Голубые кнопки
        blue_btn = {"bg": COLOR_BLUE, "fg": "white", "font": FONT_BTN,
                    "relief": "flat", "padx": 18, "pady": 10, "cursor": "hand2",
                    "activebackground": COLOR_BLUE_DARK}
        tk.Button(btn_frame, text="Добавить партнёра", command=self.open_add_partner, **blue_btn).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Редактировать", command=self.open_edit_partner, **blue_btn).pack(side="left", padx=5)
        tk.Button(btn_frame, text="История реализации", command=self.open_history, **blue_btn).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Экспорт в CSV", command=self.export_to_csv, **blue_btn).pack(side="left", padx=5)

        # Розовая кнопка выхода
        tk.Button(btn_frame, text="Выход", command=self.root.quit,
                  bg=COLOR_PINK, fg="white", font=FONT_BTN, relief="flat",
                  padx=25, pady=10, cursor="hand2",
                  activebackground=COLOR_PINK_DARK).pack(side="right", padx=5)

    def load_partners(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            query = """SELECT p.id, p.name, pt.name, p.legal_address, p.phone, p.email, p.rating
                       FROM partner p LEFT JOIN partner_type pt ON p.partner_type_id = pt.id WHERE 1=1"""
            params = []
            s = self.search_var.get().strip()
            if s:
                query += " AND (p.name ILIKE %s OR p.director_fio ILIKE %s)"
                params += [f"%{s}%", f"%{s}%"]
            if self.type_var.get() != "Все":
                query += " AND pt.name = %s"
                params.append(self.type_var.get())
            query += " ORDER BY p.name"
            cursor.execute(query, params)
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Информация",
                                    "Партнёры по заданным критериям не найдены", icon="info")
            for row in rows:
                self.tree.insert("", "end", values=row)
            cursor.close()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка загрузки:\n{e}", icon="error")
        finally:
            conn.close()

    def open_add_partner(self):
        PartnerForm(self)

    def open_edit_partner(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите партнёра", icon="warning")
            return
        partner_id = self.tree.item(selected[0])['values'][0]
        PartnerForm(self, partner_id)

    def open_history(self):
        messagebox.showinfo("Информация", "Окно истории — на следующем шаге", icon="info")

    def export_to_csv(self):
        rows = [self.tree.item(i)['values'] for i in self.tree.get_children()]
        if not rows:
            messagebox.showwarning("Внимание", "Нет данных для экспорта", icon="warning")
            return
        try:
            path = os.path.join(os.path.expanduser("~"), "Documents",
                                f"partners_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ID", "Наименование", "Тип", "Адрес", "Телефон", "Email", "Рейтинг"])
                w.writerows(rows)
            messagebox.showinfo("Успех", f"Экспортировано в:\n{path}", icon="info")
        except PermissionError:
            messagebox.showerror("Ошибка", "Файл занят другой программой", icon="error")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка экспорта:\n{e}", icon="error")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()