<div align="center">

<img src="assets/gorev-yoneticisi.svg" width="96" alt="Görev Yöneticisi simgesi">

# Görev Yöneticisi

**Linux için Windows 11 tarzı görev yöneticisi.**
CPU, bellek, disk, ağ ve GPU kullanımını canlı grafiklerle tek pencerede izleyin.
<kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Esc</kbd> ile açılır.

[![Sürüm](https://img.shields.io/badge/sürüm-1.0.0-2b9ae0?style=flat-square)](CHANGELOG.md)
[![Lisans: GPL-3.0](https://img.shields.io/badge/lisans-GPL--3.0-4da60c?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt5](https://img.shields.io/badge/arayüz-PyQt5-41cd52?style=flat-square&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Platform](https://img.shields.io/badge/platform-Linux-fcc624?style=flat-square&logo=linux&logoColor=black)](#uyumluluk)
[![KDE Plasma](https://img.shields.io/badge/KDE-Plasma-1d99f3?style=flat-square&logo=kde&logoColor=white)](https://kde.org/plasma-desktop/)

<img src="docs/tanitim.png" alt="Görev Yöneticisi tanıtım görseli" width="100%">

[Özellikler](#özellikler) •
[Ekran görüntüleri](#ekran-görüntüleri) •
[Kurulum](#kurulum) •
[Kullanım](#kullanım) •
[Nasıl çalışır](#nasıl-çalışır) •
[Katkı](#katkı)

</div>

---

## Neden?

Linux'taki sistem izleyiciler güçlü ama Windows'tan gelen biri için alışılmadık
görünüyor. Bu proje, Windows 11 Görev Yöneticisi'nin tanıdık düzenini (sol gezinti
çubuğu, kaydırmalı grafikler, ısı renkli işlem listesi) Linux masaüstüne getiriyor.
Kurulumu tek komut, root yetkisi gerektirmiyor ve PyQt5 dışında bağımlılığı yok.

## Özellikler

<table>
<tr>
<td width="50%" valign="top">

### 📋 İşlemler
- Uygulamalar ve arka plan işlemleri ayrı gruplarda
- Uygulama adları ve simgeleri masaüstü kayıtlarından
- CPU, bellek ve disk sütunlarında **ısı renklendirme**
- Başlıkta toplam kullanım yüzdeleri
- Görevi sonlandır, zorla sonlandır, askıya al, sürdür
- Ada, PID'ye veya pencere başlığına göre anlık arama

</td>
<td width="50%" valign="top">

### 📈 Performans
- **CPU**: genel ve mantıksal işlemci başına grafikler, hız, sıcaklık, önbellekler
- **Bellek**: kullanım grafiği, bellek bileşimi çubuğu, takas alanı
- **Disk**: etkin süre, okuma/yazma hızı, yanıt süresi
- **Ağ**: Wi-Fi ve Ethernet, gönderme/alma, SSID, IP, sinyal gücü
- **GPU**: kullanım, ayrılmış ve paylaşılan bellek, sıcaklık, saat hızı, güç

</td>
</tr>
<tr>
<td valign="top">

### ⚙️ Sistem
- **Başlangıç uygulamaları**: tek tıkla etkinleştir / devre dışı bırak
- **Ayrıntılar**: tüm işlemler, öncelik ayarlama, işlem ağacını sonlandırma
- **Hizmetler**: systemd ve SysVinit hizmetlerini başlat, durdur, yeniden başlat

</td>
<td valign="top">

### 🎨 Deneyim
- Koyu ve açık tema
- Ayarlanabilir güncelleme hızı (0,5 sn – 4 sn ya da duraklatılmış)
- Her zaman üstte, varsayılan başlangıç sayfası
- Tek örnek: zaten açıksa pencere öne gelir
- Tamamen Türkçe arayüz

</td>
</tr>
</table>

## Ekran görüntüleri

<table>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/islemler-koyu.png" alt="İşlemler sayfası"><br><sub><b>İşlemler</b>: gruplu liste ve ısı renklendirme</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/performans-cpu-koyu.png" alt="CPU performansı"><br><sub><b>CPU</b>: kullanım, hız ve işlemci bilgileri</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/performans-cekirdekler-koyu.png" alt="Mantıksal işlemciler"><br><sub><b>Mantıksal işlemciler</b>: çekirdek başına grafikler</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/performans-gpu-koyu.png" alt="GPU performansı"><br><sub><b>GPU</b>: kullanım ve GPU belleği</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/performans-bellek-koyu.png" alt="Bellek performansı"><br><sub><b>Bellek</b>: kullanım ve bellek bileşimi</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/performans-ag-koyu.png" alt="Ağ performansı"><br><sub><b>Wi-Fi</b>: gönderme ve alma hızı</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/performans-disk-koyu.png" alt="Disk performansı"><br><sub><b>Disk</b>: etkin süre ve aktarım hızı</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/hizmetler-koyu.png" alt="Hizmetler sayfası"><br><sub><b>Hizmetler</b>: systemd / SysVinit</sub></td>
</tr>
</table>

<details>
<summary><b>☀️ Açık tema ve ayarlar</b></summary>
<br>

<table>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/islemler-acik.png" alt="İşlemler, açık tema"><br><sub>İşlemler</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/performans-cpu-acik.png" alt="CPU, açık tema"><br><sub>CPU</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/ekran-goruntuleri/performans-gpu-acik.png" alt="GPU, açık tema"><br><sub>GPU</sub></td>
<td align="center"><img src="docs/ekran-goruntuleri/ayarlar-koyu.png" alt="Ayarlar"><br><sub>Ayarlar</sub></td>
</tr>
</table>

</details>

## Kurulum

### Gereksinimler

| Paket | Gerekli mi? | Ne için |
| --- | --- | --- |
| Python 3.9+ | Evet | Uygulamanın kendisi |
| `python3-pyqt5` | Evet | Arayüz |
| `wmctrl` | Önerilir | Pencereli uygulamaları "Uygulamalar" grubunda göstermek |
| `iw`, `wireless-tools` | İsteğe bağlı | Wi-Fi SSID'si ve bağlantı hızı |
| `nvidia-smi` | İsteğe bağlı | NVIDIA GPU verileri |

Debian / Ubuntu için:

```bash
sudo apt install python3-pyqt5 wmctrl iw wireless-tools
```

### Kurulum

```bash
git clone https://github.com/Oktobus/gorev-yoneticisi.git
cd gorev-yoneticisi
./kur.sh
```

`kur.sh` uygulamayı menüye ekler ve KDE Plasma'da <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Esc</kbd>
kısayolunu Görev Yöneticisi'ne bağlar. Root yetkisi istemez; her şey kullanıcı dizinine kurulur.

### Kaldırma

```bash
./kur.sh --kaldir
```

## Kullanım

```bash
./gorev-yoneticisi            # uygulamayı başlat
./gorev-yoneticisi --surum    # sürümü göster
```

### Klavye kısayolları

| Kısayol | Eylem |
| --- | --- |
| <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Esc</kbd> | Görev Yöneticisi'ni aç / öne getir |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | Aramaya git |
| <kbd>Ctrl</kbd> + <kbd>1</kbd> … <kbd>6</kbd> | Sayfalar arasında geçiş |
| <kbd>Delete</kbd> | Seçili görevi sonlandır |
| <kbd>F5</kbd> | Hemen yenile |
| <kbd>Esc</kbd> | Aramayı temizle |

> **İpucu:** CPU grafiğine sağ tıklayıp **Grafiği değiştir → Mantıksal işlemciler**
> seçerek her çekirdeği ayrı görebilirsiniz.

## Nasıl çalışır

Görev Yöneticisi veriyi doğrudan Linux çekirdeğinin sunduğu dosyalardan okur.
Ek bir servis ya da arka plan programı çalıştırmaz.

| Kaynak | Veri |
| --- | --- |
| `/proc/stat`, `/sys/devices/system/cpu` | CPU kullanımı, hız, önbellek |
| `/proc/meminfo` | Bellek ve takas alanı |
| `/proc/diskstats`, `/sys/block` | Disk etkinliği ve aktarım hızı |
| `/proc/net/dev`, `/sys/class/net` | Ağ trafiği |
| `/sys/class/drm/card*/device` | AMD GPU kullanımı ve belleği (`amdgpu`) |
| `nvidia-smi` | NVIDIA GPU verileri |
| `/sys/class/hwmon` | CPU ve GPU sıcaklıkları |
| `/proc/[pid]/*` | İşlem başına CPU, bellek, disk |

### Proje yapısı

```
gorev_yoneticisi/
├── ana.py          # Ana pencere, gezinti, tek örnek kontrolü
├── veri.py         # /proc ve /sys okuyucuları
├── performans.py   # Performans sayfası ve kaynak panelleri
├── islemler.py     # İşlemler ve Ayrıntılar sayfaları
├── sayfalar.py     # Başlangıç, Hizmetler, Ayarlar
├── grafik.py       # Kayan grafikler ve çizilmiş simgeler
├── tema.py         # Koyu ve açık tema
└── bicim.py        # Türkçe sayı ve birim biçimlendirme
araclar/
├── kisayol.py          # KDE kısayolunu bağlar / kaldırır
└── ekran_goruntusu.py  # README görsellerini üretir (kişisel bilgileri maskeler)
```

## Uyumluluk

| | Durum |
| --- | --- |
| KDE Plasma 5 (X11) | ✅ Tam destek, Ctrl+Shift+Esc dahil |
| Diğer masaüstleri (GNOME, XFCE…) | ✅ Uygulama çalışır, kısayolu elle atamanız gerekir |
| Wayland | ⚠️ Denenmedi; pencereli uygulama tespiti X11 (`wmctrl`) gerektirir |
| AMD GPU | ✅ `amdgpu` sürücüsü |
| NVIDIA GPU | ✅ Kapalı kaynak sürücü ve `nvidia-smi` ile |
| Intel GPU | ⚠️ Yalnızca bellek bilgisi; kullanım oranı çekirdek tarafından sunulmuyor |
| systemd / SysVinit | ✅ İkisi de |

## Yol haritası

- [ ] İşlem başına GPU kullanımı (`fdinfo` üzerinden)
- [ ] İşlem başına ağ kullanımı
- [ ] Uygulama geçmişi sayfası
- [ ] Kullanıcılar sayfası
- [ ] Debian paketi (`.deb`) ve Flatpak
- [ ] İngilizce arayüz

## Katkı

Hata bildirimleri ve öneriler için bir [issue](../../issues) açabilirsiniz.
Kod katkısı için:

1. Depoyu çatallayın (fork)
2. Yeni bir dal açın: `git switch -c ozellik-adi`
3. Değişikliklerinizi kaydedin ve dalı gönderin
4. Bir pull request açın

README görsellerini yenilemek için `python3 araclar/ekran_goruntusu.py` komutunu
çalıştırın. Betik Wi-Fi adı, IP adresleri, kullanıcı adı ve pencere başlıklarını
görüntülere girmeden önce gizler.

## Lisans

Telif © 2026 [Oktobus](https://github.com/Oktobus). [GNU GPL v3](LICENSE) ya da sonraki
bir sürümü ile lisanslanmıştır, [ek atıf şartıyla](ATIF.md).

Kısaca:

- ✅ Kullanabilir, değiştirebilir, ticari amaçla bile dağıtabilirsiniz.
- 🔓 Türettiğiniz çalışmayı da **GPL-3.0 ile açık kaynak** olarak yayınlamalısınız.
- 🏷️ **Oktobus'u kaynak göstermeli** ve bu depoya bağlantı vermelisiniz
  (ayrıntılar [ATIF.md](ATIF.md) dosyasında).

### Ticari marka notu

Bu proje bağımsız bir açık kaynak projesidir; Microsoft ile bağlantılı değildir,
Microsoft tarafından desteklenmez ya da onaylanmaz. Windows ve Windows 11, Microsoft
Corporation'ın ticari markalarıdır ve burada yalnızca arayüzün hangi tasarımdan
esinlendiğini anlatmak için anılmıştır. Projede Microsoft'a ait kod, simge, logo, yazı
tipi ya da görsel kullanılmamıştır; tüm kod ve simgeler sıfırdan yazılmıştır.

---

<div align="center">

### English

**Görev Yöneticisi** is a Windows 11 style task manager for Linux (KDE Plasma),
written in Python and PyQt5, licensed under GPL-3.0-or-later with an attribution
requirement ([ATIF.md](ATIF.md)). Not affiliated with Microsoft. It shows processes with heat-map coloring and live
CPU, memory, disk, network and GPU (AMD and NVIDIA) graphs, and binds itself to
<kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>Esc</kbd>. The interface is in Turkish.

Projeyi beğendiyseniz ⭐ vermeyi unutmayın!

</div>
