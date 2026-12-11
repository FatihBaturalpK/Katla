# Katla

Python ile yazılmış bir sayı birleştirme oyunu. 4x4'lük tahtada kareleri dört yönden birine kaydırırsın; aynı iki sayı çarpışınca birleşip ikiye katlanır (2+2=4, 4+4=8 ...). Amaç 2048 karesine ulaşmak.

![Oyun ekranı](ekran.png)

## Nasıl çalıştırılır

Python 3.8 ya da üstü yeterli. Ek kütüphane gerekmez (pencere için Python'la gelen `tkinter` kullanılıyor).

```
python katla.py
```

Testleri çalıştırmak için:

```
python -m unittest -v
```

## Kontroller

| Tuş | Ne yapar |
|---|---|
| Yön tuşları ya da W A S D | Kareleri kaydırır |
| Fareyle sürükleme | Sürüklenen yöne kaydırır |
| Z ya da Ctrl+Z | Son hamleyi geri alır (Başlangıçta 3 hakla başlarsın her 34 geçerli hamlede 1 ek geri alma hakkı kazanırsın) |
| N | Yeni oyun |

## Kurallar

1. Oyun iki kareyle başlar. Her geçerli hamleden sonra boş bir yere yeni bir kare gelir: %90 ihtimalle 2, %10 ihtimalle 4.
2. Kaydırınca bütün kareler o yöne gidebildiği kadar gider.
3. Aynı sayıdaki iki kare çarpışırsa birleşir, toplamları puana eklenir.
4. Bir kare bir hamlede yalnız bir kez birleşir: `2 2 2 2` sola kaydırılınca `4 4` olur, `8` olmaz.
5. Üç aynı sayı yan yanaysa hareket yönündeki ikisi birleşir: `2 2 2` sola → `4 2`.
6. Hiçbir kare yerinden oynamıyorsa hamle sayılmaz, yeni kare de gelmez.
7. 2048 karesi oluşunca kazanırsın; istersen devam edebilirsin.
8. Tahta dolu ve yan yana (ya da alt alta) aynı iki sayı kalmamışsa oyun biter.

## Dosyalar

| Dosya | İçinde ne var |
|---|---|
| `oyun_mantigi.py` | Kurallar. Ekran kodu yok; tahta, kaydırma, birleşme, puan, geri alma, oyun sonu. |
| `katla.py` | Pencere: çizim, klavye ve fare, en iyi puanı `en_iyi.json` dosyasında saklama. |
| `test_oyun_mantigi.py` | Kuralların 22 otomatik testi (300 rastgele oyun dahil). |

## Nasıl çalışıyor (kısaca)

Bütün oyun tek bir fikre dayanıyor: **bir satırı sola kaydırmak**. `satiri_sola_kaydir` fonksiyonu önce sıfırları atar, sonra soldan başlayıp yan yana iki eşit sayıyı birleştirir ve birleşen ikisini birden atlar (böylece bir kare iki kez birleşmez).

Diğer yönler için yeni kod yazılmadı, tahta çevrildi:

- **Sağ:** satırı ters çevir → sola kaydır → geri ters çevir
- **Yukarı:** tahtanın transpozunu al (satırlar sütun olur) → sola kaydır → geri transpoz
- **Aşağı:** transpoz → sağa kaydır → geri transpoz

Kurallar (`oyun_mantigi.py`) ile ekran (`katla.py`) ayrı dosyalarda. Bu sayede kurallar pencere açmadan test edilebiliyor.

## Yapay zekâ kullanımı

Proje Claude (Anthropic) ile birlikte geliştirildi:

- **Fikir ve kurallar:** Oyunun kurallarını (birleşme önceliği, bir karenin tek hamlede bir kez birleşmesi, yeni karelerin 2/4 oranı) yapay zekâyla netleştirdim.
- **Kod:** Kural dosyası ile ekran dosyasını ayırma fikri ve "tek yön yaz, diğerlerini tahtayı çevirerek elde et" yaklaşımı bu konuşmalarda çıktı.
- **Test ve hata ayıklama:** Testleri yapay zekâyla birlikte yazdım. Ekran görüntüsünü kontrol ederken "oyun bitti" perdesinin Windows'ta okunmadığı görüldü (tkinter'ın yarı saydam deseni Windows'ta düzgün çizilmiyor); perde düz bir kartla değiştirildi.
