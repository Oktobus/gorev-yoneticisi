# Görev Yöneticisi

KDE Plasma (Linux) için Windows 11 Görev Yöneticisi görünümünde bir sistem izleyici.
Ctrl+Shift+Esc ile açılır.

## Sayfalar

- **İşlemler**: Uygulamalar ve arka plan işlemleri gruplanmış olarak listelenir.
  CPU, bellek ve disk sütunları kullanıma göre renklenir. Başlıkta toplam yüzdeler
  görünür. Sağ tıklayarak görevi sonlandırabilir, askıya alabilir ya da dosya
  konumunu açabilirsiniz.
- **Performans**: CPU, bellek, diskler, ağ (Wi-Fi/Ethernet) ve GPU için 60 saniyelik
  canlı grafikler ve ayrıntılı değerler gösterilir.
  - CPU: kullanım, hız, işlem/iş parçacığı/tanıtıcı sayısı, çalışma süresi, önbellekler,
    sıcaklık. Grafiğe sağ tıklayıp *Mantıksal işlemciler* görünümüne geçebilirsiniz.
  - Bellek: kullanım grafiği, bellek bileşimi çubuğu, takas alanı, önbellek.
  - Disk: etkin süre, okuma/yazma hızı, yanıt süresi, kapasite.
  - Ağ: gönderme/alma hızı, SSID, IP adresleri, sinyal gücü, bağlantı hızı.
  - GPU: kullanım, ayrılmış ve paylaşılan GPU belleği, sıcaklık, saat hızı, güç
    (AMD için `amdgpu` sysfs, NVIDIA için `nvidia-smi`).
- **Başlangıç uygulamaları**: Oturum açılışında başlayan uygulamaları etkinleştirme ve
  devre dışı bırakma.
- **Ayrıntılar**: Tüm işlemlerin düz listesi; öncelik ayarlama, işlem ağacını sonlandırma.
- **Hizmetler**: systemd ya da SysVinit hizmetlerini listeleme, başlatma, durdurma.
- **Ayarlar**: Koyu/açık tema, güncelleme hızı, her zaman üstte, varsayılan sayfa.

## Kurulum

Gerekenler: Python 3, PyQt5 (`python3-pyqt5`), isteğe bağlı olarak `wmctrl` ve `iw`.

```bash
./kur.sh
```

Betik, uygulama menüsüne bir kısayol ekler ve Ctrl+Shift+Esc tuşlarını Görev
Yöneticisi'ne bağlar. Kaldırmak için:

```bash
./kur.sh --kaldir
```

Elle çalıştırmak için:

```bash
./gorev-yoneticisi
```

## Klavye kısayolları

| Kısayol | Eylem |
| --- | --- |
| Ctrl+F | Aramaya git |
| Ctrl+1 … Ctrl+6 | Sayfalar arasında geçiş |
| Delete | Seçili görevi sonlandır |
| F5 | Hemen yenile |

Telif © 2026 Oktobus
