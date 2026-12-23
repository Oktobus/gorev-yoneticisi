<p align="center">
  <img src="assets/gorev-yoneticisi.svg" alt="Görev Yöneticisi simgesi" width="96">
</p>

<h1 align="center">Görev Yöneticisi</h1>

<p align="center">Linux için, Windows 11 Görev Yöneticisi düzeninde bir işlem ve sistem kaynağı izleme uygulaması.</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/lisans-GPL--3.0--or--later-blue" alt="Lisans: GPL-3.0-or-later"></a>
</p>

<p align="center">
  <img src="docs/tanitim.png" alt="Görev Yöneticisi işlemler ve CPU ekranları" width="100%">
</p>

## Genel bakış

Görev Yöneticisi, çalışan işlemleri ve CPU, bellek, disk, ağ ve GPU kullanımını gösteren bir masaüstü uygulamasıdır. Arayüz, Windows 11 Görev Yöneticisi'nin düzenini örnek alır: solda gezinti çubuğu, sağda işlem listesi veya kaynak grafikleri bulunur.

Python ve PyQt5 ile yazılmıştır. Veriler doğrudan Linux çekirdeğinin sunduğu `/proc` ve `/sys` dosyalarından okunur; ek bir servis veya arka plan programı çalıştırılmaz. Uygulamayı çalıştırmak için root yetkisi gerekmez.

`kur.sh` betiği uygulamayı kullanıcının uygulama menüsüne ekler ve KDE Plasma'da <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> kısayolunu uygulamaya bağlar. Arayüz Türkçedir.

## Özellikler

### İşlemler

- İşlemler "Uygulamalar" (penceresi olanlar) ve "Arka plan işlemleri" olarak iki grupta listelenir. Aynı programa ait işlemler tek satırda toplanır ve açılarak tek tek görülebilir.
- Uygulama adları ve simgeleri sistemdeki `.desktop` kayıtlarından alınır.
- CPU, bellek ve disk sütunları değere göre renklendirilir. Sütun başlıklarında sistem genelindeki toplam kullanım yüzdesi gösterilir.
- Sağ tık menüsünden görevi sonlandırma, zorla sonlandırma, askıya alma, sürdürme ve dosya konumunu açma işlemleri yapılabilir.
- Arama kutusu ada, PID'ye ve pencere başlığına göre filtreler.

### Performans

- **CPU:** kullanım grafiği, mantıksal işlemci başına grafikler, ortalama hız, işlem, iş parçacığı ve tanıtıcı sayıları, çalışma süresi, önbellek boyutları, sıcaklık.
- **Bellek:** kullanım grafiği, bellek bileşimi çubuğu, kullanılabilir, önbellek, paylaşılan ve takas alanı değerleri.
- **Disk:** fiziksel disk başına etkin süre ve aktarım hızı grafikleri, okuma ve yazma hızı, ortalama yanıt süresi, kapasite ve bağlama noktaları.
- **Ağ:** fiziksel ağ bağdaştırıcısı başına gönderme ve alma grafiği; Wi-Fi için SSID, sinyal gücü ve bağlantı hızı; IPv4 ve IPv6 adresleri.
- **GPU:** kullanım, ayrılmış ve paylaşılan GPU belleği grafikleri, sıcaklık, saat hızı ve güç tüketimi.

Grafikler son 60 saniyeyi gösterir. Performans verileri, sayfa açık olmasa da arka planda toplanmaya devam eder.

### Diğer sayfalar

- **Başlangıç uygulamaları:** `~/.config/autostart` ve `/etc/xdg/autostart` içindeki girdileri listeler; girdiler etkinleştirilebilir veya devre dışı bırakılabilir. Değişiklik yalnızca kullanıcının kendi `autostart` klasörüne yazılır.
- **Ayrıntılar:** tüm işlemlerin düz listesi; kullanıcı adı, iş parçacığı sayısı ve komut satırı sütunları. Sağ tık menüsünden öncelik ayarlanabilir ve işlem ağacı sonlandırılabilir.
- **Hizmetler:** systemd veya SysVinit hizmetlerini listeler; hizmetler başlatılabilir, durdurulabilir veya yeniden başlatılabilir.
- **Ayarlar:** koyu veya açık tema, güncelleme hızı (0,5 sn, 1 sn, 4 sn veya duraklatılmış), varsayılan başlangıç sayfası, her zaman üstte, kapatınca arka planda kalma.

