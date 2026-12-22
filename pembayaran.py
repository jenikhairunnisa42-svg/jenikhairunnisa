import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

# ==========================================
# PENGATURAN
# ==========================================

BG = "#f1f3f6"
WHITE = "#ffffff"
DARK = "#263445"
BLUE = "#2878d0"
GREEN = "#16865b"
RED = "#d9534f"

total_transaksi = 17248


def rupiah(angka):
    return f"{angka:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")


def angka(nilai):
    try:
        return float(nilai.replace(".", "").replace(",", "."))
    except:
        return 0


# ==========================================
# WINDOW
# ==========================================

root = tk.Tk()
root.title("Pembayaran")
root.geometry("1050x680")
root.configure(bg=BG)
root.resizable(False, False)

# ==========================================
# STYLE
# ==========================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TCombobox",
    padding=7,
    font=("Arial", 11)
)

# ==========================================
# FRAME UTAMA
# ==========================================

main = tk.Frame(
    root,
    bg=WHITE,
    highlightbackground="#d5dce5",
    highlightthickness=1
)
main.place(x=35, y=25, width=980, height=620)

header = tk.Frame(main, bg=WHITE)
header.pack(fill="x", padx=25, pady=15)

tk.Label(
    header,
    text="◉  PEMBAYARAN",
    font=("Arial", 14, "bold"),
    bg=WHITE,
    fg=DARK
).pack(side="left")

# ==========================================
# INPUT TOTAL
# ==========================================

tk.Label(
    main,
    text="Total :",
    font=("Arial", 20, "bold"),
    bg=WHITE,
    fg=DARK
).place(x=55, y=85)

total_var = tk.StringVar(value=rupiah(total_transaksi))

total_entry = tk.Entry(
    main,
    textvariable=total_var,
    font=("Arial", 35, "bold"),
    justify="right",
    bd=1,
    relief="solid",
    bg="#f9fafc"
)
total_entry.place(x=220, y=75, width=700, height=75)


# ==========================================
# FUNGSI MEMBUAT INPUT
# ==========================================

def buat_input(parent, label, x, y, width=230):
    tk.Label(
        parent,
        text=label,
        font=("Arial", 12),
        bg=WHITE,
        fg=DARK
    ).place(x=x, y=y)

    var = tk.StringVar(value="0,00")

    entry = tk.Entry(
        parent,
        textvariable=var,
        font=("Arial", 12),
        justify="right",
        bd=1,
        relief="solid"
    )
    entry.place(x=x+110, y=y-5, width=width, height=34)

    return var, entry


# ==========================================
# INPUT PEMBAYARAN
# ==========================================

tunai_var, tunai_entry = buat_input(
    main, "Tunai :", 90, 190
)

kredit_var, kredit_entry = buat_input(
    main, "Kredit :", 90, 245
)

debit_var, debit_entry = buat_input(
    main, "Kartu Debit :", 45, 300, 210
)

kartu_var, kartu_entry = buat_input(
    main, "Kartu Kredit :", 40, 355, 215
)

deposit_var, deposit_entry = buat_input(
    main, "Deposit :", 570, 190
)

# ==========================================
# PILIHAN BANK
# ==========================================

tk.Label(
    main,
    text="Bank :",
    font=("Arial", 12),
    bg=WHITE
).place(x=570, y=300)

bank_debit = ttk.Combobox(
    main,
    values=["BCA", "BRI", "BNI", "Mandiri", "BSI"],
    state="readonly",
    font=("Arial", 11)
)
bank_debit.place(x=635, y=295, width=130, height=35)
bank_debit.set("BCA")

bank_kredit = ttk.Combobox(
    main,
    values=["BCA", "BRI", "BNI", "Mandiri", "BSI"],
    state="readonly",
    font=("Arial", 11)
)
bank_kredit.place(x=635, y=350, width=130, height=35)
bank_kredit.set("BCA")

# ==========================================
# TOTAL BAYAR DAN KEMBALIAN
# ==========================================

tk.Label(
    main,
    text="TOTAL BAYAR :",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).place(x=50, y=420)

bayar_var = tk.StringVar(value="0,00")

bayar_label = tk.Label(
    main,
    textvariable=bayar_var,
    font=("Arial", 25, "bold"),
    bg="#e7edf5",
    fg=DARK,
    anchor="e",
    padx=10
)
bayar_label.place(x=220, y=405, width=700, height=55)

tk.Label(
    main,
    text="KEMBALI :",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).place(x=85, y=495)

kembali_var = tk.StringVar(value="0,00")

kembali_label = tk.Label(
    main,
    textvariable=kembali_var,
    font=("Arial", 25, "bold"),
    bg="#e7edf5",
    fg=GREEN,
    anchor="e",
    padx=10
)
kembali_label.place(x=220, y=475, width=700, height=55)


# ==========================================
# PERHITUNGAN OTOMATIS
# ==========================================

def hitung(event=None):
    total = angka(total_var.get())

    tunai = angka(tunai_var.get())
    kredit = angka(kredit_var.get())
    debit = angka(debit_var.get())
    kartu = angka(kartu_var.get())
    deposit = angka(deposit_var.get())

    jumlah = tunai + kredit + debit + kartu + deposit

    kembali = jumlah - total

    bayar_var.set(rupiah(jumlah))
    kembali_var.set(rupiah(max(0, kembali)))

    if kembali < 0:
        kembali_label.config(fg=RED)
    else:
        kembali_label.config(fg=GREEN)


semua_input = [
    tunai_entry,
    kredit_entry,
    debit_entry,
    kartu_entry,
    deposit_entry,
    total_entry
]

