
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import sys
import subprocess
from datetime import datetime

# ==================================================
# KONFIGURASI
# ==================================================

DB_NAME = "kasir_toko_bunga.db"
FOLDER_RESI = "resi_toko_bunga"

BG = "#FFF8F5"
WHITE = "#FFFFFF"
PINK = "#E8A5B5"
DARK_PINK = "#BD7188"
LIGHT_PINK = "#F9E8EC"
CREAM = "#FFF1E6"
DARK = "#493A3D"
GRAY = "#8C8183"

FONT = "Segoe UI"

os.makedirs(FOLDER_RESI, exist_ok=True)

# ==================================================
# DATABASE
# ==================================================

def koneksi():
    return sqlite3.connect(DB_NAME)

def inisialisasi_database():
    conn = koneksi()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS produk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT UNIQUE,
            harga INTEGER,
            stok INTEGER,
            gambar TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            total INTEGER,
            bayar INTEGER,
            kembalian INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS detail_transaksi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaksi_id INTEGER,
            nama_produk TEXT,
            jumlah INTEGER,
            harga INTEGER,
            subtotal INTEGER
        )
    """)

    cur.execute("SELECT COUNT(*) FROM produk")
    jumlah = cur.fetchone()[0]

    if jumlah == 0:
        produk = [
            ("Buket Mawar Merah", 150000, 15, ""),
            ("Buket Mawar Pink", 145000, 15, ""),
            ("Buket Tulip", 175000, 10, ""),
            ("Buket Lily", 185000, 10, ""),
            ("Buket Baby Breath", 120000, 12, ""),
            ("Buket Matahari", 135000, 10, ""),
            ("Buket Mix Flower", 200000, 8, ""),
            ("Buket Wisuda", 175000, 12, ""),
            ("Buket Ulang Tahun", 190000, 10, ""),
            ("Flower Box", 225000, 8, ""),
            ("Standing Flower", 350000, 5, ""),
            ("Single Rose", 25000, 30, ""),
            ("Buket Artificial", 95000, 15, ""),
            ("Vas Bunga", 75000, 10, ""),
            ("Kartu Ucapan", 10000, 50, "")
        ]

        cur.executemany("""
            INSERT INTO produk(nama, harga, stok, gambar)
            VALUES(?,?,?,?)
        """, produk)

    conn.commit()
    conn.close()

# ==================================================
# FUNGSI BANTUAN
# ==================================================

def rupiah(angka):
    return "Rp " + f"{int(angka):,}".replace(",", ".")

def bersihkan(frame):
    for widget in frame.winfo_children():
        widget.destroy()

def buat_tombol(parent, teks, perintah,
                warna=PINK, lebar=18):
    return tk.Button(
        parent,
        text=teks,
        command=perintah,
        bg=warna,
        fg=DARK,
        activebackground=DARK_PINK,
        activeforeground=WHITE,
        font=(FONT, 9, "bold"),
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=10,
        pady=8,
        width=lebar
    )

# ==================================================
# APLIKASI UTAMA
# ==================================================

class BloomFlowerShop:

    def __init__(self, root):
        self.root = root
        self.root.title("Bloom Flower Shop")
        self.root.geometry("1200x700")
        self.root.minsize(1050, 650)
        self.root.configure(bg=BG)

        try:
            daftar_font = self.root.tk.call("font", "families")
            if "Poppins" in daftar_font:
                global FONT
                FONT = "Poppins"
        except:
            pass

        self.keranjang = {}
        self.resi_terakhir = None

        self.tampilkan_login()

    # ==================================================
    # LOGIN
    # ==================================================

    def tampilkan_login(self):
        bersihkan(self.root)
        self.root.unbind("<Return>")

        frame = tk.Frame(self.root, bg=BG)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            frame,
            text="BLOOM",
            bg=BG,
            fg=DARK_PINK,
            font=(FONT, 32, "bold")
        ).pack()

        tk.Label(
            frame,
            text="FLOWER SHOP",
            bg=BG,
            fg=GRAY,
            font=(FONT, 11, "bold")
        ).pack(pady=(0, 20))

        kotak = tk.Frame(
            frame,
            bg=WHITE,
            padx=40,
            pady=30,
            highlightbackground=LIGHT_PINK,
            highlightthickness=2
        )
        kotak.pack()

        tk.Label(
            kotak,
            text="Selamat Datang!",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 20, "bold")
        ).pack(pady=(0, 5))

        tk.Label(
            kotak,
            text="Silakan masuk ke akun kasir Anda",
            bg=WHITE,
            fg=GRAY,
            font=(FONT, 9)
        ).pack(pady=(0, 20))

        tk.Label(
            kotak,
            text="Username",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 10, "bold")
        ).pack(anchor="w")

        self.username = tk.Entry(
            kotak,
            width=32,
            font=(FONT, 11),
            relief="solid",
            bd=1
        )
        self.username.pack(ipady=7, pady=(5, 12))

        tk.Label(
            kotak,
            text="Password",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 10, "bold")
        ).pack(anchor="w")

        self.password = tk.Entry(
            kotak,
            width=32,
            show="*",
            font=(FONT, 11),
            relief="solid",
            bd=1
        )
        self.password.pack(ipady=7, pady=(5, 18))

        buat_tombol(
            kotak,
            "MASUK",
            self.proses_login,
            warna=LIGHT_PINK,
            lebar=30
        ).pack(fill="x")

        tk.Label(
            frame,
            text="Bloom Flower Shop | Aplikasi Kasir",
            bg=BG,
            fg=GRAY,
            font=(FONT, 9)
        ).pack(pady=15)

        self.username.focus()
        self.root.bind(
            "<Return>",
            lambda event: self.proses_login()
        )

    def proses_login(self):
        if (
            self.username.get() == "admin"
            and self.password.get() == "admin123"
        ):
            self.root.unbind("<Return>")
            self.tampilkan_aplikasi()
        else:
            messagebox.showerror(
                "Login Gagal",
                "Username atau password salah!"
            )

    # ==================================================
    # TAMPILAN UTAMA
    # ==================================================

    def tampilkan_aplikasi(self):
        bersihkan(self.root)

        self.sidebar = tk.Frame(
            self.root,
            bg=LIGHT_PINK,
            width=220
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="BLOOM",
            bg=LIGHT_PINK,
            fg=DARK_PINK,
            font=(FONT, 25, "bold")
        ).pack(pady=(30, 0))

        tk.Label(
            self.sidebar,
            text="FLOWER SHOP",
            bg=LIGHT_PINK,
            fg=GRAY,
            font=(FONT, 9, "bold")
        ).pack(pady=(0, 35))

        menu = [
            ("Dashboard", self.halaman_dashboard),
            ("Data Produk", self.halaman_produk),
            ("Kasir / Transaksi", self.halaman_kasir),
            ("Laporan Pendapatan", self.halaman_laporan)
        ]

        for teks, fungsi in menu:
            tk.Button(
                self.sidebar,
                text=teks,
                command=fungsi,
                bg=LIGHT_PINK,
                fg=DARK,
                activebackground=WHITE,
                activeforeground=DARK_PINK,
                font=(FONT, 10, "bold"),
                relief="flat",
                anchor="w",
                padx=22,
                pady=13,
                cursor="hand2"
            ).pack(fill="x", padx=10, pady=3)

        tk.Frame(
            self.sidebar,
            bg="#E8CBD2",
            height=1
        ).pack(fill="x", padx=18, pady=22)

        tk.Label(
            self.sidebar,
            text="Admin",
            bg=LIGHT_PINK,
            fg=DARK,
            font=(FONT, 11, "bold")
        ).pack()

        buat_tombol(
            self.sidebar,
            "Logout",
            self.tampilkan_login,
            warna="#EAC7CE",
            lebar=20
        ).pack(side="bottom", pady=22)

        self.konten = tk.Frame(
            self.root,
            bg=BG
        )
        self.konten.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.halaman_dashboard()

    def judul_halaman(self, judul, keterangan=""):
        bagian = tk.Frame(self.konten, bg=BG)
        bagian.pack(fill="x", padx=28, pady=(20, 12))

        tk.Label(
            bagian,
            text=judul,
            bg=BG,
            fg=DARK,
            font=(FONT, 20, "bold")
        ).pack(anchor="w")

        tk.Label(
            bagian,
            text=keterangan,
            bg=BG,
            fg=GRAY,
            font=(FONT, 9)
        ).pack(anchor="w", pady=3)

    # ==================================================
    # DASHBOARD
    # ==================================================

    def halaman_dashboard(self):
        bersihkan(self.konten)

        self.judul_halaman(
            "Dashboard",
            "Selamat datang di Bloom Flower Shop"
        )

        conn = koneksi()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM produk")
        total_produk = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM transaksi")
        total_transaksi = cur.fetchone()[0]

        cur.execute(
            "SELECT COALESCE(SUM(total),0) FROM transaksi"
        )
        pendapatan = cur.fetchone()[0]

        cur.execute(
            "SELECT COALESCE(SUM(stok),0) FROM produk"
        )
        total_stok = cur.fetchone()[0]

        cur.execute(
            "SELECT id,nama,harga,stok FROM produk ORDER BY id"
        )
        produk = cur.fetchall()

        conn.close()

        statistik = tk.Frame(self.konten, bg=BG)
        statistik.pack(fill="x", padx=22)

        data = [
            ("Total Produk", total_produk, "#FCE8ED"),
            ("Total Transaksi", total_transaksi, "#F8EBDD"),
            ("Pendapatan", rupiah(pendapatan), "#E8F0E5"),
            ("Total Stok", total_stok, "#F0E9F5")
        ]

        for nama, angka, warna in data:
            kartu = tk.Frame(
                statistik,
                bg=warna,
                padx=15,
                pady=17
            )
            kartu.pack(
                side="left",
                fill="both",
                expand=True,
                padx=6
            )

            tk.Label(
                kartu,
                text=nama,
                bg=warna,
                fg=GRAY,
                font=(FONT, 9)
            ).pack(anchor="w")

            tk.Label(
                kartu,
                text=angka,
                bg=warna,
                fg=DARK,
                font=(FONT, 15, "bold")
            ).pack(anchor="w", pady=6)

        tk.Label(
            self.konten,
            text="Daftar Produk",
            bg=BG,
            fg=DARK,
            font=(FONT, 14, "bold")
        ).pack(anchor="w", padx=28, pady=(22, 8))

        tabel = ttk.Treeview(
            self.konten,
            columns=("id", "nama", "harga", "stok"),
            show="headings",
            height=15
        )

        for kolom, teks, lebar in [
            ("id", "ID", 60),
            ("nama", "Nama Produk", 350),
            ("harga", "Harga", 180),
            ("stok", "Stok", 100)
        ]:
            tabel.heading(kolom, text=teks)
            tabel.column(
                kolom,
                width=lebar,
                anchor="center"
            )

        tabel.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=5
        )

        for item in produk:
            tabel.insert(
                "",
                "end",
                values=(
                    item[0],
                    item[1],
                    rupiah(item[2]),
                    item[3]
                )
            )

    # ==================================================
    # DATA PRODUK
    # ==================================================

    def halaman_produk(self):
        bersihkan(self.konten)

        self.judul_halaman(
            "Data Produk",
            "Kelola produk dan persediaan toko bunga"
        )

        baris = tk.Frame(self.konten, bg=BG)
        baris.pack(fill="x", padx=28, pady=5)

        buat_tombol(
            baris,
            "+ Tambah Produk",
            self.tambah_produk
        ).pack(side="left", padx=4)

        buat_tombol(
            baris,
            "Edit Produk",
            self.edit_produk,
            warna=CREAM
        ).pack(side="left", padx=4)

        buat_tombol(
            baris,
            "Hapus Produk",
            self.hapus_produk,
            warna="#F5D5D9"
        ).pack(side="left", padx=4)

        self.tabel_produk = ttk.Treeview(
            self.konten,
            columns=("id", "nama", "harga", "stok"),
            show="headings",
            height=17
        )

        for kolom, teks, lebar in [
            ("id", "ID", 60),
            ("nama", "Nama Produk", 350),
            ("harga", "Harga", 180),
            ("stok", "Stok", 100)
        ]:
            self.tabel_produk.heading(kolom, text=teks)
            self.tabel_produk.column(
                kolom,
                width=lebar,
                anchor="center"
            )

        self.tabel_produk.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=15
        )

        self.muat_produk()

    def muat_produk(self):
        for item in self.tabel_produk.get_children():
            self.tabel_produk.delete(item)

        conn = koneksi()
        cur = conn.cursor()

        cur.execute("""
            SELECT id,nama,harga,stok
            FROM produk ORDER BY id
        """)

        for data in cur.fetchall():
            self.tabel_produk.insert(
                "",
                "end",
                values=(
                    data[0],
                    data[1],
                    rupiah(data[2]),
                    data[3]
                )
            )

        conn.close()

    def dialog_produk(self, judul, data=None):
        jendela = tk.Toplevel(self.root)
        jendela.title(judul)
        jendela.geometry("400x350")
        jendela.configure(bg=WHITE)
        jendela.resizable(False, False)
        jendela.transient(self.root)
        jendela.grab_set()

        tk.Label(
            jendela,
            text=judul,
            bg=WHITE,
            fg=DARK_PINK,
            font=(FONT, 17, "bold")
        ).pack(pady=18)

        field = {}

        daftar = [
            ("Nama Produk", data[1] if data else ""),
            ("Harga", str(data[2]) if data else ""),
            ("Stok", str(data[3]) if data else "")
        ]

        for label, nilai in daftar:
            tk.Label(
                jendela,
                text=label,
                bg=WHITE,
                fg=DARK,
                font=(FONT, 10, "bold")
            ).pack(anchor="w", padx=35)

            entri = tk.Entry(
                jendela,
                font=(FONT, 11),
                relief="solid",
                bd=1
            )
            entri.pack(
                fill="x",
                padx=35,
                pady=(4, 10),
                ipady=5
            )
            entri.insert(0, nilai)
            field[label] = entri

        def simpan():
            try:
                nama = field["Nama Produk"].get().strip()
                harga = int(field["Harga"].get())
                stok = int(field["Stok"].get())

                if not nama or harga <= 0 or stok < 0:
                    raise ValueError

                conn = koneksi()
                cur = conn.cursor()

                if data:
                    cur.execute("""
                        UPDATE produk
                        SET nama=?, harga=?, stok=?
                        WHERE id=?
                    """, (
                        nama, harga, stok, data[0]
                    ))
                else:
                    cur.execute("""
                        INSERT INTO produk(nama,harga,stok,gambar)
                        VALUES(?,?,?,'')
                    """, (
                        nama, harga, stok
                    ))

                conn.commit()
                conn.close()

                jendela.destroy()
                self.muat_produk()

                messagebox.showinfo(
                    "Berhasil",
                    "Data produk berhasil disimpan."
                )

            except ValueError:
                messagebox.showerror(
                    "Data Salah",
                    "Periksa nama, harga, dan stok."
                )

            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Gagal",
                    "Nama produk sudah digunakan."
                )

        buat_tombol(
            jendela,
            "Simpan Produk",
            simpan,
            lebar=25
        ).pack(pady=12)

    def tambah_produk(self):
        self.dialog_produk("Tambah Produk")

    def edit_produk(self):
        pilihan = self.tabel_produk.selection()

        if not pilihan:
            messagebox.showwarning(
                "Pilih Produk",
                "Pilih produk yang ingin diedit."
            )
            return

        pid = self.tabel_produk.item(
            pilihan[0]
        )["values"][0]

        conn = koneksi()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM produk WHERE id=?",
            (pid,)
        )
        data = cur.fetchone()
        conn.close()

        self.dialog_produk("Edit Produk", data)

    def hapus_produk(self):
        pilihan = self.tabel_produk.selection()

        if not pilihan:
            messagebox.showwarning(
                "Pilih Produk",
                "Pilih produk yang ingin dihapus."
            )
            return

        pid = self.tabel_produk.item(
            pilihan[0]
        )["values"][0]

        if messagebox.askyesno(
            "Konfirmasi",
            "Yakin ingin menghapus produk ini?"
        ):
            conn = koneksi()
            conn.execute(
                "DELETE FROM produk WHERE id=?",
                (pid,)
            )
            conn.commit()
            conn.close()

            self.muat_produk()

    # ==================================================
    # KASIR / TRANSAKSI
    # ==================================================

    def halaman_kasir(self):
        bersihkan(self.konten)
        self.keranjang = {}

        self.judul_halaman(
            "Kasir / Transaksi",
            "Pilih produk, masukkan jumlah, lalu lakukan pembayaran"
        )

        # PILIH PRODUK
        atas = tk.Frame(
            self.konten,
            bg=WHITE,
            padx=18,
            pady=13
        )
        atas.pack(fill="x", padx=25, pady=5)

        tk.Label(
            atas,
            text="Pilih Produk",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        conn = koneksi()
        cur = conn.cursor()

        cur.execute("""
            SELECT id,nama,harga,stok
            FROM produk ORDER BY nama
        """)

        self.daftar_produk = cur.fetchall()
        conn.close()

        self.peta_produk = {
            f"{p[1]} | {rupiah(p[2])} | Stok {p[3]}": p
            for p in self.daftar_produk
        }

        self.pilih_produk = ttk.Combobox(
            atas,
            values=list(self.peta_produk.keys()),
            state="readonly",
            width=42,
            font=(FONT, 10)
        )
        self.pilih_produk.grid(
            row=1,
            column=0,
            padx=(0, 15),
            pady=8
        )

        tk.Label(
            atas,
            text="Jumlah",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 10, "bold")
        ).grid(row=0, column=1, sticky="w")

        self.input_jumlah = tk.Entry(
            atas,
            width=10,
            font=(FONT, 11),
            relief="solid",
            bd=1
        )
        self.input_jumlah.grid(
            row=1,
            column=1,
            padx=10,
            ipady=5
        )
        self.input_jumlah.insert(0, "1")

        buat_tombol(
            atas,
            "Tambah ke Keranjang",
            self.tambah_keranjang,
            lebar=20
        ).grid(row=1, column=2, padx=10)

        # KERANJANG
        tk.Label(
            self.konten,
            text="Keranjang Belanja",
            bg=BG,
            fg=DARK,
            font=(FONT, 14, "bold")
        ).pack(
            anchor="w",
            padx=28,
            pady=(15, 8)
        )

        self.tabel_keranjang = ttk.Treeview(
            self.konten,
            columns=("nama", "jumlah", "harga", "subtotal"),
            show="headings",
            height=5
        )

        for kolom, teks, lebar in [
            ("nama", "Nama Produk", 260),
            ("jumlah", "Jumlah", 100),
            ("harga", "Harga", 150),
            ("subtotal", "Subtotal", 160)
        ]:
            self.tabel_keranjang.heading(
                kolom,
                text=teks
            )
            self.tabel_keranjang.column(
                kolom,
                width=lebar,
                anchor="center"
            )

        self.tabel_keranjang.pack(
            fill="x",
            padx=25,
            pady=5
        )

        buat_tombol(
            self.konten,
            "Hapus dari Keranjang",
            self.hapus_keranjang,
            warna="#F5D5D9",
            lebar=20
        ).pack(
            anchor="w",
            padx=25,
            pady=5
        )

        # PEMBAYARAN
        pembayaran = tk.Frame(
            self.konten,
            bg=WHITE,
            padx=20,
            pady=14
        )
        pembayaran.pack(
            fill="x",
            padx=25,
            pady=8
        )

        self.label_total = tk.Label(
            pembayaran,
            text="Total Belanja: Rp 0",
            bg=WHITE,
            fg=DARK_PINK,
            font=(FONT, 16, "bold")
        )
        self.label_total.pack(anchor="w", pady=(0, 10))

        baris_bayar = tk.Frame(
            pembayaran,
            bg=WHITE
        )
        baris_bayar.pack(anchor="w")

        kolom_bayar = tk.Frame(
            baris_bayar,
            bg=WHITE
        )
        kolom_bayar.pack(side="left")

        tk.Label(
            kolom_bayar,
            text="Uang Dibayar",
            bg=WHITE,
            fg=DARK,
            font=(FONT, 10, "bold")
        ).pack(anchor="w")

        self.input_bayar = tk.Entry(
            kolom_bayar,
            width=25,
            font=(FONT, 11),
            relief="solid",
            bd=1
        )
        self.input_bayar.pack(
            ipady=6,
            pady=5
        )

        buat_tombol(
            baris_bayar,
            "PROSES PEMBAYARAN",
            self.proses_transaksi,
            warna=PINK,
            lebar=23
        ).pack(
            side="left",
            padx=20,
            pady=10
        )

        tk.Label(
            pembayaran,
            text="Masukkan nominal uang dari pelanggan.",
            bg=WHITE,
            fg=GRAY,
            font=(FONT, 9)
        ).pack(anchor="w", pady=(3, 0))

    def tambah_keranjang(self):
        pilihan = self.pilih_produk.get()

        if pilihan not in self.peta_produk:
            messagebox.showwarning(
                "Pilih Produk",
                "Silakan pilih produk terlebih dahulu."
            )
            return

        produk = self.peta_produk[pilihan]

        try:
            jumlah = int(self.input_jumlah.get())

            if jumlah <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Jumlah Salah",
                "Masukkan jumlah berupa angka lebih dari 0."
            )
            return

        pid, nama, harga, stok = produk

        jumlah_lama = self.keranjang.get(
            pid, {}
        ).get("jumlah", 0)

        if jumlah_lama + jumlah > stok:
            messagebox.showwarning(
                "Stok Tidak Cukup",
                f"Stok {nama} hanya tersedia {stok}."
            )
            return

        if pid in self.keranjang:
            self.keranjang[pid]["jumlah"] += jumlah
        else:
            self.keranjang[pid] = {
                "nama": nama,
                "harga": harga,
                "jumlah": jumlah,
                "stok": stok
            }

        self.input_jumlah.delete(0, "end")
        self.input_jumlah.insert(0, "1")

        self.muat_keranjang()

    def muat_keranjang(self):
        for item in self.tabel_keranjang.get_children():
            self.tabel_keranjang.delete(item)

        total = 0

        for pid, item in self.keranjang.items():
            subtotal = item["harga"] * item["jumlah"]
            total += subtotal

            self.tabel_keranjang.insert(
                "",
                "end",
                iid=str(pid),
                values=(
                    item["nama"],
                    item["jumlah"],
                    rupiah(item["harga"]),
                    rupiah(subtotal)
                )
            )

        self.label_total.config(
            text=f"Total Belanja: {rupiah(total)}"
        )

    def hapus_keranjang(self):
        pilihan = self.tabel_keranjang.selection()

        if not pilihan:
            messagebox.showwarning(
                "Pilih Produk",
                "Pilih produk yang ingin dihapus."
            )
            return

        for pid in pilihan:
            self.keranjang.pop(int(pid), None)

        self.muat_keranjang()

    # ==================================================
    # PROSES PEMBAYARAN
    # ==================================================

    def proses_transaksi(self):
        if not self.keranjang:
            messagebox.showwarning(
                "Keranjang Kosong",
                "Tambahkan produk terlebih dahulu."
            )
            return

        total = sum(
            item["harga"] * item["jumlah"]
            for item in self.keranjang.values()
        )

        try:
            bayar = int(
                self.input_bayar.get().replace(".", "").replace(",", "")
            )

            if bayar < total:
                messagebox.showerror(
                    "Pembayaran Kurang",
                    f"Total belanja adalah {rupiah(total)}."
                )
                return

        except ValueError:
            messagebox.showerror(
                "Pembayaran Salah",
                "Masukkan nominal pembayaran dengan benar."
            )
            return

        kembalian = bayar - total
        tanggal = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        conn = koneksi()
        cur = conn.cursor()

        try:
            # Periksa stok terbaru
            for pid, item in self.keranjang.items():
                cur.execute(
                    "SELECT stok FROM produk WHERE id=?",
                    (pid,)
                )
                hasil = cur.fetchone()

                if hasil is None or hasil[0] < item["jumlah"]:
                    raise ValueError(
                        f"Stok {item['nama']} tidak mencukupi."
                    )

            cur.execute("""
                INSERT INTO transaksi(
                    tanggal,total,bayar,kembalian
                )
                VALUES(?,?,?,?)
            """, (
                tanggal,
                total,
                bayar,
                kembalian
            ))

            transaksi_id = cur.lastrowid

            for pid, item in self.keranjang.items():
                subtotal = item["harga"] * item["jumlah"]

                cur.execute("""
                    INSERT INTO detail_transaksi(
                        transaksi_id,
                        nama_produk,
                        jumlah,
                        harga,
                        subtotal
                    )
                    VALUES(?,?,?,?,?)
                """, (
                    transaksi_id,
                    item["nama"],
                    item["jumlah"],
                    item["harga"],
                    subtotal
                ))

                cur.execute("""
                    UPDATE produk
                    SET stok = stok - ?
                    WHERE id=?
                """, (
                    item["jumlah"],
                    pid
                ))

            conn.commit()

        except Exception as e:
            conn.rollback()
            conn.close()
            messagebox.showerror(
                "Transaksi Gagal",
                str(e)
            )
            return

        conn.close()

        self.buat_resi(
            transaksi_id,
            tanggal,
            total,
            bayar,
            kembalian,
            self.keranjang.copy()
        )

        self.keranjang = {}
        self.tampilkan_resi()

    # ==================================================
    # RESI
    # ==================================================

    def buat_resi(
        self,
        transaksi_id,
        tanggal,
        total,
        bayar,
        kembalian,
        keranjang
    ):
        isi = []

        isi.append("=" * 42)
        isi.append("           BLOOM FLOWER SHOP")
        isi.append("             STRUK PEMBELIAN")
        isi.append("=" * 42)
        isi.append(f"No. Transaksi : {transaksi_id}")
        isi.append(f"Tanggal       : {tanggal}")
        isi.append("-" * 42)

        for item in keranjang.values():
            isi.append(item["nama"])
            isi.append(
                f'{item["jumlah"]} x {rupiah(item["harga"])}'
                f' = {rupiah(item["jumlah"] * item["harga"])}'
            )

        isi.append("-" * 42)
        isi.append(f"TOTAL      : {rupiah(total)}")
        isi.append(f"DIBAYAR    : {rupiah(bayar)}")
        isi.append(f"KEMBALIAN  : {rupiah(kembalian)}")
        isi.append("=" * 42)
        isi.append("       Terima kasih telah berbelanja")
        isi.append("             di Bloom Flower Shop")
        isi.append("=" * 42)

        nama_file = f"resi_{transaksi_id}.txt"

        self.resi_terakhir = os.path.abspath(
            os.path.join(FOLDER_RESI, nama_file)
        )

        with open(
            self.resi_terakhir,
            "w",
            encoding="utf-8"
        ) as file:
            file.write("\n".join(isi))

    def tampilkan_resi(self, path=None):
        path = path or self.resi_terakhir

        if not path or not os.path.exists(path):
            messagebox.showerror(
                "Resi Tidak Ada",
                "File resi tidak ditemukan."
            )
            return

        jendela = tk.Toplevel(self.root)
        jendela.title("Resi Pembelian")
        jendela.geometry("450x530")
        jendela.configure(bg=WHITE)

        tk.Label(
            jendela,
            text="TRANSAKSI BERHASIL!",
            bg=WHITE,
            fg=DARK_PINK,
            font=(FONT, 16, "bold")
        ).pack(pady=12)

        kotak = tk.Text(
            jendela,
            font=("Consolas", 9),
            width=45,
            height=21,
            relief="solid",
            bd=1
        )
        kotak.pack(padx=20, pady=5)

        with open(path, "r", encoding="utf-8") as file:
            kotak.insert("1.0", file.read())

        kotak.config(state="disabled")

        baris = tk.Frame(jendela, bg=WHITE)
        baris.pack(pady=12)

        buat_tombol(
            baris,
            "Cetak Resi",
            lambda: self.cetak_resi(path),
            lebar=11
        ).pack(side="left", padx=4)

        buat_tombol(
            baris,
            "Buka File",
            lambda: self.buka_resi(path),
            warna=CREAM,
            lebar=11
        ).pack(side="left", padx=4)

        buat_tombol(
            baris,
            "Selesai",
            lambda: self.setelah_resi(jendela),
            warna="#F5D5D9",
            lebar=11
        ).pack(side="left", padx=4)

    def setelah_resi(self, jendela):
        jendela.destroy()
        self.halaman_dashboard()

    def buka_resi(self, path):
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])

        except Exception as e:
            messagebox.showerror(
                "Gagal Membuka",
                str(e)
            )

    def cetak_resi(self, path):
        try:
            if sys.platform == "win32":
                os.startfile(path, "print")
            else:
                subprocess.Popen(["lp", path])

            messagebox.showinfo(
                "Cetak Resi",
                "Perintah cetak sudah dikirim ke printer."
            )

        except Exception as e:
            messagebox.showerror(
                "Gagal Mencetak",
                "Buka file resi lalu cetak dari aplikasi teks.\n\n"
                + str(e)
            )

    # ==================================================
    # LAPORAN PENDAPATAN
    # ==================================================

    def halaman_laporan(self):
        bersihkan(self.konten)

        self.judul_halaman(
            "Laporan Pendapatan",
            "Riwayat transaksi dan pendapatan toko bunga"
        )

        conn = koneksi()
        cur = conn.cursor()

        cur.execute("""
            SELECT COUNT(*), COALESCE(SUM(total),0)
            FROM transaksi
        """)

        jumlah, pendapatan = cur.fetchone()

        cur.execute("""
            SELECT id,tanggal,total,bayar,kembalian
            FROM transaksi
            ORDER BY id DESC
        """)

        data_transaksi = cur.fetchall()
        conn.close()

        ringkasan = tk.Frame(
            self.konten,
            bg=LIGHT_PINK,
            padx=20,
            pady=15
        )
        ringkasan.pack(fill="x", padx=28, pady=8)

        tk.Label(
            ringkasan,
            text=f"Total Transaksi: {jumlah}",
            bg=LIGHT_PINK,
            fg=DARK,
            font=(FONT, 11, "bold")
        ).pack(anchor="w")

        tk.Label(
            ringkasan,
            text=f"Total Pendapatan: {rupiah(pendapatan)}",
            bg=LIGHT_PINK,
            fg=DARK_PINK,
            font=(FONT, 17, "bold")
        ).pack(anchor="w", pady=4)

        self.tabel_laporan = ttk.Treeview(
            self.konten,
            columns=(
                "id",
                "tanggal",
                "total",
                "bayar",
                "kembalian"
            ),
            show="headings",
            height=14
        )

        daftar_kolom = [
            ("id", "ID Transaksi", 90),
            ("tanggal", "Tanggal", 190),
            ("total", "Total", 150),
            ("bayar", "Dibayar", 150),
            ("kembalian", "Kembalian", 150)
        ]

        for kolom, teks, lebar in daftar_kolom:
            self.tabel_laporan.heading(
                kolom,
                text=teks
            )
            self.tabel_laporan.column(
                kolom,
                width=lebar,
                anchor="center"
            )

        self.tabel_laporan.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=12
        )

        for data in data_transaksi:
            self.tabel_laporan.insert(
                "",
                "end",
                values=(
                    data[0],
                    data[1],
                    rupiah(data[2]),
                    rupiah(data[3]),
                    rupiah(data[4])
                )
            )

        buat_tombol(
            self.konten,
            "Cetak Ulang Resi",
            self.cetak_ulang_resi,
            warna=CREAM,
            lebar=20
        ).pack(anchor="w", padx=28, pady=5)

    def cetak_ulang_resi(self):
        pilihan = self.tabel_laporan.selection()

        if not pilihan:
            messagebox.showwarning(
                "Pilih Transaksi",
                "Pilih transaksi yang ingin dilihat resinya."
            )
            return

        transaksi_id = self.tabel_laporan.item(
            pilihan[0]
        )["values"][0]

        conn = koneksi()
        cur = conn.cursor()

        cur.execute("""
            SELECT tanggal,total,bayar,kembalian
            FROM transaksi WHERE id=?
        """, (transaksi_id,))

        transaksi = cur.fetchone()

        cur.execute("""
            SELECT nama_produk,jumlah,harga
            FROM detail_transaksi
            WHERE transaksi_id=?
        """, (transaksi_id,))

        detail = cur.fetchall()
        conn.close()

        if transaksi is None:
            messagebox.showerror(
                "Data Tidak Ada",
                "Transaksi tidak ditemukan."
            )
            return

        tanggal, total, bayar, kembalian = transaksi

        keranjang = {}

        for i, item in enumerate(detail):
            nama, jumlah, harga = item

            keranjang[i] = {
                "nama": nama,
                "jumlah": jumlah,
                "harga": harga
            }

        self.buat_resi(
            transaksi_id,
            tanggal,
            total,
            bayar,
            kembalian,
            keranjang
        )

        self.tampilkan_resi()

# ==================================================
# JALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":
    inisialisasi_database()

    root = tk.Tk()
    aplikasi = BloomFlowerShop(root)

    root.mainloop()