Uygulama tek örnek çalışır. Zaten çalışıyorken yeniden başlatılırsa yeni pencere açılmaz: pencere gizliyse ya da arkadaysa öne gelir, zaten öndeyse gizlenir. Bu yüzden <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> aynı zamanda aç/kapat tuşudur.

Pencere kapatıldığında süreç varsayılan olarak arka planda kalır. Bir sonraki açılış PyQt5 yeniden yüklenmeden, yaklaşık 10–40 ms içinde olur. Gizliyken işlem listesi güncellenmez, yalnızca performans grafiklerinin geçmişi tutulur. Tamamen çıkmak için <kbd>Ctrl</kbd>+<kbd>Q</kbd> kullanılır. Bu davranış **Ayarlar → Kapatınca arka planda kal** seçeneğiyle kapatılabilir.

## Ekran görüntüleri

Görüntüler Debian 12, KDE Plasma 5.27 (X11), AMD Ryzen 7 5700U ve tümleşik AMD Radeon grafik birimi olan bir bilgisayarda, 1200×780 boyutundaki pencerede alınmıştır. Wi-Fi ağ adı, IP adresleri, kullanıcı adı ve pencere başlıkları görüntüler alınmadan önce `araclar/ekran_goruntusu.py` betiği tarafından değiştirilmiştir.

<table>
<tr>
<td width="50%" valign="top"><b>İşlemler</b><br><img src="docs/ekran-goruntuleri/islemler-koyu.png" alt="İşlemler" width="100%"><br><sub>Gruplanmış işlem listesi ve renklendirilmiş kullanım sütunları</sub></td>
<td width="50%" valign="top"><b>Performans · CPU</b><br><img src="docs/ekran-goruntuleri/performans-cpu-koyu.png" alt="Performans · CPU" width="100%"><br><sub>Kullanım grafiği ve işlemci bilgileri</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><b>Performans · Mantıksal işlemciler</b><br><img src="docs/ekran-goruntuleri/performans-cekirdekler-koyu.png" alt="Performans · Mantıksal işlemciler" width="100%"><br><sub>Mantıksal işlemci başına kullanım grafikleri</sub></td>
<td width="50%" valign="top"><b>Performans · GPU</b><br><img src="docs/ekran-goruntuleri/performans-gpu-koyu.png" alt="Performans · GPU" width="100%"><br><sub>Kullanım, ayrılmış ve paylaşılan GPU belleği</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><b>Performans · Bellek</b><br><img src="docs/ekran-goruntuleri/performans-bellek-koyu.png" alt="Performans · Bellek" width="100%"><br><sub>Bellek kullanımı ve bellek bileşimi</sub></td>
<td width="50%" valign="top"><b>Performans · Wi-Fi</b><br><img src="docs/ekran-goruntuleri/performans-ag-koyu.png" alt="Performans · Wi-Fi" width="100%"><br><sub>Gönderme ve alma hızı, bağlantı bilgileri</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><b>Performans · Disk</b><br><img src="docs/ekran-goruntuleri/performans-disk-koyu.png" alt="Performans · Disk" width="100%"><br><sub>Etkin süre ve disk aktarım hızı</sub></td>
<td width="50%" valign="top"><b>Hizmetler</b><br><img src="docs/ekran-goruntuleri/hizmetler-koyu.png" alt="Hizmetler" width="100%"><br><sub>SysVinit hizmet listesi</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><b>İşlemler · Açık tema</b><br><img src="docs/ekran-goruntuleri/islemler-acik.png" alt="İşlemler · Açık tema" width="100%"><br><sub>Açık temada işlem listesi</sub></td>
<td width="50%" valign="top"><b>Performans · CPU · Açık tema</b><br><img src="docs/ekran-goruntuleri/performans-cpu-acik.png" alt="Performans · CPU · Açık tema" width="100%"><br><sub>Açık temada CPU sayfası</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><b>Performans · GPU · Açık tema</b><br><img src="docs/ekran-goruntuleri/performans-gpu-acik.png" alt="Performans · GPU · Açık tema" width="100%"><br><sub>Açık temada GPU sayfası</sub></td>
<td width="50%" valign="top"><b>Ayarlar</b><br><img src="docs/ekran-goruntuleri/ayarlar-koyu.png" alt="Ayarlar" width="100%"><br><sub>Tema, güncelleme hızı ve pencere seçenekleri</sub></td>
</tr>
</table>

