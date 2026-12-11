"""
Katla - oyunun kurallari (mantik katmani).

Bu dosyada ekran yok, sadece kurallar var. Boylece kurallari
ekrandan bagimsiz test edebiliyoruz (bkz. test_oyun_mantigi.py).

Tahta 4x4'luk bir listeler listesidir. 0 = bos kare.
    [[0, 2, 0, 0],
     [0, 0, 4, 0],
     [0, 0, 0, 0],
     [2, 0, 0, 0]]
"""

import random

BOYUT = 4            # tahta 4x4
HEDEF = 2048         # bu kareye ulasan oyunu kazanir
DORT_GELME_ORANI = 0.1   # yeni karelerin %10'u 4, %90'i 2 gelir
GERI_AL_SINIRI = 20      # en fazla kac hamle geri alinabilir

YONLER = ("sol", "sag", "yukari", "asagi")


# ---------------------------------------------------------------
# 1) Tek satiri sola kaydirma: oyunun kalbi bu fonksiyon
# ---------------------------------------------------------------
def satiri_sola_kaydir(satir):
    """
    Bir satiri sola kaydirir, yan yana gelen esit sayilari birlestirir.
    (yeni_satir, bu_satirdan_kazanilan_puan) dondurur.

    Kurallar:
      - Once bosluklar (0'lar) atilir, sayilar sola yaslanir.
      - Soldan baslayarak esit iki komsu birlesir: 2+2 -> 4.
      - Bir kare bir hamlede en fazla BIR kez birlesir:
            [2, 2, 2, 2] -> [4, 4, 0, 0]   (8 degil)
            [4, 4, 8, 0] -> [8, 8, 0, 0]   (16 degil)
      - Uc esit sayi varsa hareket yonundeki ikisi birlesir:
            [2, 2, 2, 0] -> [4, 2, 0, 0]
    """
    sayilar = [x for x in satir if x != 0]   # bosluklari at
    yeni = []
    puan = 0
    i = 0
    while i < len(sayilar):
        # bu sayi ile bir sonraki ayni mi?
        if i + 1 < len(sayilar) and sayilar[i] == sayilar[i + 1]:
            birlesen = sayilar[i] * 2
            yeni.append(birlesen)
            puan += birlesen
            i += 2          # ikisini de kullandik, ikisini de atla
        else:
            yeni.append(sayilar[i])
            i += 1
    # satiri sag taraftan 0 ile doldurup eski uzunluga getir
    yeni += [0] * (len(satir) - len(yeni))
    return yeni, puan


# ---------------------------------------------------------------
# 2) Diger yonler: tahtayi cevirip yine "sola kaydir"i kullaniyoruz
# ---------------------------------------------------------------
def transpoz(tahta):
    """Satirlari sutun yapar (matematikteki transpoz). Yukari/asagi icin."""
    return [list(sutun) for sutun in zip(*tahta)]


def tahtayi_kaydir(tahta, yon):
    """
    Tum tahtayi verilen yone kaydirir.
    (yeni_tahta, kazanilan_puan) dondurur. Asil tahtaya dokunmaz.

    Fikir: sadece "sola kaydir"i yazdik, gerisini ona cevirdik:
      sag    = satiri ters cevir -> sola kaydir -> geri ters cevir
      yukari = transpoz -> sola kaydir -> geri transpoz
      asagi  = transpoz -> saga kaydir -> geri transpoz
    """
    if yon not in YONLER:
        raise ValueError("Bilinmeyen yon: " + str(yon))

    if yon in ("yukari", "asagi"):
        calisma = transpoz(tahta)
    else:
        calisma = [satir[:] for satir in tahta]

    ters = yon in ("sag", "asagi")
    toplam_puan = 0
    yeni = []
    for satir in calisma:
        if ters:
            kaymis, puan = satiri_sola_kaydir(satir[::-1])
            kaymis = kaymis[::-1]
        else:
            kaymis, puan = satiri_sola_kaydir(satir)
        yeni.append(kaymis)
        toplam_puan += puan

    if yon in ("yukari", "asagi"):
        yeni = transpoz(yeni)
    return yeni, toplam_puan


