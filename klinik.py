
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import os
import sys
import subprocess

# =====================================================
# KONFIGURASI APLIKASI
# =====================================================

DB = "klinik_sehat_v2.db"
FOLDER_RESI = "resi_klinik_v2"

os.makedirs(FOLDER_RESI, exist_ok=True)

HIJAU = "#19866B"
HIJAU_TUA = "#105B49"
BG = "#F2F7F4"
PUTIH = "#FFFFFF"
TEKS = "#263A34"
MERAH = "#C94C4C"


# =====================================================
# DATABASE BARU
# =====================================================

def koneksi():
    return sqlite3.connect(DB)


def siapkan_database():
    db = koneksi()
    c = db.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS pasien(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            umur INTEGER,
            jk TEXT,
            hp TEXT,
            alamat TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS dokter(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            spesialis TEXT,
            jadwal TEXT,
            biaya INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS obat(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            harga INTEGER DEFAULT 0,
            stok INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS konsultasi(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            pasien TEXT,
            dokter TEXT,
            keluhan TEXT,
            balasan TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS transaksi(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            pasien TEXT,
            total INTEGER,
            bayar INTEGER,
            kembali INTEGER,
            rincian TEXT
        )
    """)

    c.execute("SELECT COUNT(*) FROM dokter")
    if c.fetchone()[0] == 0:
        c.executemany("""
            INSERT INTO dokter(nama,spesialis,jadwal,biaya)
            VALUES(?,?,?,?)
        """, [
            ("Dr. Andi", "Dokter Umum", "Senin-Jumat", 50000),
            ("Dr. Siti", "Dokter Anak", "Senin-Sabtu", 75000),
            ("Dr. Budi", "Dokter Gigi", "Selasa-Sabtu", 80000)
        ])

    c.execute("SELECT COUNT(*) FROM obat")
    if c.fetchone()[0] == 0:
        c.executemany("""
            INSERT INTO obat(nama,harga,stok)
            VALUES(?,?,?)
        """, [
            ("Paracetamol", 5000, 50),
            ("Vitamin C", 8000, 40),
            ("Antasida", 6000, 30),
            ("OBH", 15000, 25),
            ("Betadine", 12000, 20),
            ("Amoxicillin", 10000, 30)
        ])

    db.commit()
    db.close()


def ambil_data(query, parameter=()):
    db = koneksi()
    c = db.cursor()
    c.execute(query, parameter)
    hasil = c.fetchall()
    db.close()
    return hasil


siapkan_database()


# =====================================================
# JENDELA UTAMA
# =====================================================

root = tk.Tk()
root.title("Klinik Sehat & Apotek")
root.geometry("1280x760")
root.minsize(1050, 650)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=PUTIH,
    foreground=TEKS,
    fieldbackground=PUTIH,
    rowheight=28,
    font=("Arial", 9)
)

style.configure(
    "Treeview.Heading",
    background=HIJAU,
    foreground=PUTIH,
    font=("Arial", 9, "bold")
)


# =====================================================
# KERANGKA TAMPILAN
# =====================================================

sidebar = tk.Frame(root, bg=HIJAU_TUA, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

area = tk.Frame(root, bg=BG)
area.pack(side="right", fill="both", expand=True)

header = tk.Frame(area, bg=PUTIH, height=65)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="KLINIK SEHAT & APOTEK",
    bg=PUTIH,
    fg=HIJAU_TUA,
    font=("Arial", 16, "bold")
).pack(side="left", padx=25, pady=18)

label_tanggal = tk.Label(
    header,
    text=datetime.now().strftime("%d-%m-%Y"),
    bg=PUTIH,
    fg=TEKS,
    font=("Arial", 10)
)
label_tanggal.pack(side="right", padx=25)

konten = tk.Frame(area, bg=BG)
konten.pack(fill="both", expand=True, padx=22, pady=18)


# =====================================================
# FUNGSI TAMPILAN
# =====================================================

def bersihkan():
    for widget in konten.winfo_children():
        widget.destroy()


def judul_halaman(judul, keterangan=""):
    tk.Label(
        konten,
        text=judul,
        bg=BG,
        fg=HIJAU_TUA,
        font=("Arial", 21, "bold")
    ).pack(anchor="w")

    if keterangan:
        tk.Label(
            konten,
            text=keterangan,
            bg=BG,
            fg="#718078",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(4, 12))


def tombol(parent, teks, perintah, warna=HIJAU):
    return tk.Button(
        parent,
        text=teks,
        command=perintah,
        bg=warna,
        fg=PUTIH,
        activebackground=HIJAU_TUA,
        activeforeground=PUTIH,
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=12,
        pady=8,
        cursor="hand2"
    )


def buat_tree(parent, kolom, tinggi=7):
    frame = tk.Frame(parent, bg=BG)
    frame.pack(fill="both", expand=True, pady=8)

    tree = ttk.Treeview(
        frame,
        columns=kolom,
        show="headings",
        height=tinggi
    )

    for nama in kolom:
        tree.heading(nama, text=nama)
        tree.column(nama, width=125, anchor="center")

    scroll_y = ttk.Scrollbar(
        frame, orient="vertical", command=tree.yview
    )

    scroll_x = ttk.Scrollbar(
        frame, orient="horizontal", command=tree.xview
    )

    tree.configure(
        yscrollcommand=scroll_y.set,
        xscrollcommand=scroll_x.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    scroll_y.grid(row=0, column=1, sticky="ns")
    scroll_x.grid(row=1, column=0, sticky="ew")

    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    return tree


def input_form(parent, label, variabel, lebar=42):
    tk.Label(
        parent,
        text=label,
        bg=PUTIH,
        fg=TEKS,
        font=("Arial", 9, "bold")
    ).pack(anchor="w", pady=(4, 2))

    entry = tk.Entry(
        parent,
        textvariable=variabel,
        width=lebar,
        font=("Arial", 10),
        relief="solid",
        bd=1
    )
    entry.pack(anchor="w", pady=(0, 4))
    return entry


# =====================================================
# DASHBOARD
# =====================================================

def halaman_dashboard():
    bersihkan()

    judul_halaman(
        "Dashboard Klinik",
        "Selamat datang di Sistem Informasi Klinik Sehat & Apotek."
    )

    pasien = ambil_data("SELECT COUNT(*) FROM pasien")[0][0]
    dokter = ambil_data("SELECT COUNT(*) FROM dokter")[0][0]
    obat = ambil_data("SELECT COUNT(*) FROM obat")[0][0]
    transaksi = ambil_data("SELECT COUNT(*) FROM transaksi")[0][0]

    pendapatan = ambil_data(
        "SELECT COALESCE(SUM(total),0) FROM transaksi"
    )[0][0]

    kartu = tk.Frame(konten, bg=BG)
    kartu.pack(fill="x", pady=12)

    for nama, angka in [
        ("TOTAL PASIEN", pasien),
        ("TOTAL DOKTER", dokter),
        ("JENIS OBAT", obat),
        ("TRANSAKSI", transaksi)
    ]:
        kotak = tk.Frame(
            kartu, bg=PUTIH, padx=15, pady=17
        )
        kotak.pack(
            side="left", fill="both",
            expand=True, padx=6
        )

        tk.Label(
            kotak,
            text=nama,
            bg=PUTIH,
            fg="#718078",
            font=("Arial", 9, "bold")
        ).pack()

        tk.Label(
            kotak,
            text=str(angka),
            bg=PUTIH,
            fg=HIJAU,
            font=("Arial", 24, "bold")
        ).pack(pady=5)

    tk.Label(
        konten,
        text="TOTAL PENDAPATAN : Rp {:,}".format(pendapatan),
        bg=HIJAU_TUA,
        fg=PUTIH,
        font=("Arial", 15, "bold"),
        padx=15,
        pady=13
    ).pack(fill="x", pady=8)

    bagian = tk.Frame(konten, bg=BG)
    bagian.pack(fill="both", expand=True, pady=8)

    kiri = tk.Frame(bagian, bg=PUTIH, padx=18, pady=15)
    kiri.pack(side="left", fill="both", expand=True, padx=(0, 8))

    kanan = tk.Frame(bagian, bg=PUTIH, padx=18, pady=15)
    kanan.pack(side="right", fill="both", expand=True, padx=(8, 0))

    tk.Label(
        kiri,
        text="JAM OPERASIONAL KLINIK",
        bg=PUTIH,
        fg=HIJAU_TUA,
        font=("Arial", 13, "bold")
    ).pack(anchor="w", pady=(0, 12))

    jadwal = [
        ("Senin - Jumat", "08.00 - 20.00 WIB"),
        ("Sabtu", "08.00 - 17.00 WIB"),
        ("Minggu", "09.00 - 14.00 WIB"),
        ("Hari Libur", "Menyesuaikan")
    ]

    for hari, jam in jadwal:
        baris = tk.Frame(kiri, bg=PUTIH)
        baris.pack(fill="x", pady=7)

        tk.Label(
            baris, text=hari,
            bg=PUTIH, fg=TEKS
        ).pack(side="left")

        tk.Label(
            baris, text=jam,
            bg=PUTIH, fg=HIJAU,
            font=("Arial", 9, "bold")
        ).pack(side="right")

    tk.Label(
        kanan,
        text="INFORMASI LAYANAN",
        bg=PUTIH,
        fg=HIJAU_TUA,
        font=("Arial", 13, "bold")
    ).pack(anchor="w", pady=(0, 12))

    for layanan in [
        "Pemeriksaan kesehatan umum",
        "Konsultasi dokter",
        "Pelayanan dokter anak",
        "Pelayanan dokter gigi",
        "Pembelian obat di apotek",
        "Pembayaran dan cetak resi"
    ]:
        tk.Label(
            kanan,
            text="• " + layanan,
            bg=PUTIH,
            fg=TEKS
        ).pack(anchor="w", pady=5)

    tk.Label(
        konten,
        text="Silakan pilih menu di sebelah kiri untuk mengelola data klinik.",
        bg=BG,
        fg="#718078"
    ).pack(anchor="w", pady=5)


# =====================================================
# DATA PASIEN
# =====================================================

def halaman_pasien():
    bersihkan()
    judul_halaman("Data Pasien", "Tambah dan kelola data pasien.")

    form = tk.Frame(konten, bg=PUTIH, padx=18, pady=12)
    form.pack(fill="x")

    nama = tk.StringVar()
    umur = tk.StringVar()
    jk = tk.StringVar(value="Laki-laki")
    hp = tk.StringVar()
    alamat = tk.StringVar()

    input_form(form, "Nama Lengkap", nama)
    input_form(form, "Umur", umur)

    tk.Label(
        form, text="Jenis Kelamin",
        bg=PUTIH, fg=TEKS
    ).pack(anchor="w")

    ttk.Combobox(
        form,
        textvariable=jk,
        values=["Laki-laki", "Perempuan"],
        state="readonly",
        width=39
    ).pack(anchor="w", pady=4)

    input_form(form, "Nomor HP", hp)
    input_form(form, "Alamat", alamat)

    def simpan():
        if not nama.get().strip():
            messagebox.showwarning("Peringatan", "Nama pasien wajib diisi.")
            return

        if not umur.get().strip().isdigit():
            messagebox.showwarning("Peringatan", "Umur harus berupa angka.")
            return

        db = None
        try:
            db = koneksi()
            db.execute("""
                INSERT INTO pasien(nama,umur,jk,hp,alamat)
                VALUES(?,?,?,?,?)
            """, (
                nama.get().strip(),
                int(umur.get()),
                jk.get(),
                hp.get().strip(),
                alamat.get().strip()
            ))
            db.commit()
            db.close()

            messagebox.showinfo("Berhasil", "Data pasien berhasil disimpan.")
            halaman_pasien()

        except Exception as e:
            if db:
                db.close()
            messagebox.showerror("Gagal", str(e))

    tombol(form, "SIMPAN DATA PASIEN", simpan).pack(anchor="w", pady=8)

    tk.Label(
        konten,
        text="DAFTAR PASIEN",
        bg=BG, fg=HIJAU_TUA,
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(10, 0))

    tree = buat_tree(
        konten,
        ("ID", "Nama", "Umur", "Jenis Kelamin", "No HP", "Alamat")
    )

    for row in ambil_data("SELECT * FROM pasien ORDER BY id DESC"):
        tree.insert("", "end", values=row)

    def hapus():
        pilih = tree.selection()
        if not pilih:
            messagebox.showwarning("Peringatan", "Pilih pasien terlebih dahulu.")
            return

        identitas = tree.item(pilih[0])["values"][0]

        if messagebox.askyesno("Konfirmasi", "Hapus data pasien ini?"):
            db = koneksi()
            db.execute("DELETE FROM pasien WHERE id=?", (identitas,))
            db.commit()
            db.close()
            halaman_pasien()

    tombol(konten, "HAPUS PASIEN", hapus, MERAH).pack(anchor="w", pady=5)


# =====================================================
# DATA DOKTER
# =====================================================

def halaman_dokter():
    bersihkan()
    judul_halaman("Data Dokter", "Tambah dan kelola data dokter.")

    form = tk.Frame(konten, bg=PUTIH, padx=18, pady=12)
    form.pack(fill="x")

    nama = tk.StringVar()
    spesialis = tk.StringVar()
    jadwal = tk.StringVar()
    biaya = tk.StringVar()

    input_form(form, "Nama Dokter", nama)
    input_form(form, "Spesialis", spesialis)
    input_form(form, "Jadwal Praktik", jadwal)
    input_form(form, "Biaya Konsultasi (Rp)", biaya)

    def simpan():
        if not nama.get().strip() or not spesialis.get().strip():
            messagebox.showwarning(
                "Peringatan", "Nama dan spesialis dokter wajib diisi."
            )
            return

        try:
            nominal = int(biaya.get())
            if nominal < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Peringatan", "Biaya harus berupa angka positif."
            )
            return

        db = None
        try:
            db = koneksi()
            db.execute("""
                INSERT INTO dokter(nama,spesialis,jadwal,biaya)
                VALUES(?,?,?,?)
            """, (
                nama.get().strip(),
                spesialis.get().strip(),
                jadwal.get().strip(),
                nominal
            ))
            db.commit()
            db.close()

            messagebox.showinfo("Berhasil", "Data dokter berhasil disimpan.")
            halaman_dokter()

        except Exception as e:
            if db:
                db.close()
            messagebox.showerror("Gagal", str(e))

    tombol(form, "SIMPAN DATA DOKTER", simpan).pack(anchor="w", pady=8)

    tk.Label(
        konten,
        text="DAFTAR DOKTER",
        bg=BG, fg=HIJAU_TUA,
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(10, 0))

    tree = buat_tree(
        konten,
        ("ID", "Nama Dokter", "Spesialis", "Jadwal", "Biaya")
    )

    for row in ambil_data("""
        SELECT id,nama,spesialis,jadwal,biaya
        FROM dokter ORDER BY id DESC
    """):
        tree.insert("", "end", values=row)

    def hapus():
        pilih = tree.selection()
        if not pilih:
            messagebox.showwarning("Peringatan", "Pilih dokter terlebih dahulu.")
            return

        identitas = tree.item(pilih[0])["values"][0]

        if messagebox.askyesno("Konfirmasi", "Hapus data dokter ini?"):
            db = koneksi()
            db.execute("DELETE FROM dokter WHERE id=?", (identitas,))
            db.commit()
            db.close()
            halaman_dokter()

    tombol(konten, "HAPUS DOKTER", hapus, MERAH).pack(anchor="w", pady=5)


# =====================================================
# KONSULTASI DOKTER
# =====================================================

def halaman_konsultasi():
    bersihkan()
    judul_halaman(
        "Konsultasi Dokter",
        "Pencatatan keluhan pasien dan balasan dokter."
    )

    form = tk.Frame(konten, bg=PUTIH, padx=15, pady=12)
    form.pack(fill="x")

    pasien = tk.StringVar()
    dokter = tk.StringVar()

    daftar_pasien = [
        x[0] for x in ambil_data("SELECT nama FROM pasien ORDER BY nama")
    ]
    daftar_dokter = [
        x[0] for x in ambil_data("SELECT nama FROM dokter ORDER BY nama")
    ]

    tk.Label(form, text="Nama Pasien", bg=PUTIH).grid(
        row=0, column=0, sticky="w", pady=5
    )
    ttk.Combobox(
        form, textvariable=pasien,
        values=daftar_pasien, state="readonly", width=35
    ).grid(row=0, column=1, padx=10, sticky="w")

    tk.Label(form, text="Nama Dokter", bg=PUTIH).grid(
        row=1, column=0, sticky="w", pady=5
    )
    ttk.Combobox(
        form, textvariable=dokter,
        values=daftar_dokter, state="readonly", width=35
    ).grid(row=1, column=1, padx=10, sticky="w")

    tk.Label(form, text="Keluhan Pasien", bg=PUTIH).grid(
        row=2, column=0, sticky="nw", pady=5
    )
    keluhan = tk.Text(form, width=45, height=3)
    keluhan.grid(row=2, column=1, padx=10, pady=5)

    def kirim():
        if not pasien.get() or not dokter.get():
            messagebox.showwarning(
                "Peringatan", "Pilih pasien dan dokter."
            )
            return

        isi = keluhan.get("1.0", "end").strip()
        if not isi:
            messagebox.showwarning(
                "Peringatan", "Keluhan belum diisi."
            )
            return

        db = koneksi()
        db.execute("""
            INSERT INTO konsultasi
            (tanggal,pasien,dokter,keluhan,balasan)
            VALUES(?,?,?,?,?)
        """, (
            datetime.now().strftime("%d-%m-%Y %H:%M"),
            pasien.get(),
            dokter.get(),
            isi,
            "Menunggu balasan dokter"
        ))
        db.commit()
        db.close()

        messagebox.showinfo("Berhasil", "Konsultasi berhasil dikirim.")
        halaman_konsultasi()

    tombol(form, "KIRIM KONSULTASI", kirim).grid(
        row=3, column=1, sticky="w", padx=10, pady=8
    )

    tk.Label(
        konten,
        text="RIWAYAT KONSULTASI",
        bg=BG, fg=HIJAU_TUA,
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(8, 0))

    tree = buat_tree(
        konten,
        ("ID", "Tanggal", "Pasien", "Dokter", "Keluhan", "Balasan"),
        tinggi=5
    )

    tree.column("Keluhan", width=190)
    tree.column("Balasan", width=190)

    for row in ambil_data("""
        SELECT id,tanggal,pasien,dokter,keluhan,balasan
        FROM konsultasi ORDER BY id DESC
    """):
        tree.insert("", "end", values=row)

    tk.Label(
        konten,
        text="Balasan Dokter / Petugas",
        bg=BG, fg=HIJAU_TUA,
        font=("Arial", 11, "bold")
    ).pack(anchor="w", pady=(5, 2))

    balasan = tk.Text(konten, height=3)
    balasan.pack(fill="x")

    def simpan_balasan():
        pilih = tree.selection()
        if not pilih:
            messagebox.showwarning(
                "Peringatan", "Pilih konsultasi terlebih dahulu."
            )
            return

        isi = balasan.get("1.0", "end").strip()
        if not isi:
            messagebox.showwarning(
                "Peringatan", "Balasan belum diisi."
            )
            return

        identitas = tree.item(pilih[0])["values"][0]

        db = koneksi()
        db.execute(
            "UPDATE konsultasi SET balasan=? WHERE id=?",
            (isi, identitas)
        )
        db.commit()
        db.close()

        messagebox.showinfo("Berhasil", "Balasan berhasil disimpan.")
        halaman_konsultasi()

    tombol(
        konten, "SIMPAN BALASAN DOKTER", simpan_balasan
    ).pack(anchor="w", pady=6)


# =====================================================
# DATA OBAT
# =====================================================

def halaman_obat():
    bersihkan()
    judul_halaman("Data Obat", "Kelola obat dan persediaan apotek.")

    form = tk.Frame(konten, bg=PUTIH, padx=18, pady=12)
    form.pack(fill="x")

    nama = tk.StringVar()
    harga = tk.StringVar()
    stok = tk.StringVar()

    input_form(form, "Nama Obat", nama)
    input_form(form, "Harga Obat (Rp)", harga)
    input_form(form, "Stok Obat", stok)

    def simpan():
        if not nama.get().strip():
            messagebox.showwarning("Peringatan", "Nama obat wajib diisi.")
            return

        try:
            h = int(harga.get())
            s = int(stok.get())
            if h < 0 or s < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Peringatan", "Harga dan stok harus angka positif."
            )
            return

        db = koneksi()
        db.execute(
            "INSERT INTO obat(nama,harga,stok) VALUES(?,?,?)",
            (nama.get().strip(), h, s)
        )
        db.commit()
        db.close()

        messagebox.showinfo("Berhasil", "Obat berhasil ditambahkan.")
        halaman_obat()

    tombol(form, "TAMBAH OBAT", simpan).pack(anchor="w", pady=8)

    tk.Label(
        konten,
        text="DAFTAR STOK OBAT",
        bg=BG, fg=HIJAU_TUA,
        font=("Arial", 12, "bold")
    ).pack(anchor="w", pady=(10, 0))

    tree = buat_tree(
        konten,
        ("ID", "Nama Obat", "Harga", "Stok")
    )

    for row in ambil_data("SELECT * FROM obat ORDER BY nama"):
        tree.insert("", "end", values=row)

    def hapus():
        pilih = tree.selection()
        if not pilih:
            messagebox.showwarning(
                "Peringatan", "Pilih obat terlebih dahulu."
            )
            return

        identitas = tree.item(pilih[0])["values"][0]

        if messagebox.askyesno("Konfirmasi", "Hapus obat ini?"):
            db = koneksi()
            db.execute("DELETE FROM obat WHERE id=?", (identitas,))
            db.commit()
            db.close()
            halaman_obat()

    tombol(konten, "HAPUS OBAT", hapus, MERAH).pack(anchor="w", pady=5)


# =====================================================
# KASIR DAN PEMBAYARAN
# =====================================================

def halaman_kasir():
    bersihkan()
    judul_halaman(
        "Kasir & Pembayaran",
        "Pilih pasien, masukkan obat ke keranjang, lalu lakukan pembayaran."
    )

    utama = tk.Frame(konten, bg=BG)
    utama.pack(fill="both", expand=True)

    kiri = tk.Frame(utama, bg=PUTIH, padx=14, pady=12)
    kiri.pack(side="left", fill="both", expand=True, padx=(0, 8))

    kanan = tk.Frame(utama, bg=PUTIH, padx=14, pady=12)
    kanan.pack(side="right", fill="both", expand=True, padx=(8, 0))

    tk.Label(
        kiri, text="INPUT PEMBELIAN",
        bg=PUTIH, fg=HIJAU_TUA,
        font=("Arial", 13, "bold")
    ).pack(anchor="w")

    pasien = tk.StringVar()
    obat = tk.StringVar()
    jumlah = tk.StringVar(value="1")
    uang = tk.StringVar()

    daftar_pasien = [
        x[0] for x in ambil_data("SELECT nama FROM pasien ORDER BY nama")
    ]

    daftar_obat = ambil_data(
        "SELECT id,nama,harga,stok FROM obat ORDER BY nama"
    )

    tk.Label(kiri, text="Nama Pasien", bg=PUTIH).pack(anchor="w", pady=(8, 2))
    ttk.Combobox(
        kiri, textvariable=pasien,
        values=daftar_pasien, state="readonly", width=35
    ).pack(anchor="w")

    tk.Label(kiri, text="Pilih Obat", bg=PUTIH).pack(anchor="w", pady=(8, 2))
    ttk.Combobox(
        kiri, textvariable=obat,
        values=[x[1] for x in daftar_obat],
        state="readonly", width=35
    ).pack(anchor="w")

    tk.Label(kiri, text="Jumlah", bg=PUTIH).pack(anchor="w", pady=(8, 2))
    tk.Entry(kiri, textvariable=jumlah, width=38).pack(anchor="w")

    keranjang = []

    tree = buat_tree(
        kiri,
        ("Obat", "Harga", "Jumlah", "Subtotal"),
        tinggi=6
    )

    label_total = tk.Label(
        kiri,
        text="TOTAL: Rp 0",
        bg=PUTIH,
        fg=HIJAU_TUA,
        font=("Arial", 14, "bold")
    )
    label_total.pack(anchor="w", pady=8)

    def hitung_total():
        return sum(x["subtotal"] for x in keranjang)

    def perbarui_keranjang():
        for item in tree.get_children():
            tree.delete(item)

        for item in keranjang:
            tree.insert("", "end", values=(
                item["nama"],
                "Rp {:,}".format(item["harga"]),
                item["jumlah"],
                "Rp {:,}".format(item["subtotal"])
            ))

        label_total.config(
            text="TOTAL: Rp {:,}".format(hitung_total())
        )

    def tambah():
        if not obat.get():
            messagebox.showwarning("Peringatan", "Pilih obat terlebih dahulu.")
            return

        try:
            banyak = int(jumlah.get())
            if banyak <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Peringatan", "Jumlah harus berupa angka positif."
            )
            return

        data = ambil_data(
            "SELECT id,nama,harga,stok FROM obat WHERE nama=?",
            (obat.get(),)
        )

        if not data:
            messagebox.showerror("Error", "Obat tidak ditemukan.")
            return

        identitas, nama_obat, harga_obat, stok_obat = data[0]

        jumlah_lama = sum(
            x["jumlah"] for x in keranjang
            if x["id"] == identitas
        )

        if banyak + jumlah_lama > stok_obat:
            messagebox.showwarning(
                "Stok Tidak Cukup",
                "Stok tersedia: {}".format(stok_obat)
            )
            return

        keranjang.append({
            "id": identitas,
            "nama": nama_obat,
            "harga": harga_obat,
            "jumlah": banyak,
            "subtotal": harga_obat * banyak
        })

        perbarui_keranjang()

    def hapus_item():
        pilih = tree.selection()
        if not pilih:
            messagebox.showwarning(
                "Peringatan", "Pilih item terlebih dahulu."
            )
            return

        indeks = tree.index(pilih[0])
        keranjang.pop(indeks)
        perbarui_keranjang()

    tombol(kiri, "TAMBAH KE KERANJANG", tambah).pack(anchor="w", pady=4)
    tombol(kiri, "HAPUS ITEM", hapus_item, MERAH).pack(anchor="w", pady=4)

    # PEMBAYARAN

    tk.Label(
        kanan,
        text="PEMBAYARAN",
        bg=PUTIH,
        fg=HIJAU_TUA,
        font=("Arial", 13, "bold")
    ).pack(anchor="w")

    tk.Label(
        kanan,
        text="Uang Dibayar (Rp)",
        bg=PUTIH
    ).pack(anchor="w", pady=(12, 3))

    tk.Entry(
        kanan, textvariable=uang, width=40
    ).pack(anchor="w")

    tk.Label(
        kanan,
        text="RESI PEMBAYARAN",
        bg=PUTIH,
        fg=HIJAU_TUA,
        font=("Arial", 11, "bold")
    ).pack(anchor="w", pady=(12, 5))

    resi = tk.Text(
        kanan,
        height=16,
        font=("Courier New", 9),
        wrap="word"
    )
    resi.pack(fill="both", expand=True)

    def proses_pembayaran():
        if not pasien.get():
            messagebox.showwarning("Peringatan", "Pilih pasien terlebih dahulu.")
            return

        if not keranjang:
            messagebox.showwarning("Peringatan", "Keranjang masih kosong.")
            return

        total = hitung_total()

        try:
            bayar = int(uang.get())
            if bayar < total:
                messagebox.showwarning(
                    "Pembayaran Kurang",
                    "Uang pembayaran belum mencukupi."
                )
                return
        except ValueError:
            messagebox.showwarning(
                "Peringatan", "Masukkan nominal pembayaran yang benar."
            )
            return

        kembali = bayar - total
        tanggal = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        rincian = ""
        for item in keranjang:
            rincian += "{} x {} = Rp {:,}\n".format(
                item["nama"],
                item["jumlah"],
                item["subtotal"]
            )

        db = koneksi()
        c = db.cursor()

        try:
            # CEK STOK TERBARU
            for item in keranjang:
                c.execute(
                    "SELECT stok FROM obat WHERE id=?",
                    (item["id"],)
                )
                hasil = c.fetchone()

                if hasil is None or hasil[0] < item["jumlah"]:
                    raise ValueError(
                        "Stok {} tidak mencukupi.".format(item["nama"])
                    )

            # SIMPAN TRANSAKSI
            c.execute("""
                INSERT INTO transaksi
                (tanggal,pasien,total,bayar,kembali,rincian)
                VALUES(?,?,?,?,?,?)
            """, (
                tanggal, pasien.get(), total,
                bayar, kembali, rincian
            ))

            nomor = c.lastrowid

            # KURANGI STOK
            for item in keranjang:
                c.execute(
                    "UPDATE obat SET stok=stok-? WHERE id=?",
                    (item["jumlah"], item["id"])
                )

            db.commit()

        except Exception as e:
            db.rollback()
            db.close()
            messagebox.showerror("Transaksi Gagal", str(e))
            return

        db.close()

        isi_resi = (
            "================================\n"
            "       KLINIK SEHAT & APOTEK\n"
            "================================\n"
            "No. Transaksi : {}\n"
            "Tanggal       : {}\n"
            "Pasien        : {}\n"
            "--------------------------------\n"
            "DETAIL PEMBELIAN\n"
            "--------------------------------\n"
            "{}"
            "--------------------------------\n"
            "Total         : Rp {:,}\n"
            "Bayar         : Rp {:,}\n"
            "Kembalian     : Rp {:,}\n"
            "================================\n"
            "          TERIMA KASIH\n"
            "================================\n"
        ).format(
            nomor, tanggal, pasien.get(),
            rincian, total, bayar, kembali
        )

        nama_file = os.path.join(
            FOLDER_RESI,
            "resi_{}.txt".format(nomor)
        )

        with open(nama_file, "w", encoding="utf-8") as file:
            file.write(isi_resi)

        resi.delete("1.0", "end")
        resi.insert("1.0", isi_resi)

        keranjang.clear()
        perbarui_keranjang()
        uang.set("")

        messagebox.showinfo(
            "Berhasil",
            "Pembayaran berhasil!\n"
            "Stok obat sudah berkurang.\n"
            "Resi sudah tersimpan."
        )

    tombol(
        kanan, "PROSES PEMBAYARAN", proses_pembayaran
    ).pack(fill="x", pady=8)


# =====================================================
# LAPORAN TRANSAKSI
# =====================================================

def halaman_laporan():
    bersihkan()
    judul_halaman(
        "Laporan Transaksi",
        "Riwayat pembayaran dan pendapatan klinik."
    )

    pendapatan = ambil_data(
        "SELECT COALESCE(SUM(total),0) FROM transaksi"
    )[0][0]

    tk.Label(
        konten,
        text="TOTAL PENDAPATAN: Rp {:,}".format(pendapatan),
        bg=HIJAU_TUA,
        fg=PUTIH,
        font=("Arial", 15, "bold"),
        padx=15,
        pady=14
    ).pack(fill="x", pady=8)

    tree = buat_tree(
        konten,
        ("ID", "Tanggal", "Pasien", "Total", "Bayar", "Kembali")
    )

    for row in ambil_data("""
        SELECT id,tanggal,pasien,total,bayar,kembali
        FROM transaksi ORDER BY id DESC
    """):
        tree.insert("", "end", values=row)

    def lihat_resi():
        pilih = tree.selection()

        if not pilih:
            messagebox.showwarning(
                "Peringatan", "Pilih transaksi terlebih dahulu."
            )
            return

        identitas = tree.item(pilih[0])["values"][0]

        nama_file = os.path.join(
            FOLDER_RESI,
            "resi_{}.txt".format(identitas)
        )

        if not os.path.exists(nama_file):
            messagebox.showerror(
                "Error", "File resi tidak ditemukan."
            )
            return

        jendela = tk.Toplevel(root)
        jendela.title("Resi Transaksi")
        jendela.geometry("450x500")

        teks = tk.Text(
            jendela,
            font=("Courier New", 10)
        )
        teks.pack(fill="both", expand=True, padx=10, pady=10)

        with open(nama_file, "r", encoding="utf-8") as file:
            teks.insert("1.0", file.read())

        teks.config(state="disabled")

        def buka_file():
            try:
                if sys.platform.startswith("win"):
                    os.startfile(nama_file)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", nama_file])
                else:
                    subprocess.Popen(["xdg-open", nama_file])
            except Exception as e:
                messagebox.showerror("Gagal membuka resi", str(e))

        tombol(
            jendela, "BUKA FILE RESI", buka_file
        ).pack(pady=8)

    tombol(
        konten, "LIHAT RESI", lihat_resi
    ).pack(anchor="w", pady=8)


# =====================================================
# SIDEBAR MENU
# =====================================================

tk.Label(
    sidebar,
    text="KLINIK SEHAT\n& APOTEK",
    bg=HIJAU_TUA,
    fg=PUTIH,
    font=("Arial", 19, "bold"),
    pady=28
).pack()

tk.Label(
    sidebar,
    text="SISTEM INFORMASI KLINIK",
    bg=HIJAU_TUA,
    fg="#C8E8DC",
    font=("Arial", 8, "bold")
).pack(pady=(0, 20))


def menu_sidebar(teks, fungsi):
    tk.Button(
        sidebar,
        text=teks,
        command=fungsi,
        bg=HIJAU_TUA,
        fg=PUTIH,
        activebackground=HIJAU,
        activeforeground=PUTIH,
        font=("Arial", 10),
        relief="flat",
        anchor="w",
        padx=20,
        pady=13,
        cursor="hand2"
    ).pack(fill="x", padx=8, pady=2)


menu_sidebar("Dashboard", halaman_dashboard)
menu_sidebar("Data Pasien", halaman_pasien)
menu_sidebar("Data Dokter", halaman_dokter)
menu_sidebar("Konsultasi Dokter", halaman_konsultasi)
menu_sidebar("Data Obat", halaman_obat)
menu_sidebar("Kasir / Pembayaran", halaman_kasir)
menu_sidebar("Laporan Transaksi", halaman_laporan)

tk.Label(
    sidebar,
    text="Klinik Sehat & Apotek\nVersi Baru",
    bg=HIJAU_TUA,
    fg="#C8E8DC",
    font=("Arial", 9),
    pady=20
).pack(side="bottom")


# =====================================================
# JALANKAN APLIKASI
# =====================================================

halaman_dashboard()

root.mainloop()