## Kurulum ve kullanım

### Gereksinimler

| Bileşen | Durum | Kullanım amacı |
| --- | --- | --- |
| Python 3.9 veya üstü | Gerekli | Uygulama (Python 3.11 ile denenmiştir) |
| PyQt5 (`python3-pyqt5`) | Gerekli | Arayüz |
| `wmctrl` | İsteğe bağlı | Penceresi olan işlemleri "Uygulamalar" grubunda göstermek |
| `iw`, `wireless-tools` (`iwgetid`) | İsteğe bağlı | Wi-Fi ağ adı ve bağlantı hızı |
| `nvidia-smi` | İsteğe bağlı | NVIDIA GPU verileri |
| `pkexec` | İsteğe bağlı | Başka kullanıcılara ait işlemleri sonlandırmak, SysVinit hizmetlerini yönetmek |

Debian ve Ubuntu için:

```bash
sudo apt install python3-pyqt5 wmctrl iw wireless-tools
```

### Kurulum

```bash
git clone https://github.com/Oktobus/gorev-yoneticisi.git
cd gorev-yoneticisi
./kur.sh
```

`kur.sh` şunları yapar:

1. `~/.local/share/applications/gorev-yoneticisi.desktop` dosyasını oluşturur; uygulama menüde görünür.
2. `~/.config/autostart/gorev-yoneticisi.desktop` dosyasını oluşturur; uygulama oturum açılışında pencere göstermeden (`--arka-plan`) başlar, böylece kısayola ilk basış da anında açılır. İstenmiyorsa `./kur.sh --otobaslatma-yok` ile kurulur.
3. KDE'nin kısayol servisine (`kglobalaccel`) D-Bus üzerinden bağlanır ve <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> kısayolunu bu menü kaydına atar.

Betik root yetkisi istemez ve kullanıcı dizini dışında bir dosyaya yazmaz. Uygulama depo klasöründen çalıştığı için klasör taşınırsa `./kur.sh` yeniden çalıştırılmalıdır.

### Kaldırma

```bash
./kur.sh --kaldir
```

Kısayol kaldırılır, menü kaydı ve otomatik başlatma girdisi silinir. Ayarlar `~/.config/Oktobus/GorevYoneticisi.conf` dosyasında kalır.

### Kullanım

```bash
./gorev-yoneticisi
```

```bash
./gorev-yoneticisi --surum
```

| Seçenek | İşlev |
| --- | --- |
| *(seçeneksiz)* | Çalışmıyorsa başlatır; çalışıyorsa pencereyi açar ya da gizler |
| `--goster` | Pencereyi her durumda öne getirir |
| `--arka-plan` | Pencere göstermeden arka planda başlatır |

