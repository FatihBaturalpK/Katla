"""
Katla - ekran (arayuz) katmani.

Calistirmak icin:  python katla.py

Kurallar oyun_mantigi.py dosyasinda. Bu dosya sadece:
  - pencereyi cizer,
  - klavye/fare girisini oyuna iletir,
  - en iyi puani bir dosyada saklar.
tkinter Python ile birlikte gelir, ek kurulum gerekmez.
"""

import time
import math
import json
import os
import tkinter as tk

from oyun_mantigi import Oyun, HEDEF

# ---------------------------------------------------------------
# Renkler ve olculer
# ---------------------------------------------------------------
ARKA_PLAN = "#16141F"
TAHTA_RENGI = "#24212F"
BOS_KARE = "#2F2B3D"
YAZI_ACIK = "#F4F1FA"
YAZI_KOYU = "#1B1824"
YAZI_SOLUK = "#9A93AD"
VURGU = "#FF7A59"

# her sayinin kendi rengi: soguktan (kucuk) sicaga (buyuk) gider
KARE_RENKLERI = {
    2: "#E9E6F2",
    4: "#CFE8E3",
    8: "#8EDCC9",
    16: "#47C2B1",
    32: "#2FA3C7",
    64: "#3F7FE0",
    128: "#6A63E6",
    256: "#9157DD",
    512: "#C24FC0",
    1024: "#E5508D",
    2048: "#FF7A59",
}
EN_BUYUK_RENK = "#FFB23F"   # 2048'den buyukler
KOYU_YAZILI = {2, 4, 8}     # acik renkli karelerde koyu yazi

KARE = 96        # bir karenin kenari (piksel)
ARALIK = 12      # kareler arasi bosluk
KOSE = 14        # kose yuvarlakligi
YAZI_TIPI = "Segoe UI"

EN_IYI_DOSYASI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "en_iyi.json")


def en_iyi_oku():
    try:
        with open(EN_IYI_DOSYASI, encoding="utf-8") as f:
            return int(json.load(f).get("en_iyi", 0))
    except (OSError, ValueError):
        return 0


def en_iyi_yaz(deger):
    try:
        with open(EN_IYI_DOSYASI, "w", encoding="utf-8") as f:
            json.dump({"en_iyi": deger}, f)
    except OSError:
        pass   # yazamazsak oyun yine calissin


def yuvarlak_dikdortgen(tuval, x1, y1, x2, y2, r, **ayar):
    """tkinter'da hazir yuvarlak kose yok; cokgeni yumusatarak ciziyoruz."""
    noktalar = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return tuval.create_polygon(noktalar, smooth=True, **ayar)


def hareket_plani(tahta, yon):
    """Her kutunun baslangic ve hedef konumunu hesaplar."""
    n = len(tahta)
    hareketler, birlesenler = [], set()
    for i in range(n):
        konumlar = [(i, j) if yon in ("sol", "sag") else (j, i)
                    for j in range(n)]
        if yon in ("sag", "asagi"):
            konumlar.reverse()
        dolu = [(r, c, tahta[r][c]) for r, c in konumlar if tahta[r][c]]
        j = hedef = 0
        while j < len(dolu):
            r, c = konumlar[hedef]
            hareketler.append((*dolu[j], r, c))
            if j + 1 < len(dolu) and dolu[j][2] == dolu[j+1][2]:
                hareketler.append((*dolu[j+1], r, c))
                birlesenler.add((r, c))
                j += 1
            j += 1
            hedef += 1
    return hareketler, birlesenler