def bos_kareler(tahta):
    """Bos karelerin (satir, sutun) konumlarini listeler."""
    return [(s, k) for s in range(len(tahta)) for k in range(len(tahta)) if tahta[s][k] == 0]


def hamle_var_mi(tahta):
    """Tahtada yapilabilecek en az bir hamle varsa True."""
    if bos_kareler(tahta):
        return True
    n = len(tahta)
    for s in range(n):
        for k in range(n):
            # saginda ya da altinda ayni sayi varsa birlesebilir
            if k + 1 < n and tahta[s][k] == tahta[s][k + 1]:
                return True
            if s + 1 < n and tahta[s][k] == tahta[s + 1][k]:
                return True
    return False


# ---------------------------------------------------------------
# 3) Oyunun durumu: tahta + puan + gecmis (geri al icin)
# ---------------------------------------------------------------
class Oyun:
    def __init__(self, boyut=BOYUT, rastgele=None):
        self.boyut = boyut
        # rastgele: testlerde ayni sonucu almak icin disaridan verilebilir
        self.rastgele = rastgele or random.Random()
        self.en_iyi = 0
        self.yeni_oyun()

    def yeni_oyun(self):
        self.tahta = [[0] * self.boyut for _ in range(self.boyut)]
        self.puan = 0
        self.gecmis = []           # her hamleden onceki (tahta, puan)
        self.kazandi = False       # HEDEF'e ulasti mi
        self.devam_ediyor = False  # kazandiktan sonra "devam et" dedi mi
        self.son_eklenen = None    # ekranda yeni kareyi vurgulamak icin
        self.rastgele_kare_ekle()
        self.rastgele_kare_ekle()

    def rastgele_kare_ekle(self):
        """Rastgele bos bir kareye 2 (%90) ya da 4 (%10) koyar."""
        bos = bos_kareler(self.tahta)
        if not bos:
            return None
        s, k = self.rastgele.choice(bos)
        self.tahta[s][k] = 4 if self.rastgele.random() < DORT_GELME_ORANI else 2
        self.son_eklenen = (s, k)
        return (s, k)

    def hamle(self, yon):
        """
        Bir hamle yapar. Tahta degismediyse hamle sayilmaz:
        yeni kare gelmez, False doner. Degistiyse True doner.
        """
        if self.bitti():
            return False
        yeni, kazanilan = tahtayi_kaydir(self.tahta, yon)
        if yeni == self.tahta:
            return False   # hicbir sey kaymadi -> gecersiz hamle

        # geri alabilmek icin eski durumu sakla
        self.gecmis.append(([satir[:] for satir in self.tahta], self.puan))
        if len(self.gecmis) > GERI_AL_SINIRI:
            self.gecmis.pop(0)

        self.tahta = yeni
        self.puan += kazanilan
        self.en_iyi = max(self.en_iyi, self.puan)
        self.rastgele_kare_ekle()

        if not self.kazandi and self.en_buyuk_kare() >= HEDEF:
            self.kazandi = True
        return True

    def geri_al(self):
        """Son hamleyi geri alir. Geri alinacak hamle yoksa False."""
        if not self.gecmis:
            return False
        tahta, puan = self.gecmis.pop()
        self.tahta = tahta
        self.puan = puan
        self.son_eklenen = None
        return True

    def en_buyuk_kare(self):
        return max(max(satir) for satir in self.tahta)

    def bitti(self):
        """Hic hamle kalmadiysa oyun biter."""
        return not hamle_var_mi(self.tahta)

    def kazanma_ekrani_gosterilsin_mi(self):
        return self.kazandi and not self.devam_ediyor
