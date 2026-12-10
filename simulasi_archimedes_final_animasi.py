import tkinter as tk
from tkinter import ttk, messagebox
import math

TOLERANSI = 0.003
MASSA = 60
VOLUME = 57.7268
G = 10
GRAM_PER_SENDOK = 5
NILAI_AWAL = [3.5, 8, 0, 2.5, 6]


def hitung(r, h1, garam):
    massa = MASSA
    volume_telur = VOLUME
    g = G
    # Semua perhitungan gaya menggunakan satuan SI.
    if not all(math.isfinite(n) for n in [r, h1, garam]):
        raise ValueError('Masukkan angka yang valid.')
    if min(r, h1) <= 0 or garam < 0:
        raise ValueError('Parameter harus positif dan garam tidak negatif.')

    luas = math.pi * r**2
    volume = volume_telur / 1000000
    h2 = h1 + volume_telur / luas
    volume_air = math.pi * r**2 * h1 / 1000000
    massa_kg = massa / 1000
    massa_garam = garam * GRAM_PER_SENDOK / 1000
    if massa_garam > 250 * volume_air:
        raise ValueError('Massa garam maksimal 25% massa air pada model ini.')

    rho_cairan = 1000 + massa_garam / volume_air
    berat = massa_kg * g
    apung_penuh = rho_cairan * g * volume
    resultan = apung_penuh - berat

    if abs(resultan) < 1e-10:
        kondisi = 'Melayang'
    elif resultan < 0:
        kondisi = 'Tenggelam'
    else:
        kondisi = 'Terapung'

    volume_tercelup = volume
    if kondisi == 'Terapung':
        volume_tercelup = massa_kg / rho_cairan
    apung_akhir = rho_cairan * g * volume_tercelup
    normal = max(0, berat - apung_akhir) if kondisi == 'Tenggelam' else 0
    tinggi_akhir = h1 + volume_tercelup * 1000000 / luas
    persen = volume_tercelup / volume * 100
    visual = kondisi
    if kondisi != 'Melayang' and abs(resultan) <= TOLERANSI:
        visual = 'Hampir melayang'

    return {'h2': h2, 'tinggi_akhir': tinggi_akhir, 'volume': volume, 'volume_air': volume_air, 'delta_h': h2-h1,
            'rho': rho_cairan, 'berat': berat, 'penuh': apung_penuh,
            'resultan': resultan, 'tercelup': volume_tercelup, 'akhir': apung_akhir,
            'normal': normal, 'persen': persen, 'kondisi': kondisi, 'visual': visual}


# Antarmuka dan animasi

def terapkan():
    global hasil, parameter
    try:
        angka = [float(kotak.get().replace(',', '.')) for kotak in input_data]
        data = []
        for garam in angka[2:]:
            data.append(hitung(angka[0], angka[1], garam))
    except (ValueError, OverflowError, ZeroDivisionError) as e:
        messagebox.showerror('Input salah', str(e))
        return
    parameter = angka
    hasil = data
    for item in tabel.get_children():
        tabel.delete(item)
    for nama, kunci in baris_tabel:
        nilai = []
        for q in hasil:
            nilai.append(q[kunci] if isinstance(q[kunci], str) else f'{q[kunci]:.4f}')
        tabel.insert('', 'end', text=nama, values=nilai)
    gambar_grafik()
    ulangi()


def ulangi():
    posisi[:] = [0, 0, 0]


def reset():
    for kotak, nilai in zip(input_data, NILAI_AWAL):
        kotak.delete(0, 'end')
        kotak.insert(0, str(nilai))
    terapkan()
    ulangi()


def animasi():
    kanvas.delete('all')
    lebar = kanvas.winfo_width() / 3
    tinggi = kanvas.winfo_height()
    if hasil and lebar > 50 and tinggi > 190:
        for i in range(3):
            gambar_gelas(i, lebar, tinggi)
    root.after(30, animasi)


