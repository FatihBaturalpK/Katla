# Savunma notları (Fatih için)

Hocanın ana ölçütü: kodu anlayıp anlatabilmek. Sunumdan önce bunları bir kez oku, sonra `oyun_mantigi.py`'yi açıp her fonksiyonu kendi cümlenle anlat.

## Sunum sırası (3-4 dakika)

1. `python katla.py` ile oyunu aç, birkaç hamle oyna, bir birleşme göster, Z ile geri al.
2. `oyun_mantigi.py` → `satiri_sola_kaydir`: oyunun kalbi bu fonksiyon de, `[2, 2, 2, 2] → [4, 4, 0, 0]` örneğini anlat.
3. `tahtayi_kaydir`: diğer üç yönü tahtayı çevirerek elde ettiğini anlat (ters çevirme ve transpoz).
4. `python -m unittest -v` çalıştır, 22 testin geçtiğini göster.
5. Yapay zekâyı nasıl kullandığını anlat (README'nin son bölümü).

## Sorulabilecek sorular

**Tahtayı nasıl tutuyorsun?**
4 satırlık bir liste, her satır 4 sayılık bir liste. 0 boş kare demek.

**Bir satır nasıl kayıyor?**
Önce 0'ları atıyorum. Sonra soldan bakıyorum: bu sayı ile sonraki aynıysa ikisini birleştirip (×2) puana ekliyorum ve ikisini de atlıyorum (`i += 2`). Aynı değilse sayıyı olduğu gibi koyup bir ilerliyorum (`i += 1`). Sonunda satırı 0'larla 4'e tamamlıyorum.

**Neden `[2, 2, 2, 2]` 8 olmuyor da `[4, 4]` oluyor?**
Birleşen iki kareyi birden atladığım için yeni oluşan 4 aynı hamlede tekrar birleşmeye girmiyor. Oyunun kuralı da bu: bir kare bir hamlede bir kez birleşir.

**Sağa, yukarı, aşağı için ayrı kod yazdın mı?**
Hayır. Sağ: satırı ters çevir, sola kaydır, geri çevir. Yukarı: transpoz al (satırlar sütun olur), sola kaydır, geri transpoz. Aşağı: transpoz + sağa. Transpozu `zip(*tahta)` yapıyor.

**Yeni kare nereye, hangi sayıyla geliyor?**
Boş kareleri listeliyorum, `random.choice` ile birini seçiyorum. `random.random() < 0.1` ise 4, değilse 2 koyuyorum. Yani %10 ihtimalle 4.

**Hiçbir şey kaymazsa ne oluyor?**
Kaydırdıktan sonraki tahta öncekiyle aynıysa (`yeni == self.tahta`) hamle sayılmıyor, yeni kare gelmiyor.

**Oyunun bittiğini nasıl anlıyorsun?**
`hamle_var_mi`: boş kare varsa oyun sürer. Boş kare yoksa her karenin sağına ve altına bakıyorum; aynı sayı varsa birleşebilir, oyun sürer. Hiçbiri yoksa oyun biter.

**Geri alma nasıl çalışıyor?**
Her geçerli hamleden önce tahtanın kopyasını ve puanı `gecmis` listesine ekliyorum. Geri alınca listenin sonundakini çıkarıp (`pop`) geri koyuyorum. Liste 20'yi geçince en eskiyi siliyorum.

**Neden tahtanın kopyasını alıyorsun (`satir[:]`)?**
Liste kopyalanmazsa eski kayıt ile yeni tahta aynı listeyi gösterir; tahta değişince geçmiş de değişir ve geri alma bozulur.

**Kurallarla ekranı neden ayrı dosyaya koydun?**
Kuralları pencere açmadan test edebilmek için. Testler sadece `oyun_mantigi.py`'yi kullanıyor.

**Testler neyi kontrol ediyor?**
Birleşme kuralları, dört yön, puan, geri alma, kazanma, oyun sonu, yeni karelerin ~%10'unun 4 gelmesi ve 300 rastgele oyunda kuralların hiç bozulmaması (her hamlede tahtadaki toplam sadece yeni gelen 2 ya da 4 kadar artmalı).

**Yuvarlak köşeleri nasıl çizdin?**
tkinter'da hazır yuvarlak dikdörtgen yok; köşe noktalarını verip `create_polygon(..., smooth=True)` ile yumuşatıyorum.

**En iyi puan nerede saklanıyor?**
Oyun klasöründeki `en_iyi.json` dosyasında. Dosya yoksa ya da bozuksa 0'dan başlıyor.
