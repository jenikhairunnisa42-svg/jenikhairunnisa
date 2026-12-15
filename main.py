
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re

# ==================================================
# 1. DATABASE
# ==================================================

DB = "spk_bansos.db"

conn = sqlite3.connect(DB)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS masyarakat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    umur INTEGER NOT NULL,
    pekerjaan TEXT NOT NULL,
    pendapatan INTEGER NOT NULL,
    perkawinan TEXT NOT NULL,
    rumah TEXT NOT NULL,
    pendidikan TEXT NOT NULL,
    disabilitas TEXT NOT NULL,
    aset TEXT NOT NULL,
    tanggungan INTEGER NOT NULL
)
""")

conn.commit()

# ==================================================
# 2. BOBOT SAW
# ==================================================

bobot = {
    "umur": 0.03,
    "pekerjaan": 0.15,
    "pendapatan": 0.20,
    "perkawinan": 0.05,
    "rumah": 0.15,
    "pendidikan": 0.08,
    "disabilitas": 0.12,
    "aset": 0.10,
    "tanggungan": 0.12
}

# Ambang simulasi, bukan standar resmi pemerintah
BATAS_LAYAK = 0.80

hasil_terakhir = []

# ==================================================
# 3. WINDOW UTAMA
# ==================================================

root = tk.Tk()
root.title("SPK BANSOS - Seleksi Penerima Bantuan")
root.geometry("1250x850")
root.minsize(1050, 700)
root.configure(bg="#F3F6FB")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#263445",
    rowheight=29,
    fieldbackground="white",
    font=("Arial", 9)
)

style.configure(
    "Treeview.Heading",
    background="#173B67",
    foreground="white",
    font=("Arial", 9, "bold"),
    padding=7
)

style.map(
    "Treeview",
    background=[("selected", "#D6E6F5")],
    foreground=[("selected", "#173B67")]
)

# ==================================================
# 4. HEADER
# ==================================================

header = tk.Frame(
    root,
    bg="#173B67",
    height=100
)

header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="SPK BANTUAN SOSIAL",
    font=("Arial", 23, "bold"),
    bg="#173B67",
    fg="white"
).pack(pady=(17, 3))

tk.Label(
    header,
    text="Sistem Pendukung Keputusan Metode SAW",
    font=("Arial", 11),
    bg="#173B67",
    fg="#DCE7F5"
).pack()

# ==================================================
# 5. FORM DATA
# ==================================================

form = tk.LabelFrame(
    root,
    text=" FORM DATA CALON PENERIMA ",
    font=("Arial", 11, "bold"),
    bg="white",
    fg="#173B67",
    padx=15,
    pady=10
)

form.pack(fill="x", padx=25, pady=12)

for i in range(4):
    form.columnconfigure(i, weight=1)

def buat_entry(label, row, col):

    tk.Label(
        form,
        text=label,
        bg="white",
        fg="#263445",
        font=("Arial", 9, "bold")
    ).grid(
        row=row,
        column=col,
        sticky="w",
        padx=8,
        pady=(4, 3)
    )

    widget = tk.Entry(
        form,
        font=("Arial", 10),
        width=25,
        relief="flat",
        highlightthickness=1,
        highlightbackground="#C9D2DF",
        highlightcolor="#173B67"
    )

    widget.grid(
        row=row + 1,
        column=col,
        sticky="ew",
        padx=8,
        pady=(2, 9),
        ipady=5
    )

    return widget

def buat_combo(label, row, col, pilihan):

    tk.Label(
        form,
        text=label,
        bg="white",
        fg="#263445",
        font=("Arial", 9, "bold")
    ).grid(
        row=row,
        column=col,
        sticky="w",
        padx=8,
        pady=(4, 3)
    )

    widget = ttk.Combobox(
        form,
        values=pilihan,
        state="readonly",
        width=23,
        font=("Arial", 10)
    )

    widget.grid(
        row=row + 1,
        column=col,
        sticky="ew",
        padx=8,
        pady=(2, 9),
        ipady=3
    )

    return widget

# BARIS PERTAMA

entry_nama = buat_entry(
    "Nama Lengkap", 0, 0
)

entry_umur = buat_entry(
    "Umur (tahun)", 0, 1
)

combo_pekerjaan = buat_combo(
    "Pekerjaan", 0, 2,
    [
        "Tidak bekerja",
        "Buruh harian",
        "Petani",
        "Pedagang kecil",
        "Wiraswasta",
        "PNS",
        "Karyawan tetap"
    ]
)

entry_pendapatan = buat_entry(
    "Pendapatan per bulan (Rp)", 0, 3
)

# BARIS KEDUA

combo_perkawinan = buat_combo(
    "Status Perkawinan", 2, 0,
    [
        "Janda/Duda",
        "Cerai",
        "Menikah",
        "Belum Menikah"
    ]
)

combo_rumah = buat_combo(
    "Kondisi Rumah", 2, 1,
    [
        "Tidak layak",
        "Kurang layak",
        "Sederhana",
        "Layak",
        "Sangat layak"
    ]
)

combo_pendidikan = buat_combo(
    "Pendidikan", 2, 2,
    [
        "Tidak sekolah",
        "SD",
        "SMP",
        "SMA",
        "Perguruan Tinggi"
    ]
)

combo_disabilitas = buat_combo(
    "Disabilitas", 2, 3,
    ["Ya", "Tidak"]
)

# BARIS KETIGA

combo_aset = buat_combo(
    "Kepemilikan Aset", 4, 0,
    [
        "Tidak ada",
        "Aset terbatas",
        "Aset memadai"
    ]
)

entry_tanggungan = buat_entry(
    "Jumlah Tanggungan", 4, 1
)

# ==================================================
# 6. TABEL DATA CALON PENERIMA
# ==================================================

judul_data = tk.Label(
    root,
    text="DATA CALON PENERIMA BANTUAN",
    bg="#F3F6FB",
    fg="#173B67",
    font=("Arial", 12, "bold")
)

judul_data.pack(
    anchor="w",
    padx=28,
    pady=(5, 7)
)

frame_data = tk.Frame(
    root,
    bg="white"
)

frame_data.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=3
)

kolom_data = (
    "ID",
    "Nama",
    "Umur",
    "Pekerjaan",
    "Pendapatan",
    "Perkawinan",
    "Rumah",
    "Pendidikan",
    "Disabilitas",
    "Aset",
    "Tanggungan"
)

tabel_data = ttk.Treeview(
    frame_data,
    columns=kolom_data,
    show="headings",
    height=5
)

lebar_data = [
    45, 130, 65, 110, 115, 110,
    110, 110, 85, 110, 90
]

for col, width in zip(kolom_data, lebar_data):

    tabel_data.heading(col, text=col)

    tabel_data.column(
        col,
        width=width,
        minwidth=65,
        anchor="center"
    )

scroll_y = ttk.Scrollbar(
    frame_data,
    orient="vertical",
    command=tabel_data.yview
)

scroll_x = ttk.Scrollbar(
    frame_data,
    orient="horizontal",
    command=tabel_data.xview
)

tabel_data.configure(
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)

tabel_data.pack(
    side="top",
    fill="both",
    expand=True
)

scroll_y.pack(
    side="right",
    fill="y"
)

scroll_x.pack(
    side="bottom",
    fill="x"
)

# ==================================================
# 7. TABEL HASIL PERANGKINGAN
# ==================================================

judul_hasil = tk.Label(
    root,
    text="HASIL PERANGKINGAN PENERIMA BANTUAN",
    bg="#F3F6FB",
    fg="#173B67",
    font=("Arial", 12, "bold")
)

judul_hasil.pack(
    anchor="w",
    padx=28,
    pady=(10, 5)
)

frame_hasil = tk.Frame(
    root,
    bg="white"
)

frame_hasil.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=3
)

kolom_hasil = (
    "Ranking",
    "Nama Penerima",
    "Nilai SAW",
    "Keterangan"
)

tabel_hasil = ttk.Treeview(
    frame_hasil,
    columns=kolom_hasil,
    show="headings",
    height=4
)

for col, width in zip(
    kolom_hasil,
    [150, 300, 200, 250]
):

    tabel_hasil.heading(
        col,
        text=col
    )

    tabel_hasil.column(
        col,
        width=width,
        anchor="center"
    )

tabel_hasil.tag_configure(
    "layak",
    foreground="#198754"
)

tabel_hasil.tag_configure(
    "belum",
    foreground="#C0392B"
)

scroll_hasil = ttk.Scrollbar(
    frame_hasil,
    orient="vertical",
    command=tabel_hasil.yview
)

tabel_hasil.configure(
    yscrollcommand=scroll_hasil.set
)

tabel_hasil.pack(
    side="left",
    fill="both",
    expand=True
)

scroll_hasil.pack(
    side="right",
    fill="y"
)

label_status = tk.Label(
    root,
    text="Belum ada perhitungan SAW.",
    bg="#F3F6FB",
    fg="#173B67",
    font=("Arial", 10, "bold")
)

label_status.pack(
    anchor="w",
    padx=28,
    pady=5
)

# ==================================================
# 8. FUNGSI TAMPIL DATA
# ==================================================

def tampil_data():

    for item in tabel_data.get_children():
        tabel_data.delete(item)

    cursor.execute(
        "SELECT * FROM masyarakat"
    )

    for row in cursor.fetchall():

        tabel_data.insert(
            "",
            "end",
            values=(
                row[0],
                row[1],
                row[2],
                row[3],
                "Rp " + format(row[4], ",").replace(",", "."),
                row[5],
                row[6],
                row[7],
                row[8],
                row[9],
                row[10]
            )
        )

# ==================================================
# 9. RESET FORM
# ==================================================

def reset_form():

    for widget in [
        entry_nama,
        entry_umur,
        entry_pendapatan,
        entry_tanggungan
    ]:

        widget.delete(0, tk.END)

    for widget in [
        combo_pekerjaan,
        combo_perkawinan,
        combo_rumah,
        combo_pendidikan,
        combo_disabilitas,
        combo_aset
    ]:

        widget.set("")

# ==================================================
# 10. KONVERSI NILAI KRITERIA
# ==================================================

def konversi_nilai(row):

    umur = row[2]
    pekerjaan = row[3]
    pendapatan = row[4]
    perkawinan = row[5]
    rumah = row[6]
    pendidikan = row[7]
    disabilitas = row[8]
    aset = row[9]
    tanggungan = row[10]

    nilai = {}

    # UMUR

    if umur <= 5 or umur >= 60:
        nilai["umur"] = 5
    elif umur <= 17:
        nilai["umur"] = 3
    else:
        nilai["umur"] = 1

    # PEKERJAAN

    nilai["pekerjaan"] = {
        "Tidak bekerja": 5,
        "Buruh harian": 4,
        "Petani": 4,
        "Pedagang kecil": 3,
        "Wiraswasta": 2,
        "PNS": 1,
        "Karyawan tetap": 1
    }[pekerjaan]

    # PENDAPATAN

    if pendapatan < 1000000:
        nilai["pendapatan"] = 5
    elif pendapatan < 2000000:
        nilai["pendapatan"] = 4
    elif pendapatan < 3000000:
        nilai["pendapatan"] = 3
    elif pendapatan < 5000000:
        nilai["pendapatan"] = 2
    else:
        nilai["pendapatan"] = 1

    # STATUS PERKAWINAN

    nilai["perkawinan"] = {
        "Janda/Duda": 5,
        "Cerai": 4,
        "Menikah": 3,
        "Belum Menikah": 2
    }[perkawinan]

    # KONDISI RUMAH

    nilai["rumah"] = {
        "Tidak layak": 5,
        "Kurang layak": 4,
        "Sederhana": 3,
        "Layak": 2,
        "Sangat layak": 1
    }[rumah]

    # PENDIDIKAN

    nilai["pendidikan"] = {
        "Tidak sekolah": 5,
        "SD": 4,
        "SMP": 3,
        "SMA": 2,
        "Perguruan Tinggi": 1
    }[pendidikan]

    # DISABILITAS

    nilai["disabilitas"] = (
        5 if disabilitas == "Ya" else 1
    )

    # ASET

    nilai["aset"] = {
        "Tidak ada": 5,
        "Aset terbatas": 3,
        "Aset memadai": 1
    }[aset]

    # JUMLAH TANGGUNGAN

    if tanggungan >= 5:
        nilai["tanggungan"] = 5
    elif tanggungan >= 4:
        nilai["tanggungan"] = 4
    elif tanggungan >= 2:
        nilai["tanggungan"] = 3
    elif tanggungan == 1:
        nilai["tanggungan"] = 2
    else:
        nilai["tanggungan"] = 1

    return nilai

# ==================================================
# 11. PROSES PERHITUNGAN SAW
# ==================================================

def proses_saw(tampilkan_pesan=True):

    global hasil_terakhir

    cursor.execute(
        "SELECT * FROM masyarakat"
    )

    data = cursor.fetchall()

    if not data:

        if tampilkan_pesan:
            messagebox.showwarning(
                "Peringatan",
                "Masukkan data terlebih dahulu!"
            )

        return

    hasil = []

    for row in data:

        nilai = konversi_nilai(row)

        skor = sum(
            (nilai[k] / 5) * bobot[k]
            for k in bobot
        )

        status = (
            "LAYAK"
            if skor >= BATAS_LAYAK
            else "BELUM LAYAK"
        )

        hasil.append({
            "id": row[0],
            "nama": row[1],
            "skor": skor,
            "status": status
        })

    # URUTKAN NILAI TERTINGGI

    hasil.sort(
        key=lambda x: x["skor"],
        reverse=True
    )

    hasil_terakhir = hasil

    # KOSONGKAN TABEL LAMA

    for item in tabel_hasil.get_children():
        tabel_hasil.delete(item)

    # MASUKKAN HASIL BARU

    for nomor, item in enumerate(
        hasil,
        start=1
    ):

        tag = (
            "layak"
            if item["status"] == "LAYAK"
            else "belum"
        )

        tabel_hasil.insert(
            "",
            "end",
            values=(
                nomor,
                item["nama"],
                f"{item['skor']:.4f}",
                item["status"]
            ),
            tags=(tag,)
        )

    jumlah_layak = sum(
        1 for x in hasil
        if x["status"] == "LAYAK"
    )

    jumlah_belum = len(hasil) - jumlah_layak

    label_status.config(
        text=(
            f"Total: {len(hasil)} orang  |  "
            f"Layak: {jumlah_layak} orang  |  "
            f"Belum layak: {jumlah_belum} orang"
        )
    )

    if tampilkan_pesan:

        messagebox.showinfo(
            "Perhitungan Selesai",
            "Perhitungan SAW berhasil dilakukan!"
        )

# ==================================================
# 12. SIMPAN DATA DAN LANGSUNG KELUARKAN HASIL
# ==================================================

def simpan_data():

    try:

        nama = entry_nama.get().strip()

        if not nama:
            raise ValueError(
                "Nama lengkap harus diisi!"
            )

        umur = int(entry_umur.get())

        pendapatan_text = re.sub(
            r"[^0-9]",
            "",
            entry_pendapatan.get()
        )

        pendapatan = int(pendapatan_text)

        tanggungan = int(
            entry_tanggungan.get()
        )

        if not 0 <= umur <= 120:
            raise ValueError(
                "Umur harus antara 0 sampai 120 tahun!"
            )

        if pendapatan < 0 or tanggungan < 0:
            raise ValueError(
                "Angka tidak boleh negatif!"
            )

        pilihan = [
            combo_pekerjaan.get(),
            combo_perkawinan.get(),
            combo_rumah.get(),
            combo_pendidikan.get(),
            combo_disabilitas.get(),
            combo_aset.get()
        ]

        if not all(pilihan):
            raise ValueError(
                "Semua kriteria harus dipilih!"
            )

        cursor.execute("""
            INSERT INTO masyarakat (
                nama,
                umur,
                pekerjaan,
                pendapatan,
                perkawinan,
                rumah,
                pendidikan,
                disabilitas,
                aset,
                tanggungan
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            nama,
            umur,
            combo_pekerjaan.get(),
            pendapatan,
            combo_perkawinan.get(),
            combo_rumah.get(),
            combo_pendidikan.get(),
            combo_disabilitas.get(),
            combo_aset.get(),
            tanggungan
        ))

        id_baru = cursor.lastrowid

        conn.commit()

        # LANGSUNG HITUNG SAW

        proses_saw(False)

        # CARI HASIL DATA YANG BARU DISIMPAN

        hasil_baru = next(
            x for x in hasil_terakhir
            if x["id"] == id_baru
        )

        skor = hasil_baru["skor"]
        status = hasil_baru["status"]

        tampil_data()
        reset_form()

        # TAMPILKAN HASIL SELEKSI

        if status == "LAYAK":

            messagebox.showinfo(
                "HASIL SELEKSI BANSOS",

                f"Nama: {nama}\n\n"
                f"Nilai SAW: {skor:.4f}\n\n"
                "KEPUTUSAN:\n"
                "LAYAK MENERIMA BANTUAN SOSIAL"
            )

        else:

            messagebox.showwarning(
                "HASIL SELEKSI BANSOS",

                f"Nama: {nama}\n\n"
                f"Nilai SAW: {skor:.4f}\n\n"
                "KEPUTUSAN:\n"
                "BELUM LAYAK MENERIMA BANTUAN SOSIAL"
            )

    except ValueError as e:

        messagebox.showerror(
            "Kesalahan",
            str(e)
        )

