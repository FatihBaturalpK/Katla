"""
Katla - ekran (arayuz) katmani.

Calistirmak icin:  python katla.py

Kurallar oyun_mantigi.py dosyasinda. Bu dosya sadece:
  - pencereyi cizer,
  - klavye/fare girisini oyuna iletir,
  - en iyi puani bir dosyada saklar.
tkinter Python ile birlikte gelir, ek kurulum gerekmez.
"""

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


class KatlaUygulamasi:
    def __init__(self, pencere):
        self.pencere = pencere
        self.oyun = Oyun()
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
        if self.oyun.kazanma_ekrani_gosterilsin_mi():
            return   # once "devam et" ya da "yeni oyun" secilmeli
        if self.oyun.hamle(yon):
            if self.oyun.en_iyi > en_iyi_oku():
                en_iyi_yaz(self.oyun.en_iyi)
            self.ciz()

    def geri_al(self):
        if self.oyun.geri_al():
            self.ciz()

    def yeni_oyun(self):
        self.oyun.yeni_oyun()
        self.ciz()

    def devam_et(self):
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
    def ciz(self):
        t = self.tuval
        t.delete("all")
        yuvarlak_dikdortgen(t, 0, 0, self.tahta_boyu, self.tahta_boyu, 18, fill=TAHTA_RENGI)

        for s in range(self.oyun.boyut):
            for k in range(self.oyun.boyut):
                self.kare_ciz(s, k, self.oyun.tahta[s][k])

        self.puan_yazisi.config(text=str(self.oyun.puan))
        self.en_iyi_yazisi.config(text=str(self.oyun.en_iyi))
        self.geri_dugmesi.config(state="normal" if self.oyun.gecmis else "disabled")

        if self.oyun.kazanma_ekrani_gosterilsin_mi():
            self.kaplama(f"{HEDEF}!", "Kazandın. İstersen devam et.",
                         [("Devam et", self.devam_et), ("Yeni oyun", self.yeni_oyun)])
        elif self.oyun.bitti():
            self.kaplama("Oyun bitti", f"Puanın: {self.oyun.puan}",
                         [("Geri al", self.geri_al), ("Yeni oyun", self.yeni_oyun)])

    def kare_ciz(self, s, k, deger):
        x1 = ARALIK + k * (KARE + ARALIK)
        y1 = ARALIK + s * (KARE + ARALIK)
        x2, y2 = x1 + KARE, y1 + KARE
        if deger == 0:
            yuvarlak_dikdortgen(self.tuval, x1, y1, x2, y2, KOSE, fill=BOS_KARE)
            return

        renk = KARE_RENKLERI.get(deger, EN_BUYUK_RENK)
        yuvarlak_dikdortgen(self.tuval, x1, y1, x2, y2, KOSE, fill=renk)

        # yeni gelen kareye ince bir cerceve: nereye dustugu gorunsun
        if self.oyun.son_eklenen == (s, k):
            yuvarlak_dikdortgen(self.tuval, x1 + 3, y1 + 3, x2 - 3, y2 - 3, KOSE - 3,
                                fill="", outline=VURGU, width=2)

        basamak = len(str(deger))
        boy = {1: 34, 2: 32, 3: 26, 4: 21}.get(basamak, 17)
        yazi_rengi = YAZI_KOYU if deger in KOYU_YAZILI else YAZI_ACIK
        self.tuval.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(deger),
                               fill=yazi_rengi, font=(YAZI_TIPI, boy, "bold"))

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