class KatlaUygulamasi:
    def __init__(self, pencere):
        self.pencere = pencere
        self.oyun = Oyun()
        self.geri_hakki = 3
        self.hamle_sayaci = 0
        self.animasyon = False
        self.bekleyen_yon = None
        self.oyun.en_iyi = en_iyi_oku()

        pencere.title("Katla")
        pencere.configure(bg=ARKA_PLAN)
        pencere.resizable(False, False)

        self.ust_kismi_kur()
        tahta_boyu = self.oyun.boyut * KARE + (self.oyun.boyut + 1) * ARALIK
        self.tuval = tk.Canvas(pencere, width=tahta_boyu, height=tahta_boyu,
                               bg=ARKA_PLAN, highlightthickness=0)
        self.tuval.pack(padx=24, pady=(8, 16))
        self.tahta_boyu = tahta_boyu

        tk.Label(pencere, text="Yön tuşları / WASD: kaydır   ·   Z: geri al   ·   N: yeni oyun",
                 bg=ARKA_PLAN, fg=YAZI_SOLUK, font=(YAZI_TIPI, 9)).pack(pady=(0, 18))

        # klavye
        tuslar = {
            "<Left>": "sol", "<Right>": "sag", "<Up>": "yukari", "<Down>": "asagi",
            "a": "sol", "d": "sag", "w": "yukari", "s": "asagi",
        }
        for tus, yon in tuslar.items():
            pencere.bind(tus, lambda olay, y=yon: self.hamle_yap(y))
        pencere.bind("z", lambda olay: self.geri_al())
        pencere.bind("<Control-z>", lambda olay: self.geri_al())
        pencere.bind("n", lambda olay: self.yeni_oyun())

        # fare ile kaydirma (surukle-birak)
        self.surukleme_basi = None
        self.tuval.bind("<ButtonPress-1>", self.surukleme_basladi)
        self.tuval.bind("<ButtonRelease-1>", self.surukleme_bitti)

        self.ciz()

    # ---------------- ust kisim: baslik, puanlar, dugmeler ----------------
    def ust_kismi_kur(self):
        ust = tk.Frame(self.pencere, bg=ARKA_PLAN)
        ust.pack(fill="x", padx=24, pady=(22, 6))

        sol = tk.Frame(ust, bg=ARKA_PLAN)
        sol.pack(side="left", anchor="n")
        tk.Label(sol, text="KATLA", bg=ARKA_PLAN, fg=YAZI_ACIK,
                 font=(YAZI_TIPI, 30, "bold")).pack(anchor="w")
        tk.Label(sol, text=f"Aynı sayıları birleştir, {HEDEF}'e ulaş.",
                 bg=ARKA_PLAN, fg=YAZI_SOLUK, font=(YAZI_TIPI, 10)).pack(anchor="w")

        sag = tk.Frame(ust, bg=ARKA_PLAN)
        sag.pack(side="right", anchor="n")
        kutular = tk.Frame(sag, bg=ARKA_PLAN)
        kutular.pack(anchor="e")
        self.puan_yazisi = self.puan_kutusu(kutular, "PUAN")
        self.en_iyi_yazisi = self.puan_kutusu(kutular, "EN İYİ")

        dugmeler = tk.Frame(sag, bg=ARKA_PLAN)
        dugmeler.pack(anchor="e", pady=(8, 0))
        self.dugme(dugmeler, "Yeni oyun", self.yeni_oyun).pack(side="left", padx=(0, 6))
        self.geri_dugmesi = self.dugme(dugmeler, "Geri al", self.geri_al)
        self.geri_dugmesi.pack(side="left")
        self.hak_yazisi = tk.Label(sag, bg=ARKA_PLAN, fg=YAZI_SOLUK, font=(YAZI_TIPI, 9))
        self.hak_yazisi.pack(anchor="e", pady=(4, 0))

    def puan_kutusu(self, ebeveyn, baslik):
        kutu = tk.Frame(ebeveyn, bg=TAHTA_RENGI, padx=14, pady=6)
        kutu.pack(side="left", padx=(6, 0))
        tk.Label(kutu, text=baslik, bg=TAHTA_RENGI, fg=YAZI_SOLUK,
                 font=(YAZI_TIPI, 8, "bold")).pack()
        deger = tk.Label(kutu, text="0", bg=TAHTA_RENGI, fg=YAZI_ACIK,
                         font=(YAZI_TIPI, 15, "bold"), width=6)
        deger.pack()
        return deger

    def dugme(self, ebeveyn, yazi, komut):
        return tk.Button(ebeveyn, text=yazi, command=komut, bg=VURGU, fg=YAZI_KOYU,
                         activebackground="#FF9478", activeforeground=YAZI_KOYU,
                         disabledforeground="#B5543C",
                         relief="flat", bd=0, padx=14, pady=5, cursor="hand2",
                         font=(YAZI_TIPI, 10, "bold"), takefocus=0)

    # ---------------- oyun eylemleri ----------------
    def hamle_yap(self, yon):
        if self.animasyon:
            self.bekleyen_yon = yon
            return
        if self.oyun.kazanma_ekrani_gosterilsin_mi():
            return
        hareketler, birlesenler = hareket_plani(self.oyun.tahta, yon)
        eski_rekor = self.oyun.en_iyi
        if not self.oyun.hamle(yon):
            return
        self.hamle_sayaci += 1
        if self.hamle_sayaci == 34:
            self.geri_hakki += 1
            self.hamle_sayaci = 0
        if self.oyun.en_iyi > eski_rekor:
            en_iyi_yaz(self.oyun.en_iyi)
        self.animasyon = True
        self.geri_dugmesi.config(state="disabled")
        self.bos_tahta_ciz()
        t = self.tuval
        nesneler = []
        for r, c, deger, hr, hc in hareketler:
            once = set(t.find_all())
            self.kare_ciz(r, c, deger, vurgu=False)
            ids = [i for i in t.find_all() if i not in once]
            nesneler.append((ids, (hc-c)*(KARE+ARALIK), (hr-r)*(KARE+ARALIK)))
        baslangic = time.perf_counter()
        onceki = 0.0
        efekt_basladi = False
        efektler = []

        def kare():
            nonlocal onceki, efekt_basladi
            gecen = time.perf_counter() - baslangic
            if gecen < 0.09:
                oran = 1 - (1-gecen/0.09)**3
                for ids, dx, dy in nesneler:
                    for i in ids:
                        t.move(i, dx*(oran-onceki), dy*(oran-onceki))
                onceki = oran
            else:
                if not efekt_basladi:
                    for ids, _, _ in nesneler:
                        for i in ids:
                            t.delete(i)
                    for r, satir in enumerate(self.oyun.tahta):
                        for c, deger in enumerate(satir):
                            if not deger:
                                continue
                            if (r,c) == self.oyun.son_eklenen or (r,c) in birlesenler:
                                efektler.append((r,c,deger))
                            else:
                                self.kare_ciz(r,c,deger)
                    efekt_basladi = True
                t.delete("efekt")
                p = min(1, (gecen-0.09)/0.06)
                if p >= 1:
                    self.animasyon = False
                    self.ciz()
                    yon = self.bekleyen_yon
                    self.bekleyen_yon = None
                    if yon is not None:
                        self.hamle_yap(yon)
                    return
                for r,c,deger in efektler:
                    olcek = (0.2+0.8*(1-(1-p)**3) if (r,c)==self.oyun.son_eklenen
                             else 1+0.10*math.sin(math.pi*p))
                    once = set(t.find_all())
                    self.kare_ciz(r,c,deger,olcek=olcek)
                    for i in t.find_all():
                        if i not in once:
                            t.addtag_withtag("efekt", i)
            self.pencere.after(12, kare)
        kare()

    def geri_al(self):
        if self.animasyon:
            return
        if self.geri_hakki > 0 and self.oyun.geri_al():
            self.geri_hakki -= 1
            self.ciz()

    def yeni_oyun(self):
        if self.animasyon:
            return
        self.oyun.yeni_oyun()
        self.geri_hakki = 3
        self.hamle_sayaci = 0
        self.ciz()

    def devam_et(self):
        if self.animasyon:
            return
        self.oyun.devam_ediyor = True
        self.ciz()

    def surukleme_basladi(self, olay):
        self.surukleme_basi = (olay.x, olay.y)

    def surukleme_bitti(self, olay):
        if self.surukleme_basi is None:
            return
        dx = olay.x - self.surukleme_basi[0]
        dy = olay.y - self.surukleme_basi[1]
        self.surukleme_basi = None
        if max(abs(dx), abs(dy)) < 30:
            return   # cok kisa: tiklama sayilir, hamle degil
        if abs(dx) > abs(dy):
            self.hamle_yap("sag" if dx > 0 else "sol")
        else:
            self.hamle_yap("asagi" if dy > 0 else "yukari")

    # ---------------- cizim ----------------
    def bos_tahta_ciz(self):
        self.tuval.delete("all")
        yuvarlak_dikdortgen(self.tuval, 0, 0, self.tahta_boyu, self.tahta_boyu, 18, fill=TAHTA_RENGI)
        for r in range(self.oyun.boyut):
            for c in range(self.oyun.boyut):
                self.kare_ciz(r,c,0)

    def ciz(self):
        t = self.tuval
        t.delete("all")
        yuvarlak_dikdortgen(t, 0, 0, self.tahta_boyu, self.tahta_boyu, 18, fill=TAHTA_RENGI)

        for s in range(self.oyun.boyut):
            for k in range(self.oyun.boyut):
                self.kare_ciz(s, k, self.oyun.tahta[s][k])

        self.puan_yazisi.config(text=str(self.oyun.puan))
        self.en_iyi_yazisi.config(text=str(self.oyun.en_iyi))
        self.geri_dugmesi.config(text=f"Geri al ({self.geri_hakki})", state="normal" if self.oyun.gecmis and self.geri_hakki else "disabled")
        self.hak_yazisi.config(text=f"Sonraki hak: {34 - self.hamle_sayaci} hamle")

        if self.oyun.kazanma_ekrani_gosterilsin_mi():
            self.kaplama(f"{HEDEF}!", "Kazandın. İstersen devam et.",
                         [("Devam et", self.devam_et), ("Yeni oyun", self.yeni_oyun)])
        elif self.oyun.bitti():
            self.kaplama("Oyun bitti", f"Puanın: {self.oyun.puan}",
                         ([("Geri al", self.geri_al)] if self.geri_hakki and self.oyun.gecmis else []) + [("Yeni oyun", self.yeni_oyun)])

    def kare_ciz(self, s, k, deger, olcek=1, vurgu=True):
        x1 = ARALIK + k * (KARE + ARALIK)
        y1 = ARALIK + s * (KARE + ARALIK)
        x2, y2 = x1 + KARE, y1 + KARE
        if deger == 0:
            yuvarlak_dikdortgen(self.tuval, x1, y1, x2, y2, KOSE, fill=BOS_KARE)
            return

        pay = KARE * (1-olcek) / 2
        x1, y1, x2, y2 = x1+pay, y1+pay, x2-pay, y2-pay
        renk = KARE_RENKLERI.get(deger, EN_BUYUK_RENK)
        yuvarlak_dikdortgen(self.tuval, x1, y1, x2, y2, KOSE*olcek, fill=renk)

        # yeni gelen kareye ince bir cerceve: nereye dustugu gorunsun
        if vurgu and olcek > 0.5 and self.oyun.son_eklenen == (s, k):
            yuvarlak_dikdortgen(self.tuval, x1 + 3, y1 + 3, x2 - 3, y2 - 3, max(1, KOSE*olcek - 3),
                                fill="", outline=VURGU, width=2)

        basamak = len(str(deger))
        boy = {1: 34, 2: 32, 3: 26, 4: 21}.get(basamak, 17)
        yazi_rengi = YAZI_KOYU if deger in KOYU_YAZILI else YAZI_ACIK
        self.tuval.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(deger),
                               fill=yazi_rengi, font=(YAZI_TIPI, max(1, round(boy*olcek)), "bold"))

    def kaplama(self, baslik, alt_yazi, dugmeler):
        """Kazanma / oyun bitti ekrani: tahtanin ortasina bir kart."""
        t = self.tuval
        orta = self.tahta_boyu / 2
        yuvarlak_dikdortgen(t, 34, orta - 92, self.tahta_boyu - 34, orta + 92, 18,
                            fill=ARKA_PLAN, outline=VURGU, width=2)
        t.create_text(orta, orta - 46, text=baslik, fill=YAZI_ACIK,
                      font=(YAZI_TIPI, 28, "bold"))
        t.create_text(orta, orta - 6, text=alt_yazi, fill=YAZI_SOLUK,
                      font=(YAZI_TIPI, 11))
        cerceve = tk.Frame(t, bg=ARKA_PLAN)
        for yazi, komut in dugmeler:
            self.dugme(cerceve, yazi, komut).pack(side="left", padx=5)
        t.create_window(orta, orta + 46, window=cerceve)


def main():
    pencere = tk.Tk()
    KatlaUygulamasi(pencere)
    pencere.mainloop()


if __name__ == "__main__":
    main()
