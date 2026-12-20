import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import random

# ==========================================
# DATA PRODUK SIMULASI (KATALOG GRAMEDIA)
# ==========================================
BOOKS = [
    {
        "id": 1,
        "title": "Laut Bercerita",
        "author": "Leila S. Chudori",
        "category": "Fiksi",
        "price": 115000,
        "discount": 15,
        "publisher": "Kepustakaan Populer Gramedia",
        "pages": 394,
        "isbn": "9786024246945",
        "cover_color": "#1E3A5F",
        "desc": "Novel ini bertutur tentang kisah keluarga yang kehilangan, sekumpulan sahabat yang merasakan kekosongan di dada, sekelompok orang yang gemar menyiksa dan lancar berkhianat."
    },
    {
        "id": 2,
        "title": "Atomic Habits",
        "author": "James Clear",
        "category": "Pengembangan Diri",
        "price": 108000,
        "discount": 20,
        "publisher": "Gramedia Pustaka Utama",
        "pages": 356,
        "isbn": "9786020633176",
        "cover_color": "#D97706",
        "desc": "Perubahan kecil yang memberikan hasil luar biasa. Panduan praktis untuk membangun kebiasaan baik dan memutus kebiasaan buruk."
    },
    {
        "id": 3,
        "title": "Filosofi Teras",
        "author": "Henry Manampiring",
        "category": "Pengembangan Diri",
        "price": 98000,
        "discount": 10,
        "publisher": "Kompas",
        "pages": 346,
        "isbn": "9786024125189",
        "cover_color": "#EAB308",
        "desc": "Filsafat Yunani-Romawi kuno (Stoisisme) untuk mental tangguh masa kini, mengatasi emosi negatif dan hidup lebih tenang."
    },
    {
        "id": 4,
        "title": "Python untuk Data Science",
        "author": "Budi Raharjo",
        "category": "Teknologi",
        "price": 145000,
        "discount": 15,
        "publisher": "Elex Media Komputindo",
        "pages": 412,
        "isbn": "9786230012345",
        "cover_color": "#0284C7",
        "desc": "Panduan lengkap pemrograman Python dari dasar hingga penerapan analisis data dan visualisasi untuk pemula maupun mahasiswa."
    },
    {
        "id": 5,
        "title": "One Piece Vol. 105",
        "author": "Eiichiro Oda",
        "category": "Komik",
        "price": 45000,
        "discount": 0,
        "publisher": "Elex Media Komputindo",
        "pages": 200,
        "isbn": "9786230048912",
        "cover_color": "#DC2626",
        "desc": "Petualangan Luffy dan kru Topi Jerami memasuki babak baru yang penuh kejutan di lautan New World!"
    },
    {
        "id": 6,
        "title": "Rich Dad Poor Dad",
        "author": "Robert T. Kiyosaki",
        "category": "Bisnis",
        "price": 85000,
        "discount": 25,
        "publisher": "Gramedia Pustaka Utama",
        "pages": 244,
        "isbn": "9786020333175",
        "cover_color": "#6D28D9",
        "desc": "Apa yang diajarkan orang kaya pada anak-anak mereka tentang uang yang tidak diajarkan oleh orang miskin dan kelas menengah."
    },
    {
        "id": 7,
        "title": "Bumi",
        "author": "Tere Liye",
        "category": "Fiksi",
        "price": 99000,
        "discount": 10,
        "publisher": "Gramedia Pustaka Utama",
        "pages": 440,
        "isbn": "9786020332956",
        "cover_color": "#059669",
        "desc": "Kisah Raib, gadis 15 tahun yang bisa menghilang, dan petualangannya bersama Seli dan Ali di dunia paralel."
    },
    {
        "id": 8,
        "title": "The Psychology of Money",
        "author": "Morgan Housel",
        "category": "Bisnis",
        "price": 95000,
        "discount": 20,
        "publisher": "Baca",
        "pages": 268,
        "isbn": "9786026486578",
        "cover_color": "#0F766E",
        "desc": "Pelajaran abadi mengenai kekayaan, ketamakan, dan kebahagiaan dalam mengelola keuangan pribadi."
    }
]