| Kısayol | İşlev |
| --- | --- |
| <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Esc</kbd> | Pencereyi açar; öndeyse gizler (`kur.sh` sonrası, KDE Plasma; soldaki ve sağdaki tuşlarla) |
| <kbd>Ctrl</kbd>+<kbd>Q</kbd> | Uygulamadan tamamen çıkar |
| <kbd>Ctrl</kbd>+<kbd>F</kbd> | Arama kutusuna geçer |
| <kbd>Ctrl</kbd>+<kbd>1</kbd> … <kbd>Ctrl</kbd>+<kbd>6</kbd> | Sayfalar arasında geçiş yapar |
| <kbd>Delete</kbd> | İşlemler ve Ayrıntılar sayfasında seçili görevi sonlandırır |
| <kbd>F5</kbd> | Verileri hemen yeniler |
| <kbd>Esc</kbd> | Arama kutusunu temizler |

CPU grafiğine sağ tıklayıp **Grafiği değiştir → Mantıksal işlemciler** seçildiğinde her mantıksal işlemci ayrı grafikte gösterilir.

## Nasıl çalışır

| Kaynak | Okunan veri |
| --- | --- |
| `/proc/stat`, `/sys/devices/system/cpu` | CPU kullanımı, hız, önbellek bilgisi |
| `/proc/loadavg`, `/proc/sys/fs/file-nr`, `/proc/uptime` | İş parçacığı ve tanıtıcı sayıları, çalışma süresi |
| `/proc/meminfo` | Bellek ve takas alanı |
| `/proc/diskstats`, `/sys/block`, `/proc/mounts` | Disk etkinliği, aktarım hızı, bağlama noktaları |
| `/proc/net/dev`, `/sys/class/net`, `/proc/net/wireless` | Ağ trafiği, bağdaştırıcı ve sinyal bilgisi |
| `/sys/class/drm/card*/device` | AMD GPU kullanımı ve belleği (`amdgpu` sürücüsü) |
| `nvidia-smi` | NVIDIA GPU verileri |
| `/sys/class/hwmon` | CPU ve GPU sıcaklığı, GPU saat hızı ve güç |
| `/proc/[pid]/stat`, `statm`, `io`, `cmdline` | İşlem başına CPU, bellek, disk ve komut satırı |
| `wmctrl -lp` | Penceresi olan işlemler |
| `systemctl` veya `service --status-all` | Hizmet listesi |

İşlem başına bellek değeri, yerleşik bellekten (RSS) paylaşılan sayfalar çıkarılarak hesaplanır.

## Proje yapısı

```
gorev-yoneticisi              Başlatıcı betik
kur.sh                        Menü kaydı ve kısayol kurulumu
gorev_yoneticisi/
├── ana.py                    Ana pencere, gezinti, tek örnek ve aç/kapat denetimi
├── x11.py                    Etkin pencereyi X11'den okur
├── veri.py                   /proc ve /sys okuyucuları
├── performans.py             Performans sayfası
├── islemler.py               İşlemler ve Ayrıntılar sayfaları
├── sayfalar.py               Başlangıç uygulamaları, Hizmetler, Ayarlar
├── grafik.py                 Grafik bileşenleri ve çizilmiş simgeler
├── tema.py                   Koyu ve açık tema
└── bicim.py                  Sayı ve birim biçimlendirme
araclar/
├── kisayol.py                KDE kısayolunu bağlar veya kaldırır
└── ekran_goruntusu.py        README görsellerini üretir
assets/gorev-yoneticisi.svg   Uygulama simgesi
docs/                         Tanıtım görseli ve ekran görüntüleri
```

## Geliştirme

Uygulama derleme adımı olmadan, depo klasöründen çalıştırılır:

```bash
./gorev-yoneticisi
```

Sözdizimi denetimi için:

```bash
python3 -m py_compile gorev_yoneticisi/*.py araclar/*.py
```

README görsellerini yeniden üretmek için:

```bash
python3 araclar/ekran_goruntusu.py
```

Betik, uygulamayı açar, grafiklerin dolması için yaklaşık 50 saniye bekler ve görüntüleri `docs/` klasörüne kaydeder. Wi-Fi ağ adı, IP adresleri, kullanıcı adı, ev dizini yolları ve pencere başlıkları kaydedilmeden önce değiştirilir. Görüntüde yer almaması istenen işlemler `GIZLE` ortam değişkeniyle virgülle ayrılarak verilebilir.

