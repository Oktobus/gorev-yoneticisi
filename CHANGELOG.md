# Değişiklik günlüğü

Bu projedeki önemli değişiklikler bu dosyada tutulur.
Sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/) kurallarına uyar.

## [Yayımlanmamış]

### Değiştirilenler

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
