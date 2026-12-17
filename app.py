import customtkinter as ctk
from tkinter import messagebox, ttk
import library_service as svc

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class LibraryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Library Management System")
        self.geometry("1180x820")
        self.minsize(980, 620)

        # Password required for book catalog management, member directory, and book return
        self.admin_password = "2368"
        self.is_admin = False
        self.require_admin_for_return = True

        # Refined light palette
        self.bg_app = "#f4f6f9"
        self.bg_card = "#ffffff"
        self.bg_subtle = "#f8fafc"
        self.border_col = "#dbe3ec"
        self.text_main = "#0f172a"
        self.text_muted = "#526071"
        self.accent_blue = "#1d4ed8"
        self.accent_blue_hover = "#1e40af"

        self.configure(fg_color=self.bg_app)
        self._configure_styles()
        self._build_ui()
        self._update_admin_ui()
        self.refresh_books()
        self.refresh_members()
        self.refresh_loans()
        self.load_member_profile(silent=True)

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Clean.Treeview",
            background="#ffffff",
            foreground="#0f172a",
            fieldbackground="#ffffff",
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Clean.Treeview.Heading",
            background="#eef2f6",
            foreground="#1e293b",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=(8, 6),
        )
        style.map(
            "Clean.Treeview",
            background=[("selected", "#1d4ed8")],
            foreground=[("selected", "#ffffff")],
        )

    def _require_admin(self) -> bool:
        if self.is_admin:
            return True
        dialog = ctk.CTkInputDialog(
            text="Enter admin password to continue:",
            title="Admin Authentication",
        )
        entered = dialog.get_input()
        if entered is None:
            return False
        if entered == self.admin_password:
            self.is_admin = True
            self._update_admin_ui()
            messagebox.showinfo("Admin Access", "Admin mode enabled.")
            return True
        messagebox.showerror("Access Denied", "Incorrect admin password.")
        return False

    def toggle_admin_mode(self):
        if self.is_admin:
            self.is_admin = False
            self._update_admin_ui()
            messagebox.showinfo("Admin Mode", "Logged out from admin mode.")
        else:
            self._require_admin()

    def _update_admin_ui(self):
        if self.is_admin:
            self.admin_badge.configure(text="● Role: ADMIN", text_color="#15803d")
            self.admin_btn.configure(
                text="Admin Logout",
                fg_color="#64748b",
                hover_color="#475569",
                text_color="#ffffff",
            )
        else:
            self.admin_badge.configure(text="○ Role: Guest / Member", text_color="#475569")
            self.admin_btn.configure(
                text="Admin Login",
                fg_color="#eef2f6",
                hover_color="#e2e8f0",
                text_color="#0f172a",
            )

    def _make_card(self, parent, row: int, pady=(5, 5), padx=14, sticky="ew"):
        card = ctk.CTkFrame(
            parent,
            corner_radius=15,
            fg_color=self.bg_card,
            border_width=1,
            border_color=self.border_col,
        )
        card.grid(row=row, column=0, padx=padx, pady=pady, sticky=sticky)
        return card

    def _style_entry(self, parent, textvariable, placeholder="", width=None, height=30, fg=None):
        kwargs = {
            "textvariable": textvariable,
            "height": height,
            "corner_radius": 9,
            "fg_color": fg or self.bg_subtle,
            "border_color": self.border_col,
            "border_width": 1,
            "text_color": self.text_main,
            "placeholder_text_color": "#94a3b8",
        }
        if placeholder:
            kwargs["placeholder_text"] = placeholder
        if width is not None:
            kwargs["width"] = width
        return ctk.CTkEntry(parent, **kwargs)

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Full-page vertical scrollbar container
        self.page_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=self.bg_app,
            corner_radius=0,
            scrollbar_button_color="#cbd5e1",
            scrollbar_button_hover_color="#94a3b8",
        )
        self.page_scroll.grid(row=0, column=0, sticky="nsew")
        self.page_scroll.grid_columnconfigure(0, weight=1)

        root = self.page_scroll

        # 1. Header Card: Brand + Search + Role/Auth
        header_card = self._make_card(root, row=0, pady=(10, 5))
        header_card.grid_columnconfigure(1, weight=1)
        header_card.grid_columnconfigure(2, weight=0)

        title_box = ctk.CTkFrame(header_card, fg_color="transparent")
        title_box.grid(row=0, column=0, padx=16, pady=9, sticky="w")
        ctk.CTkLabel(
            title_box,
            text="Library Management System",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=self.text_main,
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_box,
            text="System Analysis & Design  •  Python, CustomTkinter & MySQL",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=self.text_muted,
        ).pack(anchor="w", pady=(1, 0))

        search_box = ctk.CTkFrame(header_card, fg_color="transparent")
        search_box.grid(row=0, column=1, padx=10, pady=9, sticky="e")

        self.search_var = ctk.StringVar()
        self.search_entry = self._style_entry(
            search_box,
            textvariable=self.search_var,
            placeholder="Search title, author, or ISBN...",
            width=220,
            height=32,
        )
        self.search_entry.pack(side="left", padx=(0, 8))
        self.search_entry.bind("<Return>", lambda _e: self.refresh_books())

        ctk.CTkButton(
            search_box,
            text="Search",
            width=78,
            height=32,
            corner_radius=9,
            fg_color=self.accent_blue,
            hover_color=self.accent_blue_hover,
            command=self.refresh_books,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            search_box,
            text="Reset",
            width=68,
            height=32,
            corner_radius=9,
            fg_color="#eef2f6",
            hover_color="#e2e8f0",
            text_color=self.text_main,
            command=self._reset_search,
        ).pack(side="left")

        admin_box = ctk.CTkFrame(header_card, fg_color="transparent")
        admin_box.grid(row=0, column=2, padx=(6, 16), pady=9, sticky="e")

        self.admin_badge = ctk.CTkLabel(
            admin_box,
            text="○ Role: Guest / Member",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.text_muted,
        )
        self.admin_badge.pack(anchor="e")

        self.admin_btn = ctk.CTkButton(
            admin_box,
            text="Admin Login",
            width=110,
            height=28,
            corner_radius=9,
            border_width=1,
            border_color=self.border_col,
            command=self.toggle_admin_mode,
        )
        self.admin_btn.pack(anchor="e", pady=(2, 0))

        # 2. Book Catalog CRUD Card
        form_card = self._make_card(root, row=1, pady=5)
        for col in range(8):
            form_card.grid_columnconfigure(col, weight=1 if col in (1, 3, 5) else 0)

        ctk.CTkLabel(
            form_card,
            text="Book Catalog Management",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.text_main,
        ).grid(row=0, column=0, columnspan=8, padx=16, pady=(8, 2), sticky="w")

        self.title_var = ctk.StringVar()
        self.author_var = ctk.StringVar()
        self.isbn_var = ctk.StringVar()
        self.copies_var = ctk.StringVar(value="1")

        ctk.CTkLabel(form_card, text="Title", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=0, padx=(16, 6), pady=3, sticky="w"
        )
        self._style_entry(form_card, self.title_var, placeholder="Book title").grid(
            row=1, column=1, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkLabel(form_card, text="Author", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=2, padx=(10, 6), pady=3, sticky="w"
        )
        self._style_entry(form_card, self.author_var, placeholder="Author name").grid(
            row=1, column=3, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkLabel(form_card, text="ISBN", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=4, padx=(10, 6), pady=3, sticky="w"
        )
        self._style_entry(form_card, self.isbn_var, placeholder="978-...").grid(
            row=1, column=5, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkLabel(form_card, text="Copies", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=6, padx=(10, 6), pady=3, sticky="w"
        )
        self._style_entry(form_card, self.copies_var, width=70).grid(
            row=1, column=7, padx=(4, 16), pady=3, sticky="e"
        )

        btn_row = ctk.CTkFrame(form_card, fg_color="transparent")
        btn_row.grid(row=2, column=0, columnspan=8, padx=16, pady=(4, 9), sticky="w")

        ctk.CTkButton(
            btn_row,
            text="+ Add Book",
            height=30,
            corner_radius=9,
            fg_color="#15803d",
            hover_color="#166534",
            command=self.on_add,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="Update Book",
            height=30,
            corner_radius=9,
            fg_color=self.accent_blue,
            hover_color=self.accent_blue_hover,
            command=self.on_update,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="Delete Book",
            height=30,
            corner_radius=9,
            fg_color="#b91c1c",
            hover_color="#991b1b",
            command=self.on_delete,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="Clear",
            width=74,
            height=30,
            corner_radius=9,
            fg_color="#eef2f6",
            hover_color="#e2e8f0",
            text_color=self.text_main,
            command=self._clear_book_form,
        ).pack(side="left")

        # 3. Books Table Card (comfortable height inside full-page scroll)
        table_card = self._make_card(root, row=2, pady=5)
        table_card.grid_columnconfigure(0, weight=1)

        cols = ("id", "title", "author", "isbn", "total", "available")
        self.tree = ttk.Treeview(table_card, columns=cols, height=7, show="headings", style="Clean.Treeview")
        widths = {"id": 60, "title": 350, "author": 225, "isbn": 165, "total": 90, "available": 100}
        headers = {
            "id": "ID",
            "title": "Title",
            "author": "Author",
            "isbn": "ISBN",
            "total": "Total",
            "available": "Available",
        }
        for c in cols:
            self.tree.heading(c, text=headers[c])
            self.tree.column(c, width=widths[c], anchor="center" if c in ("id", "total", "available") else "w")

        scrollbar = ctk.CTkScrollbar(table_card, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, padx=(12, 0), pady=8, sticky="nsew")
        scrollbar.grid(row=0, column=1, padx=(0, 8), pady=8, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self.on_select_book)

        # 4. Member Registration + Profile Card
        member_card = self._make_card(root, row=3, pady=5)
        member_card.grid_columnconfigure(1, weight=1)
        member_card.grid_columnconfigure(3, weight=1)
        member_card.grid_columnconfigure(5, weight=1)

        ctk.CTkLabel(
            member_card,
            text="Member Registration & Profile",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=self.text_main,
        ).grid(row=0, column=0, columnspan=7, padx=16, pady=(8, 2), sticky="w")

        self.member_name_var = ctk.StringVar()
        self.member_email_var = ctk.StringVar()
        self.member_phone_var = ctk.StringVar()

        ctk.CTkLabel(
            member_card, text="Full Name", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=1, column=0, padx=(16, 6), pady=3, sticky="w")
        self._style_entry(member_card, self.member_name_var, placeholder="Liam Carter").grid(
            row=1, column=1, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkLabel(
            member_card, text="Email", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=1, column=2, padx=(10, 6), pady=3, sticky="w")
        self._style_entry(member_card, self.member_email_var, placeholder="liam.carter@example.com").grid(
            row=1, column=3, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkLabel(
            member_card, text="Phone", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=1, column=4, padx=(10, 6), pady=3, sticky="w")
        self._style_entry(member_card, self.member_phone_var, placeholder="+12025550148").grid(
            row=1, column=5, padx=4, pady=3, sticky="ew"
        )

        ctk.CTkButton(
            member_card,
            text="Register Member",
            height=30,
            corner_radius=9,
            fg_color="#4f46e5",
            hover_color="#4338ca",
            command=self.on_register_member,
        ).grid(row=1, column=6, padx=(8, 16), pady=3, sticky="e")

        profile_bar = ctk.CTkFrame(
            member_card,
            fg_color=self.bg_subtle,
            corner_radius=10,
            border_width=1,
            border_color=self.border_col,
        )
        profile_bar.grid(row=2, column=0, columnspan=7, padx=16, pady=(4, 9), sticky="ew")
        profile_bar.grid_columnconfigure(3, weight=1)

        self.profile_id_var = ctk.StringVar(value="1")
        ctk.CTkLabel(
            profile_bar, text="Member ID:", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).grid(row=0, column=0, padx=(10, 4), pady=5, sticky="w")
        self._style_entry(profile_bar, self.profile_id_var, width=60, height=26, fg="#ffffff").grid(
            row=0, column=1, padx=(0, 6), pady=5
        )

        ctk.CTkButton(
            profile_bar,
            text="Load Profile",
            width=96,
            height=26,
            corner_radius=8,
            fg_color=self.accent_blue,
            hover_color=self.accent_blue_hover,
            command=lambda: self.load_member_profile(silent=False),
        ).grid(row=0, column=2, padx=(0, 10), pady=5)

        self.profile_info_label = ctk.CTkLabel(
            profile_bar,
            text="Profile: -",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=self.text_main,
            anchor="w",
        )
        self.profile_info_label.grid(row=0, column=3, padx=6, pady=5, sticky="ew")

        ctk.CTkButton(
            profile_bar,
            text="All Members (Admin)",
            width=144,
            height=26,
            corner_radius=8,
            fg_color="#eef2f6",
            hover_color="#e2e8f0",
            text_color=self.text_main,
            border_width=1,
            border_color=self.border_col,
            command=self.open_members_window,
        ).grid(row=0, column=4, padx=(6, 10), pady=5, sticky="e")

        # 5. Borrow, Return & Loans Log Card
        bottom_card = self._make_card(root, row=4, pady=(5, 14))
        bottom_card.grid_columnconfigure(0, weight=1)

        loan_controls = ctk.CTkFrame(bottom_card, fg_color="transparent")
        loan_controls.grid(row=0, column=0, padx=16, pady=(8, 4), sticky="ew")

        self.member_id_var = ctk.StringVar(value="1")
        self.days_var = ctk.StringVar(value="14")
        self.loan_id_var = ctk.StringVar()

        ctk.CTkLabel(
            loan_controls, text="Member ID:", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 4))
        self._style_entry(loan_controls, self.member_id_var, width=60, height=28).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            loan_controls, text="Days:", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 4))
        self._style_entry(loan_controls, self.days_var, width=56, height=28).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            loan_controls,
            text="Borrow Selected Book",
            height=28,
            corner_radius=9,
            fg_color=self.accent_blue,
            hover_color=self.accent_blue_hover,
            command=self.on_borrow,
        ).pack(side="left", padx=(0, 20))

        ctk.CTkLabel(
            loan_controls, text="Loan ID:", text_color=self.text_muted, font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 4))
        self._style_entry(loan_controls, self.loan_id_var, width=60, height=28).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            loan_controls,
            text="Confirm Return",
            height=28,
            corner_radius=9,
            fg_color="#0f766e",
            hover_color="#115e59",
            command=self.on_return,
        ).pack(side="left")

        self.members_summary = ctk.CTkLabel(
            bottom_card,
            text="Registered Members: loading...",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=self.text_muted,
            anchor="w",
        )
        self.members_summary.grid(row=1, column=0, padx=16, pady=(0, 3), sticky="ew")

        self.loans_box = ctk.CTkTextbox(
            bottom_card,
            height=84,
            corner_radius=10,
            fg_color=self.bg_subtle,
            text_color=self.text_main,
            border_width=1,
            border_color=self.border_col,
            font=("Consolas", 11),
            state="disabled",
        )
        self.loans_box.grid(row=2, column=0, padx=16, pady=(0, 12), sticky="ew")

    def _clear_book_form(self):
        self.title_var.set("")
        self.author_var.set("")
        self.isbn_var.set("")
        self.copies_var.set("1")

    def _clear_member_form(self):
        self.member_name_var.set("")
        self.member_email_var.set("")
        self.member_phone_var.set("")

    def _reset_search(self):
        self.search_var.set("")
        self.refresh_books()

    def refresh_books(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for b in svc.get_books(self.search_var.get()):
            self.tree.insert(
                "",
                "end",
                values=(b["book_id"], b["title"], b["author"], b["isbn"] or "-", b["total_copies"], b["available_copies"]),
            )

    def refresh_members(self):
        members = svc.get_members()
        if not members:
            self.members_summary.configure(text="Registered Members: none")
            return
        preview = ", ".join(f"ID {m['member_id']}: {m['full_name']}" for m in members[:6])
        extra = f" (+{len(members) - 6} more)" if len(members) > 6 else ""
        self.members_summary.configure(text=f"Registered Members: {preview}{extra}")

    def refresh_loans(self):
        loans = svc.get_active_loans()
        self.loans_box.configure(state="normal")
        self.loans_box.delete("1.0", "end")
        if not loans:
            self.loans_box.insert("end", "No loan records found.\n")
        else:
            for l in loans:
                line = (
                    f"#{l['loan_id']} | {l['title']} -> {l['full_name']} "
                    f"(Loan: {l['loan_date']}, Due: {l['due_date']}) [{l['status'].upper()}]\n"
                )
                self.loans_box.insert("end", line)
        self.loans_box.configure(state="disabled")

    def load_member_profile(self, silent: bool = False):
        try:
            mid = int(self.profile_id_var.get())
        except ValueError:
            if not silent:
                messagebox.showwarning("Input Error", "Member ID must be a number")
            return

        members = svc.get_members()
        member = next((m for m in members if int(m["member_id"]) == mid), None)
        if not member:
            self.profile_info_label.configure(text=f"Member ID {mid} not found.")
            if not silent:
                messagebox.showinfo("Not Found", f"No member found with ID {mid}.")
            return

        self.member_id_var.set(str(mid))
        loans = svc.get_active_loans()
        member_loans = [
            f"Loan #{l['loan_id']}: {l['title']} [{l['status'].upper()}]"
            for l in loans
            if l["full_name"] == member["full_name"]
        ]
        loans_txt = "; ".join(member_loans[:2]) if member_loans else "No active loans"
        self.profile_info_label.configure(
            text=(
                f"#{member['member_id']} {member['full_name']}  |  "
                f"{member['email'] or '-'}  |  {member['phone'] or '-'}  |  {loans_txt}"
            )
        )

    def open_members_window(self):
        if not self._require_admin():
            return

        win = ctk.CTkToplevel(self)
        win.title("Registered Members (Admin View)")
        win.geometry("780x390")
        win.configure(fg_color=self.bg_app)
        win.grab_set()

        card = ctk.CTkFrame(
            win,
            corner_radius=16,
            fg_color=self.bg_card,
            border_width=1,
            border_color=self.border_col,
        )
        card.pack(fill="both", expand=True, padx=16, pady=16)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text="Member Directory — Select a member to load profile & ID",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color=self.text_main,
        ).grid(row=0, column=0, padx=16, pady=(12, 6), sticky="w")

        m_cols = ("id", "name", "email", "phone")
        m_tree = ttk.Treeview(card, columns=m_cols, show="headings", style="Clean.Treeview")
        m_tree.heading("id", text="ID")
        m_tree.heading("name", text="Full Name")
        m_tree.heading("email", text="Email")
        m_tree.heading("phone", text="Phone")
        m_tree.column("id", width=60, anchor="center")
        m_tree.column("name", width=210, anchor="w")
        m_tree.column("email", width=240, anchor="w")
        m_tree.column("phone", width=165, anchor="w")
        m_tree.grid(row=1, column=0, padx=16, pady=6, sticky="nsew")

        for m in svc.get_members():
            m_tree.insert("", "end", values=(m["member_id"], m["full_name"], m["email"] or "-", m["phone"] or "-"))

        def use_selected():
            sel = m_tree.selection()
            if not sel:
                messagebox.showwarning("Selection Required", "Please select a member", parent=win)
                return
            chosen_id = str(m_tree.item(sel[0])["values"][0])
            self.profile_id_var.set(chosen_id)
            self.member_id_var.set(chosen_id)
            self.load_member_profile(silent=True)
            win.destroy()

        ctk.CTkButton(
            card,
            text="Use Selected Member ID",
            height=32,
            corner_radius=9,
            fg_color=self.accent_blue,
            hover_color=self.accent_blue_hover,
            command=use_selected,
        ).grid(row=2, column=0, padx=16, pady=(6, 14), sticky="e")

    def _selected_book_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.item(sel[0])["values"][0])

    def on_select_book(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0])["values"]
        self.title_var.set(vals[1])
        self.author_var.set(vals[2])
        self.isbn_var.set("" if vals[3] == "-" else vals[3])
        self.copies_var.set(str(vals[4]))

    def on_register_member(self):
        ok, msg = svc.register_member(
            self.member_name_var.get(),
            self.member_email_var.get(),
            self.member_phone_var.get(),
        )
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self._clear_member_form()
            self.refresh_members()
            self.load_member_profile(silent=True)

    def on_add(self):
        if not self._require_admin():
            return
        try:
            copies = int(self.copies_var.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Copies must be an integer")
            return
        ok, msg = svc.add_book(
            self.title_var.get().strip(),
            self.author_var.get().strip(),
            self.isbn_var.get().strip(),
            copies,
        )
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self._clear_book_form()
            self.refresh_books()

    def on_update(self):
        if not self._require_admin():
            return
        book_id = self._selected_book_id()
        if not book_id:
            messagebox.showwarning("Selection Required", "Please select a book from the table")
            return
        try:
            copies = int(self.copies_var.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Copies must be an integer")
            return
        ok, msg = svc.update_book(book_id, self.title_var.get().strip(), self.author_var.get().strip(), copies)
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self.refresh_books()

    def on_delete(self):
        if not self._require_admin():
            return
        book_id = self._selected_book_id()
        if not book_id:
            messagebox.showwarning("Selection Required", "Please select a book from the table")
            return
        ok, msg = svc.delete_book(book_id)
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self._clear_book_form()
            self.refresh_books()

    def on_borrow(self):
        book_id = self._selected_book_id()
        if not book_id:
            messagebox.showwarning("Selection Required", "Please select a book from the table")
            return
        try:
            member_id = int(self.member_id_var.get())
            days = int(self.days_var.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Member ID and Days must be numbers")
            return
        ok, msg = svc.borrow_book(book_id, member_id, days)
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self.profile_id_var.set(str(member_id))
            self.refresh_books()
            self.refresh_loans()
            self.load_member_profile(silent=True)

    def on_return(self):
        if self.require_admin_for_return and not self._require_admin():
            return
        try:
            loan_id = int(self.loan_id_var.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Please enter a valid Loan ID")
            return
        confirmed = messagebox.askyesno(
            "Confirm Return",
            f"Confirm that the book for Loan #{loan_id} has been physically returned?",
        )
        if not confirmed:
            return
        ok, msg = svc.return_book(loan_id)
        messagebox.showinfo("Success", msg) if ok else messagebox.showerror("Error", msg)
        if ok:
            self.refresh_books()
            self.refresh_loans()
            self.load_member_profile(silent=True)


if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()