## Sınırlamalar

- Uygulama yalnızca Debian 12, KDE Plasma 5.27 ve X11 oturumunda denenmiştir.
- Kısayol kurulumu yalnızca KDE Plasma için yapılır. Diğer masaüstü ortamlarında kısayol, ortamın kendi ayarlarından elle atanmalıdır.
- Sağdaki <kbd>Ctrl</kbd> ve <kbd>Shift</kbd> tuşları klavye ayarlarında düzen değiştirmeye atanmışsa (`grp:rctrl_rshift_toggle`) kısayol sağ tuşlarla çalışmaz. Debian bu seçeneği bazı kurulumlarda `/etc/default/keyboard` dosyasında varsayılan olarak açar. `kur.sh` bu durumda uyarı verir. Seçenek **Sistem Ayarları → Giriş Aygıtları → Klavye → Gelişmiş** bölümünden kaldırılabilir.
- Penceresi olan işlemlerin tespiti `wmctrl` aracına, dolayısıyla X11'e dayanır. Wayland oturumunda denenmemiştir.
- NVIDIA desteği `nvidia-smi` çıktısına dayanır ve NVIDIA donanımında denenmemiştir. Intel GPU'larda kullanım oranı okunmaz.
- İşlem başına GPU ve ağ kullanımı gösterilmez.
- Disk sütunu `/proc/[pid]/io` dosyasından okunur. Root yetkisi olmadan bu dosya yalnızca kullanıcının kendi işlemleri için okunabilir; diğer işlemlerde değer 0 görünür.
- Başka kullanıcılara ait işlemleri sonlandırmak ve hizmetleri yönetmek yetki ister; uygulama bu durumlarda `pkexec` veya polkit üzerinden parola sorar.
- Arayüz yalnızca Türkçedir.

### Ticari markalar

Bu proje Microsoft ile bağlantılı değildir ve Microsoft tarafından desteklenmez. Windows ve Windows 11, Microsoft Corporation'ın ticari markalarıdır; burada yalnızca arayüzün esinlendiği tasarımı belirtmek için anılmıştır. Projede Microsoft'a ait kod, simge, logo, yazı tipi veya görsel kullanılmamıştır.

---

## Katkı

Hata bildirimi ve öneriler için issue açabilirsiniz. Pull request göndermeden önce değişikliği kısaca bir issue'da yazmanız iyi olur.

## Lisans

Proje [GNU GPL v3 veya sonrası](LICENSE) (GPL-3.0-or-later) lisansıyla yayınlanmıştır. Telif hakkı © 2026 Oktobus. Kısaca:

- Kişisel veya ticari amaçla kullanabilir, değiştirebilir ve dağıtabilirsiniz.
- Kaynak göstermeniz gerekir: telif bildirimini ve [`NOTICE`](NOTICE) dosyasını koruyun, özgün yazara ve bu depoya atıf yapın.
- Değiştirdiğiniz sürümü dağıtıyorsanız, değiştirilmiş hâlin tam kaynak kodunu aynı lisansla (GPL-3.0-or-later) sunmanız ve sürümün değiştirildiğini belirtmeniz gerekir.
- Yazılımı değiştirmeden ya da yalnızca kendi kullanımınız için değiştirerek çalıştırıyorsanız bir şey yayınlamanız gerekmez.

Ek şartlar ve bağımlılıklar için [`NOTICE`](NOTICE) dosyasına bakın.

Atıf örneği: *"Görev Yöneticisi tabanlıdır, © Oktobus, https://github.com/Oktobus/gorev-yoneticisi (GPL-3.0)"*

Bu bölüm yalnızca bir özettir. Bağlayıcı metin, [`LICENSE`](LICENSE) dosyasındaki GNU GPL v3 metni ve [`NOTICE`](NOTICE) dosyasındaki ek şartlardır.
