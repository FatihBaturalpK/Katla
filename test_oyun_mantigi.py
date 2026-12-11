"""
Kurallarin testleri. Calistirmak icin:  python -m unittest -v
"""

import random
import unittest

from oyun_mantigi import (HEDEF, Oyun, hamle_var_mi, satiri_sola_kaydir,
                          tahtayi_kaydir)


class SatirKaydirmaTestleri(unittest.TestCase):
    def test_bosluklar_kapanir(self):
        self.assertEqual(satiri_sola_kaydir([0, 2, 0, 4]), ([2, 4, 0, 0], 0))

    def test_iki_esit_birlesir(self):
        self.assertEqual(satiri_sola_kaydir([2, 0, 0, 2]), ([4, 0, 0, 0], 4))

    def test_dort_esit_iki_cift_olur(self):
        # 8 degil: her kare bir hamlede bir kez birlesir
        self.assertEqual(satiri_sola_kaydir([2, 2, 2, 2]), ([4, 4, 0, 0], 8))

    def test_birlesen_kare_tekrar_birlesmez(self):
        # 4+4=8 olur, yanindaki 8 ile ayni hamlede birlesmez
        self.assertEqual(satiri_sola_kaydir([4, 4, 8, 0]), ([8, 8, 0, 0], 8))

    def test_uc_esitte_hareket_yonundekiler_birlesir(self):
        self.assertEqual(satiri_sola_kaydir([2, 2, 2, 0]), ([4, 2, 0, 0], 4))

    def test_farkli_sayilar_birlesmez(self):
        self.assertEqual(satiri_sola_kaydir([2, 4, 2, 4]), ([2, 4, 2, 4], 0))

    def test_bos_satir(self):
        self.assertEqual(satiri_sola_kaydir([0, 0, 0, 0]), ([0, 0, 0, 0], 0))


class YonTestleri(unittest.TestCase):
    TAHTA = [
        [2, 0, 2, 0],
        [0, 4, 0, 4],
        [2, 0, 0, 0],
        [2, 0, 0, 0],
    ]

    def test_sol(self):
        yeni, puan = tahtayi_kaydir(self.TAHTA, "sol")
        self.assertEqual(yeni[0], [4, 0, 0, 0])
        self.assertEqual(yeni[1], [8, 0, 0, 0])
        self.assertEqual(puan, 12)

    def test_sag(self):
        yeni, _ = tahtayi_kaydir(self.TAHTA, "sag")
        self.assertEqual(yeni[0], [0, 0, 0, 4])
        self.assertEqual(yeni[2], [0, 0, 0, 2])

    def test_yukari(self):
        yeni, puan = tahtayi_kaydir(self.TAHTA, "yukari")
        # ilk sutun 2,0,2,2 -> 4,2,0,0
        self.assertEqual([satir[0] for satir in yeni], [4, 2, 0, 0])
        self.assertEqual(puan, 4)

    def test_asagi(self):
        yeni, _ = tahtayi_kaydir(self.TAHTA, "asagi")
        # ilk sutun 2,0,2,2 -> asagidakiler once birlesir: 0,0,2,4
        self.assertEqual([satir[0] for satir in yeni], [0, 0, 2, 4])

    def test_asil_tahta_degismez(self):
        kopya = [satir[:] for satir in self.TAHTA]
        tahtayi_kaydir(self.TAHTA, "sol")
        self.assertEqual(self.TAHTA, kopya)


class OyunTestleri(unittest.TestCase):
    def yeni(self, tahta, tohum=1):
        oyun = Oyun(rastgele=random.Random(tohum))
        oyun.tahta = [satir[:] for satir in tahta]
        oyun.gecmis = []
        return oyun

    def test_baslangicta_iki_kare(self):
        oyun = Oyun(rastgele=random.Random(5))
        dolu = [x for satir in oyun.tahta for x in satir if x]
        self.assertEqual(len(dolu), 2)
        self.assertTrue(all(x in (2, 4) for x in dolu))

    def test_gecerli_hamlede_yeni_kare_gelir(self):
        oyun = self.yeni([[2, 0, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        self.assertTrue(oyun.hamle("sag"))
        dolu = [x for satir in oyun.tahta for x in satir if x]
        self.assertEqual(len(dolu), 2)

    def test_gecersiz_hamlede_hicbir_sey_olmaz(self):
        oyun = self.yeni([[2, 0, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        once = [satir[:] for satir in oyun.tahta]
        self.assertFalse(oyun.hamle("sol"))   # zaten solda
        self.assertEqual(oyun.tahta, once)
        self.assertEqual(oyun.gecmis, [])

    def test_puan_birlesenlerin_toplami(self):
        oyun = self.yeni([[2, 2, 4, 4], [0] * 4, [0] * 4, [0] * 4])
        oyun.hamle("sol")
        self.assertEqual(oyun.puan, 4 + 8)

    def test_geri_al(self):
        oyun = self.yeni([[2, 2, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        once = [satir[:] for satir in oyun.tahta]
        oyun.hamle("sol")
        self.assertTrue(oyun.geri_al())
        self.assertEqual(oyun.tahta, once)
        self.assertEqual(oyun.puan, 0)
        self.assertFalse(oyun.geri_al())   # geri alinacak baska hamle yok

    def test_hedefe_ulasinca_kazanir(self):
        yarim = HEDEF // 2
        oyun = self.yeni([[yarim, yarim, 0, 0], [0] * 4, [0] * 4, [0] * 4])
        oyun.hamle("sol")
        self.assertTrue(oyun.kazandi)
        self.assertTrue(oyun.kazanma_ekrani_gosterilsin_mi())
        oyun.devam_ediyor = True
        self.assertFalse(oyun.kazanma_ekrani_gosterilsin_mi())

    def test_oyun_bitti(self):
        kilitli = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2],
        ]
        self.assertFalse(hamle_var_mi(kilitli))
        self.assertTrue(self.yeni(kilitli).bitti())

    def test_dolu_ama_birlesebilir_tahta_bitmemistir(self):
        dolu = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 4],   # sagdaki iki 4 birlesebilir
        ]
        self.assertTrue(hamle_var_mi(dolu))

    def test_yeni_karelerin_cogu_iki(self):
        oyun = Oyun(rastgele=random.Random(42))
        sayac = {2: 0, 4: 0}
        for _ in range(2000):
            oyun.tahta = [[0] * 4 for _ in range(4)]
            s, k = oyun.rastgele_kare_ekle()
            sayac[oyun.tahta[s][k]] += 1
        oran = sayac[4] / 2000
        self.assertTrue(0.07 < oran < 0.13, oran)

    def test_rastgele_oyun_cokmez(self):
        # 300 rastgele oyun: kurallar hic bozulmamali
        for tohum in range(300):
            r = random.Random(tohum)
            oyun = Oyun(rastgele=r)
            while not oyun.bitti():
                toplam_once = sum(map(sum, oyun.tahta))
                if oyun.hamle(r.choice(["sol", "sag", "yukari", "asagi"])):
                    # birlesme toplami korur, ustune sadece yeni 2 ya da 4 eklenir
                    fark = sum(map(sum, oyun.tahta)) - toplam_once
                    self.assertIn(fark, (2, 4))
            self.assertGreater(oyun.puan, 0)


if __name__ == "__main__":
    unittest.main()