def gambar_gelas(i, lebar, tinggi):
    q = hasil[i]
    x = lebar * (i + 0.5)
    dasar = tinggi - 30
    bibir = 115
    sisi = min(75, lebar * 0.35)
    ry = min(25, (dasar - bibir) / 8)
    rx = ry * 0.72
    skala_air = (dasar - bibir) * 0.85 / q['h2']
    permukaan_awal = dasar - parameter[1] * skala_air
    kenaikan = (q['h2'] - parameter[1]) * skala_air

    # Telur mulai di atas bibir gelas, lalu masuk ke air.
    mulai = bibir - ry - 5
    air_penuh = permukaan_awal - kenaikan
    tengah = (air_penuh + dasar) / 2
    masuk = min(dasar - ry, max(air_penuh + ry, tengah))
    fraksi_akhir = 1
    tujuan = masuk
    if q['visual'] == 'Tenggelam':
        tujuan = dasar - ry
    elif q['visual'] == 'Terapung':
        fraksi_akhir = q['persen'] / 100
        tujuan = permukaan_awal - kenaikan * fraksi_akhir + ry * (2 * fraksi_akhir - 1)

    # Jeda awal, pencelupan, kemudian gerak menuju posisi akhir.
    langkah = posisi[i]
    if langkah < 15:
        y = mulai
        fraksi = 0
    elif langkah < 65:
        t = (langkah - 15) / 50
        t = t * t * (3 - 2 * t)
        y = mulai + (masuk - mulai) * t
        fraksi = max(0, min(1, (y + ry - permukaan_awal) / max(1, 2 * ry - kenaikan)))
    else:
        t = min(1, (langkah - 65) / 65)
        t = t * t * (3 - 2 * t)
        y = masuk + (tujuan - masuk) * t
        fraksi = 1 + (fraksi_akhir - 1) * t
    air = permukaan_awal - kenaikan * fraksi
    posisi[i] = min(130, langkah + 1)

    kanvas.create_rectangle(x-sisi, bibir, x+sisi, dasar, fill='#f7fcff', outline='')
    for j in range(16):
        t = j / 15
        warna = '#%02x%02x%02x' % (int(185-100*t), int(232-80*t), int(248-50*t))
        kanvas.create_rectangle(x-sisi, air+(dasar-air)*j/16, x+sisi,
                                air+(dasar-air)*(j+1)/16+1, fill=warna, outline='')
    for j in range(16):
        t = j / 16
        a = 1 - 0.85*t
        warna = '#%02x%02x%02x' % (int(155+100*t), int(105+130*t), int(70+130*t))
        kanvas.create_oval(x-rx*a-rx*t*.2, y-ry*a-ry*t*.2,
                           x+rx*a-rx*t*.2, y+ry*a-ry*t*.2, fill=warna, outline='')
    kanvas.create_line(x-sisi, air, x+sisi, air, fill='#288bb4', width=2)
    kanvas.create_line(x-sisi, bibir, x-sisi, dasar, x+sisi, dasar,
                       x+sisi, bibir, fill='#527c90', width=3)
    kanvas.create_oval(x-sisi, bibir-4, x+sisi, bibir+4, outline='#527c90', width=2)
    kanvas.create_line(x-sisi+5, bibir+8, x-sisi+5, dasar-8, fill='white', width=3)

    fa = q['penuh'] * fraksi
    skala = 35 / max(max(a['berat'], a['penuh']) for a in hasil)
    if fa > 0:
        kanvas.create_line(x-8, y, x-8, y-fa*skala, arrow='last', fill='green', width=2)
    kanvas.create_line(x+8, y, x+8, y+q['berat']*skala, arrow='last', fill='red', width=2)
    if fa > 0:
        kanvas.create_text(x-23, y-fa*skala, text='Fa', fill='green')
    kanvas.create_text(x+23, y+q['berat']*skala, text='W', fill='red')
    if langkah >= 130 and q['visual'] == 'Tenggelam' and q['normal'] > 0:
        kanvas.create_line(x-35, dasar, x-35, dasar-q['normal']*skala,
                           arrow='last', fill='purple', width=2)
        kanvas.create_text(x-45, dasar-10, text='N', fill='purple')
    kanvas.create_text(x, 15, text=f'Gelas {"ABC"[i]} | {parameter[2+i]:g} sdt', font=('Arial', 11, 'bold'))
    kanvas.create_text(x, 34, text='Siap dicelupkan' if langkah < 15 else 'Dicelupkan' if langkah < 65 else q['visual'])
    kanvas.create_text(x, 51, text=f"ρ = {q['rho']:.2f} kg/m³")
    kanvas.create_text(x, tinggi-12, text=f'Fa (animasi) = {fa:.4f} N')


def gambar_grafik(event=None):
    grafik.delete('all')
    lebar = grafik.winfo_width()
    if lebar < 100 or not hasil:
        return
    maksimum = max(max(q['penuh'], q['berat']) for q in hasil) * 1.25
    dasar = 125
    grafik.create_text(lebar/2, 12, text='Gaya apung penuh dan gaya berat (N)')
    grafik.create_line(45, 30, 45, dasar, lebar-15, dasar)
    for j in range(5):
        gaya = maksimum * j / 4
        y = dasar - gaya / maksimum * 90
        grafik.create_line(45, y, lebar-15, y, fill='#dddddd')
        grafik.create_text(23, y, text=f'{gaya:.2f}')
    for i, q in enumerate(hasil):
        x = 45 + (lebar-60)*(i+0.5)/3
        b = min(28, (lebar-60)/15)
        for dx, gaya, warna in [(-b, q['penuh'], 'green'), (0, q['berat'], 'red')]:
            y = dasar - gaya / maksimum * 90
            grafik.create_rectangle(x+dx, y, x+dx+b, dasar, fill=warna, outline='')
            grafik.create_text(x+dx+b/2, y-8, text=f'{gaya:.3f}', font=('Arial', 8))
        grafik.create_text(x, 137, text='Gelas '+ 'ABC'[i])
    grafik.create_text(lebar/2-75, 155, text='■ Gaya apung penuh', fill='green')
    grafik.create_text(lebar/2+85, 155, text='■ Gaya berat', fill='red')


