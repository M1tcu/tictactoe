import math
import random
import tkinter as tk

WARNA_TINTA = {
    "X": ("#1B4965", "#C5D1D9"),
    "O": ("#2D6A4F", "#C7D9D0"),
}

POLA_MENANG = [
    [(0, 0), (0, 1), (0, 2)],
    [(1, 0), (1, 1), (1, 2)],
    [(2, 0), (2, 1), (2, 2)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 1), (1, 1), (2, 1)],
    [(0, 2), (1, 2), (2, 2)],
    [(0, 0), (1, 1), (2, 2)],
    [(0, 2), (1, 1), (2, 0)],
]


class Permainan:
    def __init__(self):
        self.papan = [["", "", ""] for _ in range(3)]
        self.giliran = "X"
        self.juara = None
        self.garis_juara = []

    def ulang(self):
        self.papan = [["", "", ""] for _ in range(3)]
        self.giliran = "X"
        self.juara = None
        self.garis_juara = []

    def penuh(self):
        return all(kotak != "" for baris in self.papan for kotak in baris)

    def boleh_jalan(self, b, k):
        return self.juara is None and self.papan[b][k] == ""

    def taruh(self, b, k, tanda):
        self.papan[b][k] = tanda
        for pola in POLA_MENANG:
            a, b2, c = pola
            t1 = self.papan[a[0]][a[1]]
            if t1 != "" and t1 == self.papan[b2[0]][b2[1]] == self.papan[c[0]][c[1]]:
                self.juara = t1
                self.garis_juara = pola
                break