# ==================================================
# 13. HAPUS DATA
# ==================================================

def hapus_data():

    pilihan = tabel_data.selection()

    if not pilihan:

        messagebox.showwarning(
            "Peringatan",
            "Pilih data yang ingin dihapus!"
        )

        return

    konfirmasi = messagebox.askyesno(
        "Konfirmasi",
        "Apakah kamu yakin ingin menghapus data?"
    )

    if not konfirmasi:
        return

    for item in pilihan:

        data = tabel_data.item(item)["values"]

        cursor.execute(
            "DELETE FROM masyarakat WHERE id=?",
            (data[0],)
        )

    conn.commit()

    tampil_data()

    # PERBARUI HASIL PERANGKINGAN

    if hasil_terakhir:
        proses_saw(False)

    messagebox.showinfo(
        "Berhasil",
        "Data berhasil dihapus!"
    )

# ==================================================
# 14. DATA PENERIMA YANG LAYAK
# ==================================================

def buka_data_penerima():

    if not hasil_terakhir:

        messagebox.showwarning(
            "Peringatan",
            "Silakan proses SAW terlebih dahulu!"
        )

        return

    window = tk.Toplevel(root)

    window.title(
        "Data Penerima Bantuan Sosial"
    )

    window.geometry("850x500")
    window.configure(bg="#F3F6FB")

    tk.Label(
        window,
        text="DATA PENERIMA BANTUAN SOSIAL",
        font=("Arial", 17, "bold"),
        bg="#173B67",
        fg="white",
        pady=17
    ).pack(fill="x")

    data_layak = [
        x for x in hasil_terakhir
        if x["status"] == "LAYAK"
    ]

    tk.Label(
        window,
        text=(
            f"Jumlah calon penerima layak: "
            f"{len(data_layak)} orang"
        ),
        font=("Arial", 11, "bold"),
        bg="#F3F6FB",
        fg="#198754"
    ).pack(
        anchor="w",
        padx=20,
        pady=15
    )

    tabel = ttk.Treeview(
        window,
        columns=(
            "No",
            "Nama",
            "Nilai SAW",
            "Keputusan"
        ),
        show="headings"
    )

    for col in (
        "No",
        "Nama",
        "Nilai SAW",
        "Keputusan"
    ):

        tabel.heading(
            col,
            text=col
        )

        tabel.column(
            col,
            width=180,
            anchor="center"
        )

    tabel.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    for nomor, item in enumerate(
        data_layak,
        start=1
    ):

        tabel.insert(
            "",
            "end",
            values=(
                nomor,
                item["nama"],
                f"{item['skor']:.4f}",
                "LAYAK MENERIMA"
            )
        )

    if not data_layak:

        tk.Label(
            window,
            text=(
                "Belum ada calon penerima "
                "yang memenuhi batas kelayakan."
            ),
            bg="#F3F6FB",
            fg="#C0392B",
            font=("Arial", 10)
        ).pack(pady=8)

