# Değişiklik günlüğü

Bu projedeki önemli değişiklikler bu dosyada tutulur.
Sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/) kurallarına uyar.

## [Yayımlanmamış]

### Eklenenler

- <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> aç/kapat tuşu oldu: pencere öndeyse gizlenir,
  gizliyse ya da arkadaysa öne gelir.
- Kapatınca arka planda kalma (varsayılan açık, Ayarlar'dan kapatılabilir) ve tamamen çıkmak
  için <kbd>Ctrl</kbd>+<kbd>Q</kbd>.
- `--arka-plan` ve `--goster` seçenekleri; `kur.sh` oturum açılışında uygulamayı arka planda
  başlatır (`--otobaslatma-yok` ile kapatılabilir).
- `kur.sh`, sağ Ctrl + sağ Shift düzen değiştirmeye atanmışsa uyarı verir.

### Düzeltilenler

- Kısayol betiği kısayolu yalnızca kaydetmekle kalmayıp etkinleştiriyor.
- Tek örnek iletisi, istemci yazıp hemen çıktığında kaybolabiliyordu.

### Değiştirilenler

- Uygulama çalışırken başlatıcı PyQt5 yüklemeden yalnızca yerel sokete ileti gönderir;
  pencere yaklaşık 10–40 ms içinde açılır ya da gizlenir.
- Menü kaydında `StartupNotify` kapatıldı; gizleme sırasında imleçte bekleme animasyonu çıkmaz.
- Ek lisans şartları `ATIF.md` dosyasından `NOTICE` dosyasına taşındı; GPLv3 madde 7(c)
  kapsamında değişiklik belirtme şartı eklendi.
- README bölüm düzeni yeniden yazıldı; sınırlamalar ve ekran görüntülerinin alındığı
  ortam belirtildi.
- Tanıtım görselindeki metin güncellendi.

## [1.0.0] - 2026-12-22

İlk sürüm.

### Eklenenler

- GPL-3.0-or-later lisansı ve GPLv3 madde 7(b) kapsamında atıf şartı.
- **İşlemler** sayfası: uygulamalar ve arka plan işlemleri gruplu listelenir, CPU,
  bellek ve disk sütunları kullanıma göre renklenir, başlıkta toplam yüzdeler görünür.
- **Performans** sayfası: CPU (genel ve mantıksal işlemci görünümü), bellek, disk,
  Wi-Fi/Ethernet ve GPU için 60 saniyelik grafikler.
- AMD (`amdgpu`) ve NVIDIA (`nvidia-smi`) GPU desteği: kullanım, ayrılmış ve paylaşılan
  bellek, sıcaklık, saat hızı, güç.
- **Başlangıç uygulamaları**, **Ayrıntılar**, **Hizmetler** (systemd ve SysVinit) ve
  **Ayarlar** sayfaları.
- Koyu ve açık tema, güncelleme hızı seçimi, her zaman üstte seçeneği.
- Görevi sonlandırma, zorla sonlandırma, askıya alma, öncelik ayarlama.
- Tek örnek çalışma: uygulama zaten açıksa pencere öne getirilir.
- `kur.sh` ile menü kaydı ve KDE Plasma'da Ctrl+Shift+Esc kısayolu.

[Yayımlanmamış]: https://github.com/Oktobus/gorev-yoneticisi/compare/v1.0.0...main
[1.0.0]: https://github.com/Oktobus/gorev-yoneticisi/releases/tag/v1.0.0