class KanvasKertas(tk.Canvas):
    def __init__(self, induk, ukuran=440):
        super().__init__(
            induk, width=ukuran, height=ukuran, bg="#DFD6C5", highlightthickness=0
        )
        self.ukuran = ukuran
        self.pinggir_kertas = 18
        self.pinggir_papan = 52
        self.ukuran_kotak = (ukuran - 2 * self.pinggir_papan) / 3.0
        self.bibit = {}
        self.gambar_kertas()

    def titik_garis(self, x1, y1, x2, y2, bibit=0, langkah=16):
        pts = []
        dx, dy = x2 - x1, y2 - y1
        pjg = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / pjg, dx / pjg

        for i in range(langkah + 1):
            t = i / langkah
            goyang = (
                math.sin(t * math.pi + bibit) * 1.1 + math.sin(t * 5 + bibit) * 0.35
            )
            pts.extend([x1 + dx * t + nx * goyang, y1 + dy * t + ny * goyang])
        return pts

    def gores(self, pts, warna, bayangan, tebal, tag="papan"):
        if len(pts) < 4:
            return
        bay = [v + (1.5 if i % 2 == 0 else 2.0) for i, v in enumerate(pts)]
        self.create_line(
            *bay,
            fill=bayangan,
            width=tebal + 0.5,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
            smooth=True,
            tags=tag,
        )
        self.create_line(
            *pts,
            fill=warna,
            width=tebal,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
            smooth=True,
            tags=tag,
        )

    def gambar_kertas(self):
        self.delete("all")
        self.bibit = {
            (b, k): random.uniform(0, 2 * math.pi) for b in range(3) for k in range(3)
        }

        m = self.pinggir_kertas
        u = self.ukuran
        self.create_rectangle(
            m + 5, m + 6, u - m + 5, u - m + 6, fill="#C5B9A5", outline=""
        )
        self.create_rectangle(
            m, m, u - m, u - m, fill="#FAF6ED", outline="#E5DEC9", width=1.5
        )

        acak = random.Random(42)
        for _ in range(260):
            px = acak.randint(m + 8, u - m - 8)
            py = acak.randint(m + 8, u - m - 8)
            pjg = acak.randint(2, 6)
            sdt = acak.uniform(0, math.pi)
            nada = acak.choice(["#EFE9DA", "#E8E0CE", "#F2EDE0"])
            self.create_line(
                px,
                py,
                px + math.cos(sdt) * pjg,
                py + math.sin(sdt) * pjg,
                fill=nada,
                width=1,
            )

        self.create_line(m + 18, m + 22, u - m - 18, m + 22, fill="#E3C6C1", width=1)

        b0 = self.pinggir_papan
        b1 = u - self.pinggir_papan
        for i in (1, 2):
            pos = b0 + i * self.ukuran_kotak
            self.gores(
                self.titik_garis(pos, b0 + 4, pos, b1 - 4, i * 11),
                "#3A352F",
                "#DDD6C7",
                4.5,
            )
            self.gores(
                self.titik_garis(b0 + 4, pos, b1 - 4, pos, i * 23),
                "#3A352F",
                "#DDD6C7",
                4.5,
            )

    def posisi_kotak(self, x, y):
        b0 = self.pinggir_papan
        b1 = self.ukuran - b0
        if not (b0 <= x <= b1 and b0 <= y <= b1):
            return None
        k = min(2, max(0, int((x - b0) // self.ukuran_kotak)))
        b = min(2, max(0, int((y - b0) // self.ukuran_kotak)))
        return b, k

    def tengah(self, b, k):
        b0 = self.pinggir_papan
        return b0 + (k + 0.5) * self.ukuran_kotak, b0 + (b + 0.5) * self.ukuran_kotak

    def garis_x(self, b, k):
        cx, cy = self.tengah(b, k)
        r = self.ukuran_kotak * 0.29
        sd = self.bibit.get((b, k), 0.0)
        g1 = self.titik_garis(
            cx - r,
            cy - r + math.sin(sd) * 2,
            cx + r,
            cy + r - math.cos(sd) * 2,
            sd + 1.2,
            10,
        )
        g2 = self.titik_garis(
            cx + r,
            cy - r - math.sin(sd) * 2,
            cx - r,
            cy + r + math.cos(sd) * 2,
            sd + 3.4,
            10,
        )
        return g1, g2

    def garis_o(self, b, k):
        cx, cy = self.tengah(b, k)
        r = self.ukuran_kotak * 0.30
        sd = self.bibit.get((b, k), 0.0)
        pts = []
        awal = -math.pi / 2 + 0.15
        akhir = awal + 2 * math.pi + 0.22
        for i in range(29):
            t = i / 28
            th = awal + (akhir - awal) * t
            goyang = math.sin(2 * th + sd) * 1.8 + math.cos(3 * th - sd) * 1.0
            tutup = -2.2 * t if t > 0.85 else 0.0
            rr = r + goyang + tutup
            pts.extend([cx + math.cos(th) * rr, cy + math.sin(th) * rr])
        return pts

    def intip(self, b, k, tanda):
        self.delete("intip")
        daftar = self.garis_x(b, k) if tanda == "X" else (self.garis_o(b, k),)
        for g in daftar:
            self.create_line(
                *g,
                fill="#DDD5C5",
                width=5,
                capstyle=tk.ROUND,
                smooth=True,
                tags="intip",
            )

    def animasi_tanda(self, b, k, tanda, masih_aktif, selesai):
        self.delete("intip")
        warna, bayangan = WARNA_TINTA[tanda]
        tag = f"isi_{b}_{k}"

        if tanda == "X":
            g1, g2 = self.garis_x(b, k)

            def jalan(frame):
                if not masih_aktif():
                    return
                self.delete(tag)
                if frame <= 5:
                    pot = g1[: max(4, int(len(g1) * (frame / 5)) // 2 * 2)]
                    self.gores(pot, warna, bayangan, 6.5, tag)
                else:
                    self.gores(g1, warna, bayangan, 6.5, tag)
                    pot2 = g2[: max(4, int(len(g2) * ((frame - 5) / 5)) // 2 * 2)]
                    self.gores(pot2, warna, bayangan, 6.5, tag)
                if frame < 10:
                    self.after(16, lambda: jalan(frame + 1))
                else:
                    selesai()

            jalan(1)
        else:
            pts = self.garis_o(b, k)

            def jalan(frame):
                if not masih_aktif():
                    return
                self.delete(tag)
                pot = pts[: max(4, int(len(pts) * (frame / 10)) // 2 * 2)]
                self.gores(pot, warna, bayangan, 6.5, tag)
                if frame < 10:
                    self.after(16, lambda: jalan(frame + 1))
                else:
                    selesai()

            jalan(1)

    def coret_juara(self, pola, masih_aktif):
        x1, y1 = self.tengah(*pola[0])
        x2, y2 = self.tengah(*pola[-1])
        dx, dy = x2 - x1, y2 - y1
        pjg = math.hypot(dx, dy) or 1.0
        ux, uy = dx / pjg, dy / pjg
        pts = self.titik_garis(
            x1 - ux * 34, y1 - uy * 34, x2 + ux * 34, y2 + uy * 34, 99, 14
        )

        def jalan(frame):
            if not masih_aktif():
                return
            self.delete("coret_juara")
            pot = pts[: max(4, int(len(pts) * (frame / 8)) // 2 * 2)]
            self.gores(pot, "#C1121F", "#E6B8BC", 7.5, "coret_juara")
            if frame < 8:
                self.after(18, lambda: jalan(frame + 1))

        jalan(1)


class LayarUtama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tic-Tac-Toe")
        self.configure(bg="#DFD6C5")
        self.resizable(False, False)

        self.main = Permainan()
        self.kunci = False
        self.sesi = 0
        self.kotak_intip = None

        bar_menu = tk.Menu(self)
        self.config(menu=bar_menu)
        sub_menu = tk.Menu(bar_menu, tearoff=0)
        sub_menu.add_command(label="Main Lagi", command=self.main_lagi)
        sub_menu.add_separator()
        sub_menu.add_command(label="Keluar", command=self.destroy)
        bar_menu.add_cascade(label="Permainan", menu=sub_menu)

        atas = tk.Frame(self, bg="#DFD6C5")
        atas.pack(fill=tk.X, padx=18, pady=(14, 4))

        self.tulisan = tk.Label(
            atas,
            text=f"Giliran {self.main.giliran}",
            font=("Georgia", 18, "bold"),
            bg="#DFD6C5",
            fg=WARNA_TINTA[self.main.giliran][0],
        )
        self.tulisan.pack(pady=(0, 8))

        self.kanvas = KanvasKertas(self, 440)
        self.kanvas.pack(padx=12, pady=(4, 14))
        self.kanvas.bind("<Button-1>", self.klik_kanvas)
        self.kanvas.bind("<Motion>", self.gerak_kursor)
        self.kanvas.bind("<Leave>", lambda _e: self.keluar_kursor())

    def info(self, teks, warna="#2B2620"):
        self.tulisan.config(text=teks, fg=warna)

    def gerak_kursor(self, ev):
        if self.kunci:
            self.kanvas.config(cursor="")
            return
        kotak = self.kanvas.posisi_kotak(ev.x, ev.y)
        if kotak and self.main.boleh_jalan(*kotak):
            self.kanvas.config(cursor="hand2")
            if self.kotak_intip != kotak:
                self.kotak_intip = kotak
                self.kanvas.intip(kotak[0], kotak[1], self.main.giliran)
        else:
            self.keluar_kursor()
            self.kanvas.config(cursor="")

    def keluar_kursor(self):
        self.kotak_intip = None
        self.kanvas.delete("intip")

    def klik_kanvas(self, ev):
        if self.kunci:
            return
        kotak = self.kanvas.posisi_kotak(ev.x, ev.y)
        if kotak and self.main.boleh_jalan(*kotak):
            self.kotak_intip = None
            self.kanvas.config(cursor="")
            self.eksekusi_langkah(*kotak)

    def eksekusi_langkah(self, b, k):
        self.kunci = True
        sesi_ini = self.sesi
        tanda = self.main.giliran

        def beres():
            if sesi_ini != self.sesi:
                return
            self.main.taruh(b, k, tanda)

            if self.main.juara:
                self.info(
                    f"Pemain {self.main.juara} Menang!", WARNA_TINTA[tanda][0]
                )
                self.kanvas.coret_juara(
                    self.main.garis_juara, lambda: sesi_ini == self.sesi
                )
            elif self.main.penuh():
                self.info("Permainan Seri!", "#B54434")
            else:
                self.main.giliran = "O" if self.main.giliran == "X" else "X"
                self.kunci = False
                self.info(
                    f"Giliran {self.main.giliran}", WARNA_TINTA[self.main.giliran][0]
                )

        self.kanvas.animasi_tanda(b, k, tanda, lambda: sesi_ini == self.sesi, beres)

    def main_lagi(self):
        self.sesi += 1
        self.kunci = False
        self.kotak_intip = None
        self.main.ulang()
        self.kanvas.gambar_kertas()
        self.info(
            f"Giliran {self.main.giliran}", WARNA_TINTA[self.main.giliran][0]
        )


if __name__ == "__main__":
    app = LayarUtama()
    app.mainloop()