for entry in semua_input:
    entry.bind("<KeyRelease>", hitung)


# ==========================================
# VALIDASI PEMBAYARAN
# ==========================================

def validasi():
    total = angka(total_var.get())

    jumlah = (
        angka(tunai_var.get()) +
        angka(kredit_var.get()) +
        angka(debit_var.get()) +
        angka(kartu_var.get()) +
        angka(deposit_var.get())
    )

    if total <= 0:
        messagebox.showerror(
            "Kesalahan", "Total pembayaran tidak valid!"
        )
        return False

    if jumlah < total:
        messagebox.showwarning(
            "Pembayaran Kurang",
            "Jumlah pembayaran belum mencukupi!"
        )
        return False

    return True


# ==========================================
# SIMPAN TRANSAKSI
# ==========================================

def simpan():
    if not validasi():
        return

    total = angka(total_var.get())

    pembayaran = (
        angka(tunai_var.get()) +
        angka(kredit_var.get()) +
        angka(debit_var.get()) +
        angka(kartu_var.get()) +
        angka(deposit_var.get())
    )

    kembali = pembayaran - total

    file_baru = not os.path.exists("transaksi.csv")

    with open(
        "transaksi.csv",
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if file_baru:
            writer.writerow([
                "Tanggal",
                "Total",
                "Tunai",
                "Kredit",
                "Debit",
                "Kartu Kredit",
                "Deposit",
                "Total Bayar",
                "Kembalian"
            ])

        writer.writerow([
            datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            total,
            angka(tunai_var.get()),
            angka(kredit_var.get()),
            angka(debit_var.get()),
            angka(kartu_var.get()),
            angka(deposit_var.get()),
            pembayaran,
            kembali
        ])

    messagebox.showinfo(
        "Berhasil",
        "Transaksi berhasil disimpan!"
    )


# ==========================================
# SIMPAN DAN CETAK
# ==========================================

def simpan_cetak():
    if not validasi():
        return

    simpan()

    total = angka(total_var.get())

    pembayaran = (
        angka(tunai_var.get()) +
        angka(kredit_var.get()) +
        angka(debit_var.get()) +
        angka(kartu_var.get()) +
        angka(deposit_var.get())
    )

    kembali = pembayaran - total

    os.makedirs("resi", exist_ok=True)

    nama_file = datetime.now().strftime(
        "resi/Resi_%Y%m%d_%H%M%S.txt"
    )

    with open(nama_file, "w", encoding="utf-8") as file:
        file.write("================================\n")
        file.write("          STRUK PEMBAYARAN       \n")
        file.write("================================\n")
        file.write(
            "Tanggal : " +
            datetime.now().strftime("%d-%m-%Y %H:%M:%S") +
            "\n"
        )
        file.write("--------------------------------\n")
        file.write("Total       : Rp " + rupiah(total) + "\n")
        file.write("Tunai       : Rp " + rupiah(angka(tunai_var.get())) + "\n")
        file.write("Kredit      : Rp " + rupiah(angka(kredit_var.get())) + "\n")
        file.write("Kartu Debit : Rp " + rupiah(angka(debit_var.get())) + "\n")
        file.write("Kartu Kredit: Rp " + rupiah(angka(kartu_var.get())) + "\n")
        file.write("Deposit     : Rp " + rupiah(angka(deposit_var.get())) + "\n")
        file.write("--------------------------------\n")
        file.write("Total Bayar : Rp " + rupiah(pembayaran) + "\n")
        file.write("Kembalian   : Rp " + rupiah(kembali) + "\n")
        file.write("================================\n")
        file.write("          TERIMA KASIH           \n")

    messagebox.showinfo(
        "Resi Berhasil",
        "Transaksi dan resi berhasil disimpan!\n\n" + nama_file
    )

    try:
        os.startfile(os.path.abspath(nama_file), "print")
    except:
        try:
            os.startfile(os.path.abspath("resi"))
        except:
            pass


# ==========================================
# BATAL
# ==========================================

def batal():
    if messagebox.askyesno(
        "Konfirmasi",
        "Batalkan pembayaran?"
    ):
        root.destroy()


# ==========================================
# TOMBOL
# ==========================================

btn_frame = tk.Frame(main, bg=WHITE)
btn_frame.place(x=220, y=555, width=700, height=45)

tk.Button(
    btn_frame,
    text="▣  SIMPAN + CETAK",
    font=("Arial", 11, "bold"),
    bg=BLUE,
    fg=WHITE,
    activebackground="#155ba5",
    relief="flat",
    command=simpan_cetak,
    cursor="hand2"
).pack(side="left", padx=5, ipadx=12, ipady=9)

tk.Button(
    btn_frame,
    text="▣  SIMPAN",
    font=("Arial", 11, "bold"),
    bg=GREEN,
    fg=WHITE,
    activebackground="#116b49",
    relief="flat",
    command=simpan,
    cursor="hand2"
).pack(side="left", padx=10, ipadx=20, ipady=9)

tk.Button(
    btn_frame,
    text="↶  BATAL",
    font=("Arial", 11, "bold"),
    bg=RED,
    fg=WHITE,
    activebackground="#b83c38",
    relief="flat",
    command=batal,
    cursor="hand2"
).pack(side="right", padx=5, ipadx=20, ipady=9)


# ==========================================
# KEYBOARD
# ==========================================

root.bind("<Return>", lambda e: hitung())
root.bind("<Escape>", lambda e: batal())

hitung()

root.mainloop()