# ==================================================
# 15. TOMBOL AKSI
# ==================================================

frame_aksi = tk.Frame(
    form,
    bg="white"
)

frame_aksi.grid(
    row=6,
    column=0,
    columnspan=4,
    sticky="w",
    padx=5,
    pady=5
)

tk.Button(
    frame_aksi,
    text="SIMPAN DATA",
    command=simpan_data,
    bg="#198754",
    fg="white",
    font=("Arial", 9, "bold"),
    width=16,
    pady=8,
    relief="flat"
).pack(
    side="left",
    padx=5
)

tk.Button(
    frame_aksi,
    text="RESET",
    command=reset_form,
    bg="#64748B",
    fg="white",
    font=("Arial", 9, "bold"),
    width=13,
    pady=8,
    relief="flat"
).pack(
    side="left",
    padx=5
)

tk.Button(
    frame_aksi,
    text="HAPUS DATA",
    command=hapus_data,
    bg="#C94C4C",
    fg="white",
    font=("Arial", 9, "bold"),
    width=15,
    pady=8,
    relief="flat"
).pack(
    side="left",
    padx=5
)

# ==================================================
# 16. TOMBOL PROSES SAW
# ==================================================

tk.Button(
    root,
    text="PROSES PERHITUNGAN SAW",
    command=proses_saw,
    bg="#173B67",
    fg="white",
    activebackground="#24558A",
    activeforeground="white",
    font=("Arial", 12, "bold"),
    pady=11,
    relief="flat"
).pack(
    fill="x",
    padx=25,
    pady=8
)

# ==================================================
# 17. TOMBOL DATA PENERIMA
# ==================================================

tk.Button(
    root,
    text="LIHAT DATA PENERIMA BANSOS",
    command=buka_data_penerima,
    bg="#198754",
    fg="white",
    font=("Arial", 10, "bold"),
    pady=9,
    relief="flat"
).pack(
    fill="x",
    padx=25,
    pady=(0, 10)
)

# ==================================================
# 18. JALANKAN APLIKASI
# ==================================================

tampil_data()

root.mainloop()

conn.close()