def rumus():
    r, h1 = parameter[:2]
    q = hasil[0]
    teks = f'''m = {MASSA} g = {MASSA/1000} kg
V = {VOLUME} cm³ = {q['volume']:.10f} m³
Δh = V / (πr²) = {VOLUME} / (π × {r:g}²) = {q['delta_h']:.4f} cm
h2 = h1 + Δh = {h1:g} + {q['delta_h']:.4f} = {q['h2']:.4f} cm
W = mg = {MASSA/1000:g} × {G} = {q['berat']:.4f} N
'''
    for i, q in enumerate(hasil):
        teks += f'''\nGELAS {'ABC'[i]}
Massa garam = {parameter[2+i]:g} × 5 = {parameter[2+i]*5:g} g
ρ cairan ≈ 1000 + massa garam (kg)/V air (m³) = {q['rho']:.4f} kg/m³
Fa penuh = ρ cairan × g × V = {q['penuh']:.5f} N
Resultan awal = Fa penuh - W = {q['resultan']:+.5f} N
V tercelup akhir = {q['tercelup']*1e6:.4f} cm³
Persentase tercelup = Vt/V × 100% = {q['persen']:.2f}%
Fa akhir = ρ cairan × g × Vt = {q['akhir']:.5f} N
N dasar = {q['normal']:.5f} N
Tinggi air akhir = h1 + Vt/(πr²) = {q['tinggi_akhir']:.4f} cm
Resultan akhir = Fa akhir + N - W = {q['akhir']+q['normal']-q['berat']:.5f} N
'''
    jendela = tk.Toplevel(root)
    jendela.title('Perhitungan fisika')
    kotak = tk.Text(jendela, width=80, height=32, wrap='word')
    scroll = ttk.Scrollbar(jendela, command=kotak.yview)
    kotak.config(yscrollcommand=scroll.set)
    scroll.pack(side='right', fill='y')
    kotak.pack(fill='both', expand=True)
    kotak.insert('1.0', teks)
    kotak.config(state='disabled')


if __name__ == '__main__':
    root = tk.Tk()
    root.title('Hukum Archimedes dan Gaya Apung')
    root.geometry('1180x900')
    root.minsize(900, 820)
    ttk.Label(root, text='Eksperimen Telur Melayang', font=('Arial', 19, 'bold')).pack(pady=8)
    kiri = ttk.Frame(root, padding=10)
    kiri.pack(side='left', fill='y')
    kanan = ttk.Frame(root, padding=8)
    kanan.pack(side='left', fill='both', expand=True)
    ttk.Label(kiri, text='Asumsi tetap: m = 60 g\nV = 57,7268 cm³; g = 10 m/s²').pack(anchor='w')
    label_input = ['Jari-jari dalam gelas (cm)', 'Tinggi awal air (cm)',
                   'Garam gelas A (sdt)', 'Garam gelas B (sdt)', 'Garam gelas C (sdt)']
    input_data = []
    for label, nilai in zip(label_input, NILAI_AWAL):
        ttk.Label(kiri, text=label).pack(anchor='w', pady=(5, 0))
        kotak = ttk.Entry(kiri, width=30)
        kotak.insert(0, str(nilai))
        kotak.pack(fill='x')
        input_data.append(kotak)
    for nama, fungsi in [('Terapkan', terapkan), ('Ulangi animasi', ulangi),
                         ('Reset', reset), ('Perhitungan lengkap', rumus)]:
        ttk.Button(kiri, text=nama, command=fungsi).pack(fill='x', pady=3)
    ttk.Label(kiri, text='Asumsi: 1 sdt = 5 g, volume tetap.\nHampir melayang: ±0,003 N.\nAnimasi skematis.').pack(anchor='w', pady=8)
    kanvas = tk.Canvas(kanan, bg='#eef6fa', height=350, highlightthickness=0)
    kanvas.pack(fill='both', expand=True)
    baris_tabel = [('Tinggi air tercelup penuh (cm)', 'h2'),
                   ('Tinggi air akhir teoritis (cm)', 'tinggi_akhir'),
                   ('Kenaikan air tercelup penuh (cm)', 'delta_h'),
                   ('Massa jenis larutan (kg/m³)', 'rho'), ('Gaya berat (N)', 'berat'),
                   ('Gaya apung penuh (N)', 'penuh'), ('Resultan awal (N)', 'resultan'),
                   ('Gaya apung akhir (N)', 'akhir'), ('Gaya normal dasar (N)', 'normal'),
                   ('Persentase tercelup akhir (%)', 'persen'), ('Kondisi teoritis', 'kondisi')]
    tabel = ttk.Treeview(kanan, columns=('A', 'B', 'C'), height=len(baris_tabel))
    tabel.heading('#0', text='Parameter teoritis')
    tabel.column('#0', width=220)
    for nama in 'ABC':
        tabel.heading(nama, text='Gelas '+nama)
        tabel.column(nama, width=105, anchor='center')
    tabel.pack(fill='x', pady=5)
    grafik = tk.Canvas(kanan, bg='white', height=165, highlightthickness=0)
    grafik.pack(fill='x')
    posisi = [0, 0, 0]
    hasil = []
    terapkan()
    grafik.bind('<Configure>', gambar_grafik)
    animasi()
    root.mainloop()