CATEGORIES = ["Semua", "Fiksi", "Pengembangan Diri", "Teknologi", "Komik", "Bisnis"]

# Warna Tema ala Gramedia.com
BG_COLOR = "#F5F6F8"
PRIMARY_BLUE = "#0060AE"
DARK_BLUE = "#004680"
WHITE = "#FFFFFF"
TEXT_DARK = "#222222"
TEXT_GRAY = "#666666"
RED_DISCOUNT = "#E52A34"
RED_BG = "#FFEAEA"
BORDER_COLOR = "#E0E0E0"


def format_rp(amount):
    return f"Rp {int(amount):,}".replace(",", ".")


def get_final_price(book):
    return book["price"] * (100 - book["discount"]) / 100


class GramediaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gramedia.com - Toko Buku Online Terbesar di Indonesia")
        self.root.geometry("1120x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG_COLOR)

        self.cart = {}  # {book_id: qty}
        self.active_category = "Semua"
        self.search_query = ""

        self.setup_header()
        self.setup_category_bar()
        self.setup_main_scrollable()
        self.render_products()

    # ==========================================
    # HEADER / NAVBAR ALA GRAMEDIA
    # ==========================================
    def setup_header(self):
        header = tk.Frame(self.root, bg=PRIMARY_BLUE, height=70)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        container = tk.Frame(header, bg=PRIMARY_BLUE)
        container.pack(fill="both", expand=True, padx=30)

        # Logo
        logo_frame = tk.Frame(container, bg=PRIMARY_BLUE)
        logo_frame.pack(side="left", pady=12)

        tk.Label(
            logo_frame, text="GRAMEDIA", font=("Helvetica", 20, "bold"),
            fg=WHITE, bg=PRIMARY_BLUE
        ).pack(anchor="w")
        tk.Label(
            logo_frame, text="toko buku online", font=("Helvetica", 8),
            fg="#CBE4F9", bg=PRIMARY_BLUE
        ).pack(anchor="w", pady=(0, 2))

        # Search Bar
        search_frame = tk.Frame(container, bg=WHITE, bd=0, highlightthickness=1, highlightbackground=WHITE)
        search_frame.pack(side="left", padx=40, pady=18, fill="x", expand=True)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_frame, textvariable=self.search_var, font=("Helvetica", 11),
            bd=0, relief="flat", fg=TEXT_DARK
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=12, ipady=6)
        self.search_entry.bind("<Return>", lambda e: self.do_search())

        search_btn = tk.Button(
            search_frame, text="Cari", font=("Helvetica", 10, "bold"),
            bg=DARK_BLUE, fg=WHITE, bd=0, padx=18, cursor="hand2",
            command=self.do_search
        )
        search_btn.pack(side="right", fill="y")

        # Tombol Keranjang
        self.cart_btn = tk.Button(
            container, text="🛒 Keranjang (0)", font=("Helvetica", 10, "bold"),
            bg=WHITE, fg=PRIMARY_BLUE, bd=0, padx=16, pady=8, cursor="hand2",
            command=self.open_cart_window
        )
        self.cart_btn.pack(side="right", pady=16)

    # ==========================================
    # BAR KATEGORI
    # ==========================================
    def setup_category_bar(self):
        cat_bar = tk.Frame(self.root, bg=WHITE, height=46, highlightthickness=1, highlightbackground=BORDER_COLOR)
        cat_bar.pack(fill="x", side="top")
        cat_bar.pack_propagate(False)

        inner = tk.Frame(cat_bar, bg=WHITE)
        inner.pack(side="left", padx=30, pady=6)

        tk.Label(inner, text="Kategori:", font=("Helvetica", 10, "bold"), bg=WHITE, fg=TEXT_GRAY).pack(side="left", padx=(0, 10))

        self.cat_buttons = {}
        for cat in CATEGORIES:
            btn = tk.Button(
                inner, text=cat, font=("Helvetica", 9, "bold"),
                bd=0, padx=14, pady=5, cursor="hand2",
                command=lambda c=cat: self.select_category(c)
            )
            btn.pack(side="left", padx=4)
            self.cat_buttons[cat] = btn

        self.update_category_styles()

    def update_category_styles(self):
        for cat, btn in self.cat_buttons.items():
            if cat == self.active_category:
                btn.config(bg=PRIMARY_BLUE, fg=WHITE)
            else:
                btn.config(bg=BG_COLOR, fg=TEXT_DARK)

    def select_category(self, category):
        self.active_category = category
        self.update_category_styles()
        self.render_products()

    def do_search(self):
        self.search_query = self.search_var.get().strip().lower()
        self.render_products()

    # ==========================================
    # AREA UTAMA (SCROLLABLE)
    # ==========================================
    def setup_main_scrollable(self):
        wrapper = tk.Frame(self.root, bg=BG_COLOR)
        wrapper.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(wrapper, bg=BG_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=BG_COLOR)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.root.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ==========================================
    # RENDER BANNER & PRODUK
    # ==========================================
    def render_products(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Banner Promo
        banner = tk.Frame(self.scrollable_frame, bg="#00529C", height=110)
        banner.pack(fill="x", padx=30, pady=(20, 15))
        banner.pack_propagate(False)

        banner_inner = tk.Frame(banner, bg="#00529C")
        banner_inner.pack(side="left", padx=30, pady=20)
        tk.Label(
            banner_inner, text="PROMO SPESIAL HARI INI!", font=("Helvetica", 18, "bold"),
            fg="#FFD600", bg="#00529C"
        ).pack(anchor="w")
        tk.Label(
            banner_inner, text="Diskon hingga 25% untuk buku-buku pilihan. Tersedia COD untuk pengiriman kurir.",
            font=("Helvetica", 10), fg=WHITE, bg="#00529C"
        ).pack(anchor="w", pady=(4, 0))

        # Judul Bagian
        filtered = [
            b for b in BOOKS
            if (self.active_category == "Semua" or b["category"] == self.active_category)
            and (self.search_query in b["title"].lower() or self.search_query in b["author"].lower())
        ]

        header_lbl = tk.Frame(self.scrollable_frame, bg=BG_COLOR)
        header_lbl.pack(fill="x", padx=30, pady=(5, 10))
        tk.Label(
            header_lbl,
            text=f"Katalog Buku ({len(filtered)} produk)",
            font=("Helvetica", 13, "bold"), bg=BG_COLOR, fg=TEXT_DARK
        ).pack(side="left")

        if self.search_query:
            tk.Button(
                header_lbl, text=f"Reset Pencarian '{self.search_query}' ×",
                font=("Helvetica", 9), bg=WHITE, fg=RED_DISCOUNT, bd=1,
                relief="solid", cursor="hand2", command=self.reset_search
            ).pack(side="left", padx=12)

        if not filtered:
            empty_frame = tk.Frame(self.scrollable_frame, bg=WHITE, pady=60)
            empty_frame.pack(fill="x", padx=30, pady=10)
            tk.Label(
                empty_frame, text="Buku yang Anda cari tidak ditemukan.",
                font=("Helvetica", 12, "bold"), bg=WHITE, fg=TEXT_GRAY
            ).pack()
            return

        # Grid Kartu Buku (4 kolom)
        grid_frame = tk.Frame(self.scrollable_frame, bg=BG_COLOR)
        grid_frame.pack(fill="x", padx=22, pady=(0, 30))

        cols = 4
        for c in range(cols):
            grid_frame.columnconfigure(c, weight=1, uniform="col")

        for idx, book in enumerate(filtered):
            r, c = divmod(idx, cols)
            self.create_book_card(grid_frame, book, r, c)

    def reset_search(self):
        self.search_var.set("")
        self.search_query = ""
        self.render_products()

    def create_book_card(self, parent, book, row, col):
        card = tk.Frame(
            parent, bg=WHITE, bd=0,
            highlightthickness=1, highlightbackground=BORDER_COLOR
        )
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        # Simulasi Cover Buku
        cover = tk.Frame(card, bg=book["cover_color"], height=160)
        cover.pack(fill="x", padx=12, pady=(12, 8))
        cover.pack_propagate(False)

        tk.Label(
            cover, text=book["category"].upper(), font=("Helvetica", 7, "bold"),
            fg="#E2E8F0", bg=book["cover_color"]
        ).pack(anchor="ne", padx=8, pady=(8, 0))

        tk.Label(
            cover, text=book["title"], font=("Helvetica", 11, "bold"),
            fg=WHITE, bg=book["cover_color"], wraplength=180, justify="center"
        ).pack(expand=True, padx=10)

        tk.Label(
            cover, text=book["author"], font=("Helvetica", 8, "italic"),
            fg="#F1F5F9", bg=book["cover_color"]
        ).pack(side="bottom", pady=(0, 10))

        # Informasi Buku
        info = tk.Frame(card, bg=WHITE)
        info.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tk.Label(
            info, text=book["author"], font=("Helvetica", 8),
            fg=TEXT_GRAY, bg=WHITE, anchor="w"
        ).pack(fill="x")

        tk.Label(
            info, text=book["title"], font=("Helvetica", 10, "bold"),
            fg=TEXT_DARK, bg=WHITE, anchor="w", wraplength=200, justify="left"
        ).pack(fill="x", pady=(2, 6))

        final_price = get_final_price(book)
        tk.Label(
            info, text=format_rp(final_price), font=("Helvetica", 12, "bold"),
            fg=PRIMARY_BLUE, bg=WHITE, anchor="w"
        ).pack(fill="x")

        price_row = tk.Frame(info, bg=WHITE, height=20)
        price_row.pack(fill="x", pady=(2, 10))
        if book["discount"] > 0:
            tk.Label(
                price_row, text=f"{book['discount']}%", font=("Helvetica", 8, "bold"),
                fg=RED_DISCOUNT, bg=RED_BG, padx=4, pady=1
            ).pack(side="left", padx=(0, 6))
            tk.Label(
                price_row, text=format_rp(book["price"]), font=("Helvetica", 8, "overstrike"),
                fg=TEXT_GRAY, bg=WHITE
            ).pack(side="left")

        # Tombol Aksi
        btn_row = tk.Frame(info, bg=WHITE)
        btn_row.pack(fill="x", side="bottom")

        tk.Button(
            btn_row, text="Detail", font=("Helvetica", 9),
            bg=WHITE, fg=PRIMARY_BLUE, bd=1, relief="solid",
            cursor="hand2", command=lambda b=book: self.open_book_detail(b)
        ).pack(side="left", fill="x", expand=True, padx=(0, 4), ipady=3)

        tk.Button(
            btn_row, text="+ Keranjang", font=("Helvetica", 9, "bold"),
            bg=PRIMARY_BLUE, fg=WHITE, bd=0,
            cursor="hand2", command=lambda b=book: self.add_to_cart(b, 1)
        ).pack(side="right", fill="x", expand=True, padx=(4, 0), ipady=4)

    # ==========================================
    # POP-UP DETAIL BUKU
    # ==========================================
    def open_book_detail(self, book):
        win = tk.Toplevel(self.root)
        win.title(f"Detail Buku - {book['title']}")
        win.geometry("620x420")
        win.configure(bg=WHITE)
        win.grab_set()

        body = tk.Frame(win, bg=WHITE, padx=24, pady=24)
        body.pack(fill="both", expand=True)

        left = tk.Frame(body, bg=book["cover_color"], width=180, height=260)
        left.pack(side="left", fill="y", padx=(0, 24))
        left.pack_propagate(False)
        tk.Label(
            left, text=book["title"], font=("Helvetica", 13, "bold"),
            fg=WHITE, bg=book["cover_color"], wraplength=150, justify="center"
        ).pack(expand=True, padx=10)
        tk.Label(
            left, text=book["author"], font=("Helvetica", 9),
            fg="#E2E8F0", bg=book["cover_color"]
        ).pack(side="bottom", pady=16)

        right = tk.Frame(body, bg=WHITE)
        right.pack(side="left", fill="both", expand=True)

        tk.Label(right, text=book["author"], font=("Helvetica", 10), fg=TEXT_GRAY, bg=WHITE).pack(anchor="w")
        tk.Label(right, text=book["title"], font=("Helvetica", 16, "bold"), fg=TEXT_DARK, bg=WHITE, wraplength=350, justify="left").pack(anchor="w", pady=(2, 8))

        final_price = get_final_price(book)
        tk.Label(right, text=format_rp(final_price), font=("Helvetica", 16, "bold"), fg=PRIMARY_BLUE, bg=WHITE).pack(anchor="w")
        if book["discount"] > 0:
            tk.Label(
                right, text=f"Harga Normal: {format_rp(book['price'])}  (Hemat {book['discount']}%)",
                font=("Helvetica", 9), fg=RED_DISCOUNT, bg=WHITE
            ).pack(anchor="w", pady=(2, 10))

        tk.Label(right, text="Deskripsi Buku", font=("Helvetica", 10, "bold"), fg=TEXT_DARK, bg=WHITE).pack(anchor="w", pady=(8, 2))
        tk.Label(right, text=book["desc"], font=("Helvetica", 9), fg=TEXT_GRAY, bg=WHITE, wraplength=360, justify="left").pack(anchor="w")

        spec = f"Penerbit: {book['publisher']}\nHalaman: {book['pages']} hal  |  ISBN: {book['isbn']}"
        tk.Label(right, text=spec, font=("Helvetica", 9), fg=TEXT_DARK, bg=BG_COLOR, justify="left", padx=10, pady=8).pack(fill="x", pady=12)

        action_frame = tk.Frame(right, bg=WHITE)
        action_frame.pack(fill="x", side="bottom")

        tk.Label(action_frame, text="Jumlah:", font=("Helvetica", 10), bg=WHITE).pack(side="left")
        qty_var = tk.IntVar(value=1)
        spin = tk.Spinbox(action_frame, from_=1, to=20, textvariable=qty_var, width=5, font=("Helvetica", 10))
        spin.pack(side="left", padx=8)

        def add_and_close():
            self.add_to_cart(book, qty_var.get())
            win.destroy()

        tk.Button(
            action_frame, text="Masukkan Keranjang", font=("Helvetica", 10, "bold"),
            bg=PRIMARY_BLUE, fg=WHITE, bd=0, padx=20, pady=8, cursor="hand2",
            command=add_and_close
        ).pack(side="right")

    # ==========================================
    # SISTEM KERANJANG & CHECKOUT
    # ==========================================
    def add_to_cart(self, book, qty):
        bid = book["id"]
        self.cart[bid] = self.cart.get(bid, 0) + qty
        self.update_cart_badge()
        messagebox.showinfo("Berhasil", f"'{book['title']}' ({qty} pcs) ditambahkan ke keranjang!")

    def update_cart_badge(self):
        total_items = sum(self.cart.values())
        self.cart_btn.config(text=f"🛒 Keranjang ({total_items})")

    def open_cart_window(self):
        if hasattr(self, "cart_win") and self.cart_win.winfo_exists():
            self.cart_win.lift()
            return

        self.cart_win = tk.Toplevel(self.root)
        self.cart_win.title("Keranjang Belanja & Checkout - Gramedia.com")
        self.cart_win.geometry("800x600")
        self.cart_win.configure(bg=BG_COLOR)
        self.cart_win.grab_set()
        self.render_cart_contents()

    def render_cart_contents(self):
        for w in self.cart_win.winfo_children():
            w.destroy()

        tk.Label(
            self.cart_win, text="Keranjang Belanja", font=("Helvetica", 15, "bold"),
            bg=WHITE, fg=TEXT_DARK, anchor="w", padx=20, pady=14
        ).pack(fill="x")

        if not self.cart:
            empty = tk.Frame(self.cart_win, bg=BG_COLOR)
            empty.pack(fill="both", expand=True)
            tk.Label(empty, text="Keranjang belanja Anda masih kosong.", font=("Helvetica", 12), bg=BG_COLOR, fg=TEXT_GRAY).pack(pady=(120, 12))
            tk.Button(
                empty, text="Mulai Belanja", font=("Helvetica", 10, "bold"),
                bg=PRIMARY_BLUE, fg=WHITE, bd=0, padx=20, pady=8, cursor="hand2",
                command=self.cart_win.destroy
            ).pack()
            return

        content = tk.Frame(self.cart_win, bg=BG_COLOR, padx=20, pady=15)
        content.pack(fill="both", expand=True)

        # Kiri: Daftar Item
        items_frame = tk.Frame(content, bg=WHITE, bd=1, relief="solid")
        items_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))

        subtotal = 0
        book_map = {b["id"]: b for b in BOOKS}

        for bid, qty in list(self.cart.items()):
            book = book_map[bid]
            price = get_final_price(book)
            item_total = price * qty
            subtotal += item_total

            row = tk.Frame(items_frame, bg=WHITE, padx=14, pady=12, highlightthickness=1, highlightbackground="#F0F0F0")
            row.pack(fill="x")

            info = tk.Frame(row, bg=WHITE)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=book["title"], font=("Helvetica", 10, "bold"), bg=WHITE, fg=TEXT_DARK, anchor="w").pack(fill="x")
            tk.Label(info, text=f"{format_rp(price)} x {qty} = {format_rp(item_total)}", font=("Helvetica", 9), bg=WHITE, fg=PRIMARY_BLUE, anchor="w").pack(fill="x")

            ctrl = tk.Frame(row, bg=WHITE)
            ctrl.pack(side="right")

            tk.Button(ctrl, text="-", width=2, command=lambda i=bid: self.change_qty(i, -1)).pack(side="left")
            tk.Label(ctrl, text=str(qty), width=3, bg=WHITE, font=("Helvetica", 9, "bold")).pack(side="left")
            tk.Button(ctrl, text="+", width=2, command=lambda i=bid: self.change_qty(i, 1)).pack(side="left")
            tk.Button(ctrl, text="Hapus", fg=RED_DISCOUNT, bg=WHITE, bd=0, padx=8, cursor="hand2", command=lambda i=bid: self.remove_item(i)).pack(side="left")

        # Kanan: Ringkasan & Checkout
        summary = tk.Frame(content, bg=WHITE, width=285, padx=16, pady=16, bd=1, relief="solid")
        summary.pack(side="right", fill="y")
        summary.pack_propagate(False)

        tk.Label(summary, text="Ringkasan Belanja", font=("Helvetica", 12, "bold"), bg=WHITE, fg=TEXT_DARK).pack(anchor="w", pady=(0, 10))

        tk.Label(summary, text="Nama Penerima (Wajib utk COD):", font=("Helvetica", 8, "bold"), bg=WHITE).pack(anchor="w")
        name_entry = tk.Entry(summary, font=("Helvetica", 9), relief="solid", bd=1)
        name_entry.pack(fill="x", pady=(2, 8), ipady=2)

        tk.Label(summary, text="No. HP (Wajib utk COD):", font=("Helvetica", 8, "bold"), bg=WHITE).pack(anchor="w")
        phone_entry = tk.Entry(summary, font=("Helvetica", 9), relief="solid", bd=1)
        phone_entry.pack(fill="x", pady=(2, 8), ipady=2)

        tk.Label(summary, text="Alamat Pengiriman:", font=("Helvetica", 8, "bold"), bg=WHITE).pack(anchor="w")
        addr_entry = tk.Entry(summary, font=("Helvetica", 9), relief="solid", bd=1)
        addr_entry.pack(fill="x", pady=(2, 10), ipady=2)

        tk.Label(summary, text="Metode Pengiriman:", font=("Helvetica", 9, "bold"), bg=WHITE).pack(anchor="w")
        ship_var = tk.StringVar(value="Reguler (Rp 15.000)")
        ship_combo = ttk.Combobox(
            summary, textvariable=ship_var, state="readonly",
            values=["Reguler (Rp 15.000)", "Express (Rp 30.000)", "Ambil di Toko (Gratis)"]
        )
        ship_combo.pack(fill="x", pady=(3, 10))

        tk.Label(summary, text="Metode Pembayaran:", font=("Helvetica", 9, "bold"), bg=WHITE).pack(anchor="w")
        pay_var = tk.StringVar(value="COD (Bayar di Tempat)")
        pay_values = [
            "COD (Bayar di Tempat)",
            "BCA Virtual Account",
            "Mandiri Virtual Account",
            "GoPay / OVO",
            "Kartu Kredit / Debit"
        ]
        pay_combo = ttk.Combobox(
            summary, textvariable=pay_var, state="readonly",
            values=pay_values
        )
        pay_combo.pack(fill="x", pady=(3, 4))

        lbl_pay_note = tk.Label(
            summary, text="", font=("Helvetica", 8),
            fg="#059669", bg=WHITE, wraplength=250, justify="left"
        )
        lbl_pay_note.pack(anchor="w", pady=(0, 8))

        ship_cost_map = {
            "Reguler (Rp 15.000)": 15000,
            "Express (Rp 30.000)": 30000,
            "Ambil di Toko (Gratis)": 0
        }

        lbl_total = tk.Label(summary, text="", font=("Helvetica", 10, "bold"), fg=PRIMARY_BLUE, bg=WHITE, justify="left")
        lbl_total.pack(anchor="w", pady=(4, 10))

        def update_total(*args):
            if ship_var.get() == "Ambil di Toko (Gratis)":
                pay_combo["values"] = [v for v in pay_values if v != "COD (Bayar di Tempat)"]
                if pay_var.get() == "COD (Bayar di Tempat)":
                    pay_var.set("BCA Virtual Account")
            else:
                pay_combo["values"] = pay_values

            if pay_var.get() == "COD (Bayar di Tempat)":
                lbl_pay_note.config(text="Bayar tunai/QRIS ke kurir saat paket tiba.", fg="#059669")
            else:
                lbl_pay_note.config(text="Selesaikan pembayaran sesuai instruksi VA/e-wallet.", fg=TEXT_GRAY)

            ongkir = ship_cost_map[ship_var.get()]
            grand_total = subtotal + ongkir
            lbl_total.config(
                text=f"Subtotal: {format_rp(subtotal)}\nOngkir: {format_rp(ongkir)}\n-------------------\nTotal: {format_rp(grand_total)}"
            )

        ship_combo.bind("<<ComboboxSelected>>", update_total)
        pay_combo.bind("<<ComboboxSelected>>", update_total)
        update_total()

        def process_checkout():
            method = pay_var.get()
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            addr = addr_entry.get().strip()

            if method == "COD (Bayar di Tempat)" and (not name or not phone or not addr):
                messagebox.showwarning(
                    "Data Belum Lengkap",
                    "Untuk metode COD, lengkapi Nama Penerima, No. HP, dan Alamat Pengiriman."
                )
                return

            ongkir = ship_cost_map[ship_var.get()]
            grand_total = subtotal + ongkir
            order_id = f"GRM-{datetime.datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
            status_text = (
                "Pesanan Diproses (Bayar saat kurir tiba)"
                if method == "COD (Bayar di Tempat)"
                else "Menunggu Konfirmasi Pembayaran"
            )
            penerima_info = f"{name} ({phone})\nAlamat      : {addr}\n" if (name or phone or addr) else ""
            messagebox.showinfo(
                "Pesanan Berhasil!",
                f"Terima kasih telah berbelanja di Gramedia.com!\n\n"
                f"No. Pesanan : {order_id}\n"
                f"Penerima    : {penerima_info}"
                f"Pengiriman  : {ship_var.get()}\n"
                f"Pembayaran  : {method}\n"
                f"Total Bayar : {format_rp(grand_total)}\n\n"
                f"Status: {status_text}"
            )
            self.cart.clear()
            self.update_cart_badge()
            self.cart_win.destroy()

        tk.Button(
            summary, text="Bayar Sekarang", font=("Helvetica", 10, "bold"),
            bg=PRIMARY_BLUE, fg=WHITE, bd=0, pady=10, cursor="hand2",
            command=process_checkout
        ).pack(fill="x", side="bottom")

    def change_qty(self, bid, delta):
        new_qty = self.cart.get(bid, 0) + delta
        if new_qty <= 0:
            self.cart.pop(bid, None)
        else:
            self.cart[bid] = new_qty
        self.update_cart_badge()
        self.render_cart_contents()

    def remove_item(self, bid):
        self.cart.pop(bid, None)
        self.update_cart_badge()
        self.render_cart_contents()


if __name__ == "__main__":
    root = tk.Tk()
    app = GramediaApp(root)
    root.mainloop()