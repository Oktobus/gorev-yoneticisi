# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""Sistem verilerini /proc ve /sys üzerinden okuyan toplayıcılar.

Harici bağımlılık yoktur; yalnızca Linux çekirdeğinin sunduğu dosyalar okunur.
"""

import os
import pwd
import re
import socket
import subprocess
import time

SAYFA = os.sysconf("SC_PAGE_SIZE")
TIK = os.sysconf("SC_CLK_TCK")


def oku(yol, varsayilan=""):
    try:
        with open(yol, "r", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return varsayilan


def oku_sayi(yol, varsayilan=None):
    try:
        return int(oku(yol).split()[0])
    except (ValueError, IndexError):
        return varsayilan


def komut(argv, zaman_asimi=2):
    try:
        return subprocess.run(argv, capture_output=True, text=True,
                              timeout=zaman_asimi).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


# --------------------------------------------------------------------------- CPU

class Islemci:
    def __init__(self):
        self.ad = "İşlemci"
        bilgi = oku("/proc/cpuinfo")
        m = re.search(r"model name\s*:\s*(.+)", bilgi)
        if m:
            self.ad = m.group(1).strip()
        cekirdekler = set()
        yuvalar = set()
        fiz = None
        for blok in bilgi.split("\n\n"):
            c = re.search(r"core id\s*:\s*(\d+)", blok)
            p = re.search(r"physical id\s*:\s*(\d+)", blok)
            if c:
                fiz = p.group(1) if p else "0"
                cekirdekler.add((fiz, c.group(1)))
                yuvalar.add(fiz)
        self.mantiksal = os.cpu_count() or 1
        self.cekirdek = len(cekirdekler) or self.mantiksal
        self.yuva = len(yuvalar) or 1
        bayraklar = re.search(r"flags\s*:\s*(.+)", bilgi)
        bayraklar = bayraklar.group(1).split() if bayraklar else []
        if "svm" in bayraklar or "vmx" in bayraklar:
            self.sanallastirma = "Destekleniyor"
        else:
            self.sanallastirma = "Desteklenmiyor"
        self.max_hiz = (oku_sayi("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq") or 0) / 1e6
        self.min_hiz = (oku_sayi("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_min_freq") or 0) / 1e6
        self.onbellek = {}
        kok = "/sys/devices/system/cpu/cpu0/cache"
        if os.path.isdir(kok):
            for ad in sorted(os.listdir(kok)):
                if not ad.startswith("index"):
                    continue
                seviye = oku(f"{kok}/{ad}/level")
                tur = oku(f"{kok}/{ad}/type")
                boyut = oku(f"{kok}/{ad}/size")
                paylasim = oku(f"{kok}/{ad}/shared_cpu_list")
                adet = _liste_sayisi(paylasim) or 1
                kb = _kb(boyut)
                # Toplam boyut = çekirdek başına boyut × (mantıksal / paylaşan)
                toplam = kb * max(1, self.mantiksal // adet)
                anahtar = f"L{seviye}"
                if tur == "Instruction":
                    anahtar += "i"
                self.onbellek[anahtar] = self.onbellek.get(anahtar, 0) + toplam
        self._onceki = None
        self.kullanim = 0.0
        self.cekirdek_kullanim = [0.0] * self.mantiksal
        self.hiz = 0.0
        self.sicaklik = None
        self._sicaklik_yolu = _hwmon_bul(("k10temp", "coretemp", "zenpower", "cpu_thermal"))

    def guncelle(self):
        satirlar = oku("/proc/stat").splitlines()
        simdi = []
        for s in satirlar:
            if not s.startswith("cpu"):
                break
            p = s.split()
            degerler = list(map(int, p[1:]))
            bos = degerler[3] + (degerler[4] if len(degerler) > 4 else 0)
            simdi.append((sum(degerler), bos))
        if self._onceki and len(self._onceki) == len(simdi):
            oranlar = []
            for (t1, b1), (t0, b0) in zip(simdi, self._onceki):
                dt = t1 - t0
                oranlar.append(0.0 if dt <= 0 else max(0.0, min(100.0, 100.0 * (1 - (b1 - b0) / dt))))
            self.kullanim = oranlar[0]
            self.cekirdek_kullanim = oranlar[1:]
        self._onceki = simdi
        hizlar = []
        for i in range(self.mantiksal):
            h = oku_sayi(f"/sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq")
            if h:
                hizlar.append(h)
        self.hiz = (sum(hizlar) / len(hizlar) / 1e6) if hizlar else 0.0
        if self._sicaklik_yolu:
            t = oku_sayi(self._sicaklik_yolu + "/temp1_input")
            self.sicaklik = t / 1000 if t is not None else None

    @staticmethod
    def sayaclar():
        """İşlem, iş parçacığı ve tanıtıcı sayıları ile çalışma süresi."""
        islem = sum(1 for d in os.listdir("/proc") if d.isdigit())
        yuk = oku("/proc/loadavg").split()
        parcacik = int(yuk[3].split("/")[1]) if len(yuk) > 3 else 0
        tanitici = oku_sayi("/proc/sys/fs/file-nr") or 0
        sure = float(oku("/proc/uptime", "0").split()[0])
        return islem, parcacik, tanitici, sure


def _liste_sayisi(metin):
    adet = 0
    for parca in metin.split(","):
        if "-" in parca:
            a, b = parca.split("-")
            adet += int(b) - int(a) + 1
        elif parca.strip():
            adet += 1
    return adet


def _kb(boyut):
    m = re.match(r"(\d+)\s*([KMG]?)", boyut or "")
    if not m:
        return 0
    n = int(m.group(1))
    return n * {"": 1 / 1024, "K": 1, "M": 1024, "G": 1024 * 1024}[m.group(2)]


def _hwmon_bul(adlar):
    kok = "/sys/class/hwmon"
    if not os.path.isdir(kok):
        return None
    for d in sorted(os.listdir(kok)):
        if oku(f"{kok}/{d}/name") in adlar:
            return f"{kok}/{d}"
    return None


# ------------------------------------------------------------------------ Bellek

class Bellek:
    def __init__(self):
        self.ad = "Bellek"
        self.toplam = 0
        self.guncelle()

    def guncelle(self):
        m = {}
        for s in oku("/proc/meminfo").splitlines():
            p = s.split()
            if len(p) >= 2:
                m[p[0].rstrip(":")] = int(p[1]) * 1024
        self.toplam = m.get("MemTotal", 0)
        self.bos = m.get("MemFree", 0)
        self.kullanilabilir = m.get("MemAvailable", self.bos)
        self.kullanilan = self.toplam - self.kullanilabilir
        self.arabellek = m.get("Buffers", 0)
        self.onbellek = m.get("Cached", 0) + m.get("SReclaimable", 0)
        self.paylasilan = m.get("Shmem", 0)
        self.kirli = m.get("Dirty", 0) + m.get("Writeback", 0)
        self.ayrilan = m.get("Committed_AS", 0)
        self.ayrilan_sinir = m.get("CommitLimit", 0)
        self.takas_toplam = m.get("SwapTotal", 0)
        self.takas_kullanilan = self.takas_toplam - m.get("SwapFree", 0)
        self.cekirdek_bellek = m.get("Slab", 0) + m.get("KernelStack", 0) + m.get("PageTables", 0)
        self.oran = 100.0 * self.kullanilan / self.toplam if self.toplam else 0.0


# -------------------------------------------------------------------------- Disk

class Disk:
    def __init__(self, ad, sira):
        self.aygit = ad
        self.sira = sira
        kok = f"/sys/block/{ad}"
        self.model = oku(f"{kok}/device/model") or oku(f"{kok}/device/name") or ad
        self.kapasite = (oku_sayi(f"{kok}/size") or 0) * 512
        donen = oku(f"{kok}/queue/rotational") == "1"
        cikarilabilir = oku(f"{kok}/removable") == "1"
        if ad.startswith("nvme"):
            self.tur = "SSD (NVMe)"
        elif cikarilabilir or "usb" in os.path.realpath(kok):
            self.tur = "Çıkarılabilir"
        else:
            self.tur = "HDD" if donen else "SSD"
        self.etkin = 0.0
        self.okuma = 0.0
        self.yazma = 0.0
        self.yanit = 0.0
        self._onceki = None
        self.baglama_noktalari = []

    @property
    def baslik(self):
        onemli = sorted(self.baglama_noktalari,
                        key=lambda n: (n not in ("/", "/home"), n.count("/"), n))
        noktalar = " ".join(onemli[:2])
        return f"Disk {self.sira}" + (f" ({noktalar})" if noktalar else "")

    def guncelle(self, istatistik, zaman):
        p = istatistik.get(self.aygit)
        if not p:
            return
        # alanlar: okuma_io, okuma_bir, okuma_sektor, okuma_ms, yazma_io, yazma_bir,
        # yazma_sektor, yazma_ms, sürmekte, io_ms, ağırlıklı_ms
        simdi = (p[0], p[2], p[3], p[4], p[6], p[7], p[9], zaman)
        if self._onceki:
            o = self._onceki
            dt = max(1e-3, zaman - o[7])
            self.okuma = (simdi[1] - o[1]) * 512 / dt
            self.yazma = (simdi[5] - o[5]) * 512 / dt
            self.etkin = max(0.0, min(100.0, (simdi[6] - o[6]) / (dt * 1000) * 100))
            io = (simdi[0] - o[0]) + (simdi[3] - o[3])
            ms = (simdi[2] - o[2]) + (simdi[4] - o[4])
            self.yanit = ms / io if io > 0 else 0.0
        self._onceki = simdi

    @staticmethod
    def istatistik():
        sonuc = {}
        for s in oku("/proc/diskstats").splitlines():
            p = s.split()
            if len(p) >= 14:
                sonuc[p[2]] = list(map(int, p[3:14]))
        return sonuc


def diskleri_bul():
    diskler = []
    for ad in sorted(os.listdir("/sys/block")):
        if ad.startswith(("loop", "ram", "zram", "dm-", "md", "sr", "fd")):
            continue
        if not os.path.exists(f"/sys/block/{ad}/device"):
            continue
        if (oku_sayi(f"/sys/block/{ad}/size") or 0) == 0:
            continue
        diskler.append(Disk(ad, len(diskler)))
    baglama_noktalarini_guncelle(diskler)
    return diskler


def baglama_noktalarini_guncelle(diskler):
    for d in diskler:
        d.baglama_noktalari = []
    for s in oku("/proc/mounts").splitlines():
        p = s.split()
        if len(p) < 2 or not p[0].startswith("/dev/"):
            continue
        aygit = os.path.basename(os.path.realpath(p[0]))
        nokta = p[1].replace("\\040", " ")
        for d in diskler:
            if aygit == d.aygit or aygit.startswith(d.aygit) or _ust_aygit(aygit) == d.aygit:
                if nokta not in d.baglama_noktalari and not nokta.startswith("/snap"):
                    d.baglama_noktalari.append(nokta)


def _ust_aygit(bolum):
    yol = f"/sys/class/block/{bolum}"
    if os.path.exists(yol + "/partition"):
        return os.path.basename(os.path.dirname(os.path.realpath(yol)))
    # dm-crypt / LVM: alttaki aygıtı bul
    alt = f"/sys/class/block/{bolum}/slaves"
    if os.path.isdir(alt):
        for s in os.listdir(alt):
            u = _ust_aygit(s)
            return u or s
    return None


# -------------------------------------------------------------------------- Ağ

class Ag:
    def __init__(self, arayuz):
        self.arayuz = arayuz
        self.kablosuz = os.path.isdir(f"/sys/class/net/{arayuz}/wireless")
        self.tur = "Wi-Fi" if self.kablosuz else "Ethernet"
        surucu = os.path.basename(os.path.realpath(f"/sys/class/net/{arayuz}/device/driver"))
        self.surucu = surucu if surucu not in ("", "driver") else "-"
        self.gonderim = 0.0
        self.alim = 0.0
        self._onceki = None
        self.bagli = False
        self.ssid = ""
        self.sinyal = None
        self.hiz = ""
        self.ipv4 = ""
        self.ipv6 = ""
        self._ayrinti_zaman = 0

    def guncelle(self, istatistik, zaman):
        self.bagli = oku(f"/sys/class/net/{self.arayuz}/operstate") == "up"
        p = istatistik.get(self.arayuz)
        if p:
            if self._onceki:
                dt = max(1e-3, zaman - self._onceki[2])
                self.alim = max(0, p[0] - self._onceki[0]) * 8 / dt
                self.gonderim = max(0, p[1] - self._onceki[1]) * 8 / dt
            self._onceki = (p[0], p[1], zaman)
        if zaman - self._ayrinti_zaman > 5:
            self._ayrinti_zaman = zaman
            self._ayrinti()

    def _ayrinti(self):
        self.ipv4 = self.ipv6 = ""
        for s in komut(["ip", "-o", "addr", "show", "dev", self.arayuz]).splitlines():
            p = s.split()
            if "inet" in p and not self.ipv4:
                self.ipv4 = p[p.index("inet") + 1].split("/")[0]
            if "inet6" in p and not self.ipv6:
                self.ipv6 = p[p.index("inet6") + 1].split("/")[0]
        if self.kablosuz:
            self.ssid = komut(["iwgetid", "-r", self.arayuz]).strip()
            self.sinyal = None
            for s in oku("/proc/net/wireless").splitlines():
                if s.strip().startswith(self.arayuz + ":"):
                    try:
                        self.sinyal = min(100, int(float(s.split()[2]) / 70 * 100))
                    except (ValueError, IndexError):
                        pass
            m = re.search(r"tx bitrate:\s*([\d.]+\s*\S+)", komut(["iw", "dev", self.arayuz, "link"]))
            self.hiz = m.group(1).replace("MBit/s", "Mbps") if m else ""
        else:
            h = oku_sayi(f"/sys/class/net/{self.arayuz}/speed")
            self.hiz = f"{h} Mbps" if h and h > 0 else ""

    @staticmethod
    def istatistik():
        sonuc = {}
        for s in oku("/proc/net/dev").splitlines()[2:]:
            if ":" not in s:
                continue
            ad, veri = s.split(":", 1)
            p = veri.split()
            sonuc[ad.strip()] = (int(p[0]), int(p[8]))
        return sonuc


def aglari_bul():
    sonuc = []
    for ad in sorted(os.listdir("/sys/class/net")):
        if os.path.exists(f"/sys/class/net/{ad}/device"):
            sonuc.append(Ag(ad))
    # Kablosuz olanlar önce gelmesin; Windows sırası: Ethernet, Wi-Fi
    sonuc.sort(key=lambda a: (a.kablosuz, a.arayuz))
    return sonuc


# -------------------------------------------------------------------------- GPU

UREITICI = {"0x1002": "AMD", "0x10de": "NVIDIA", "0x8086": "Intel"}


class Gpu:
    def __init__(self, kart, sira):
        self.kart = kart
        self.sira = sira
        self.kok = f"/sys/class/drm/{kart}/device"
        self.uretici = UREITICI.get(oku(f"{self.kok}/vendor"), "")
        self.surucu = os.path.basename(os.path.realpath(f"{self.kok}/driver"))
        adres = os.path.basename(os.path.realpath(self.kok))
        self.ad = self._ad_bul(adres)
        self.hwmon = None
        hw = f"{self.kok}/hwmon"
        if os.path.isdir(hw):
            ler = os.listdir(hw)
            if ler:
                self.hwmon = f"{hw}/{ler[0]}"
        self.nvidia = self.uretici == "NVIDIA" and bool(komut(["which", "nvidia-smi"]).strip())
        self.kullanim = None
        self.bellek_kullanim = None
        self.ozel_kullanilan = self.ozel_toplam = None
        self.paylasilan_kullanilan = self.paylasilan_toplam = None
        self.sicaklik = None
        self.saat = None
        self.bellek_saat = None
        self.guc = None

    def _ad_bul(self, adres):
        satir = komut(["lspci", "-mm", "-s", adres])
        parca = re.findall(r'"([^"]*)"', satir)
        if len(parca) >= 3:
            uretici, aygit = parca[1], parca[2]
            if "AMD" in uretici or "ATI" in uretici:
                return f"AMD Radeon Graphics ({aygit})" if "[" not in aygit else f"AMD {aygit}"
            if "NVIDIA" in uretici:
                m = re.search(r"\[(.+)\]", aygit)
                return "NVIDIA " + (m.group(1) if m else aygit)
            if "Intel" in uretici:
                m = re.search(r"\[(.+)\]", aygit)
                return "Intel " + (m.group(1) if m else aygit)
            return f"{uretici} {aygit}"
        return f"{self.uretici} GPU".strip()

    def guncelle(self):
        if self.nvidia:
            self._nvidia()
            return
        k = self.kok
        self.kullanim = oku_sayi(f"{k}/gpu_busy_percent")
        self.bellek_kullanim = oku_sayi(f"{k}/mem_busy_percent")
        self.ozel_kullanilan = oku_sayi(f"{k}/mem_info_vram_used")
        self.ozel_toplam = oku_sayi(f"{k}/mem_info_vram_total")
        self.paylasilan_kullanilan = oku_sayi(f"{k}/mem_info_gtt_used")
        self.paylasilan_toplam = oku_sayi(f"{k}/mem_info_gtt_total")
        if self.hwmon:
            t = oku_sayi(f"{self.hwmon}/temp1_input")
            self.sicaklik = t / 1000 if t is not None else None
            f = oku_sayi(f"{self.hwmon}/freq1_input")
            self.saat = f / 1e6 if f else None
            f2 = oku_sayi(f"{self.hwmon}/freq2_input")
            self.bellek_saat = f2 / 1e6 if f2 else None
            g = oku_sayi(f"{self.hwmon}/power1_average") or oku_sayi(f"{self.hwmon}/power1_input")
            self.guc = g / 1e6 if g is not None else None
        if self.saat is None:
            m = re.search(r"(\d+)Mhz \*", oku(f"{k}/pp_dpm_sclk"))
            self.saat = int(m.group(1)) if m else None

    def _nvidia(self):
        cikti = komut(["nvidia-smi", "--query-gpu=utilization.gpu,utilization.memory,memory.used,"
                       "memory.total,temperature.gpu,clocks.gr,clocks.mem,power.draw",
                       "--format=csv,noheader,nounits"])
        p = [x.strip() for x in cikti.split(",")]
        if len(p) < 8:
            return

        def say(x):
            try:
                return float(x)
            except ValueError:
                return None
        self.kullanim = say(p[0])
        self.bellek_kullanim = say(p[1])
        self.ozel_kullanilan = (say(p[2]) or 0) * 1024 * 1024
        self.ozel_toplam = (say(p[3]) or 0) * 1024 * 1024
        self.sicaklik = say(p[4])
        self.saat = say(p[5])
        self.bellek_saat = say(p[6])
        self.guc = say(p[7])


def gpulari_bul():
    sonuc = []
    if not os.path.isdir("/sys/class/drm"):
        return sonuc
    for ad in sorted(os.listdir("/sys/class/drm")):
        if re.fullmatch(r"card\d+", ad) and os.path.exists(f"/sys/class/drm/{ad}/device/vendor"):
            sonuc.append(Gpu(ad, len(sonuc)))
    return sonuc


# ---------------------------------------------------------------------- İşlemler

DURUM = {"R": "Çalışıyor", "S": "Uyuyor", "D": "Bekliyor (G/Ç)", "Z": "Zombi",
         "T": "Durduruldu", "t": "İzleniyor", "I": "Boşta", "X": "Ölü", "P": "Park edildi"}


class IslemBilgisi:
    __slots__ = ("pid", "ppid", "ad", "durum", "kullanici", "cpu", "bellek", "disk",
                 "parcacik", "komut", "exe", "pencere", "baslik", "_tik", "_io")

    def __init__(self, pid):
        self.pid = pid
        self.cpu = 0.0
        self.disk = 0.0
        self._tik = None
        self._io = None
        self.pencere = False
        self.baslik = ""
        self.komut = ""
        self.exe = ""


_kullanici_onbellek = {}


def kullanici_adi(uid):
    if uid not in _kullanici_onbellek:
        try:
            _kullanici_onbellek[uid] = pwd.getpwuid(uid).pw_name
        except KeyError:
            _kullanici_onbellek[uid] = str(uid)
    return _kullanici_onbellek[uid]


class IslemListesi:
    def __init__(self, mantiksal):
        self.mantiksal = mantiksal
        self.islemler = {}
        self._zaman = None
        self._pencere_zaman = 0
        self._pencereler = {}
        self.benim_uid = os.getuid()

    def guncelle(self):
        simdi = time.monotonic()
        dt = (simdi - self._zaman) if self._zaman else None
        self._zaman = simdi
        if simdi - self._pencere_zaman > 2:
            self._pencere_zaman = simdi
            self._pencereler = pencereleri_oku()
        yeni = {}
        for d in os.listdir("/proc"):
            if not d.isdigit():
                continue
            pid = int(d)
            try:
                with open(f"/proc/{pid}/stat", "rb") as f:
                    stat = f.read().decode(errors="replace")
            except OSError:
                continue
            sag = stat.rfind(")")
            ad = stat[stat.find("(") + 1:sag]
            alan = stat[sag + 2:].split()
            # alan[0]=durum, [1]=ppid, [11]=utime, [12]=stime, [17]=num_threads
            if len(alan) < 22:
                continue
            ppid = int(alan[1])
            if ppid == 2 or pid == 2:
                continue  # çekirdek iş parçacıkları
            b = self.islemler.get(pid) or IslemBilgisi(pid)
            if b.pid not in self.islemler:
                b.komut = _komut_satiri(pid)
                try:
                    b.exe = os.readlink(f"/proc/{pid}/exe")
                except OSError:
                    b.exe = ""
                tam = os.path.basename(b.exe) if b.exe else ""
                # comm 15 karakterle sınırlı; mümkünse tam adı kullan
                b.ad = tam if tam and tam.startswith(ad[:15]) else ad
                if b.ad in ("python3", "python", "sh", "bash", "node", "java") and b.komut:
                    b.ad = _betik_adi(b.komut) or b.ad
                try:
                    b.kullanici = kullanici_adi(os.stat(f"/proc/{pid}").st_uid)
                except OSError:
                    b.kullanici = "?"
            b.ppid = ppid
            b.durum = alan[0]
            b.parcacik = int(alan[17])
            tik = int(alan[11]) + int(alan[12])
            if b._tik is not None and dt:
                b.cpu = max(0.0, (tik - b._tik) / TIK / dt * 100 / self.mantiksal)
            b._tik = tik
            # Bellek: özel çalışma kümesi yaklaşık değeri = RSS - paylaşılan
            try:
                with open(f"/proc/{pid}/statm") as f:
                    sm = f.read().split()
                b.bellek = max(0, int(sm[1]) - int(sm[2])) * SAYFA
            except (OSError, IndexError, ValueError):
                b.bellek = 0
            io = _io_oku(pid)
            if io is not None and b._io is not None and dt:
                b.disk = max(0, io - b._io) / dt
            else:
                b.disk = 0.0
            b._io = io
            b.pencere = pid in self._pencereler
            b.baslik = self._pencereler.get(pid, "")
            yeni[pid] = b
        self.islemler = yeni
        return yeni


def _komut_satiri(pid):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return f.read().replace(b"\0", b" ").decode(errors="replace").strip()
    except OSError:
        return ""


def _betik_adi(komut_satiri):
    for parca in komut_satiri.split()[1:]:
        if parca.startswith("-"):
            continue
        ad = os.path.basename(parca)
        return ad if ad else None
    return None


def _io_oku(pid):
    try:
        with open(f"/proc/{pid}/io") as f:
            okunan = yazilan = 0
            for s in f:
                if s.startswith("read_bytes:"):
                    okunan = int(s.split()[1])
                elif s.startswith("write_bytes:"):
                    yazilan = int(s.split()[1])
            return okunan + yazilan
    except (OSError, ValueError):
        return None


def pencereleri_oku():
    """X11 üzerinde pencere sahibi PID'leri ve başlıklarını döndürür."""
    sonuc = {}
    for s in komut(["wmctrl", "-lp"], 1).splitlines():
        p = s.split(None, 4)
        if len(p) >= 4 and p[1] != "-1":
            try:
                pid = int(p[2])
            except ValueError:
                continue
            if pid > 0 and pid not in sonuc:
                sonuc[pid] = p[4] if len(p) > 4 else ""
    return sonuc


def makine_adi():
    return socket.gethostname()


# ------------------------------------------------- Uygulama adları ve simgeleri

_uygulama_haritasi = None
_SARMALAYICILAR = {"env", "sh", "bash", "flatpak", "snap", "python3", "python", "exec",
                   "pkexec", "gksudo", "kdesu", "nice", "ionice"}


def _uygulamalari_tara():
    import configparser
    harita = {}
    dizinler = [os.path.expanduser("~/.local/share/applications"),
                "/usr/local/share/applications", "/usr/share/applications",
                "/var/lib/flatpak/exports/share/applications",
                os.path.expanduser("~/.local/share/flatpak/exports/share/applications")]
    for kok in reversed(dizinler):  # kullanıcı dosyaları en son yazılıp üstün gelsin
        if not os.path.isdir(kok):
            continue
        for ad in os.listdir(kok):
            if not ad.endswith(".desktop"):
                continue
            c = configparser.ConfigParser(interpolation=None, strict=False)
            c.optionxform = str
            try:
                c.read(os.path.join(kok, ad), encoding="utf-8")
            except (configparser.Error, UnicodeDecodeError):
                continue
            if "Desktop Entry" not in c:
                continue
            g = c["Desktop Entry"]
            if g.get("NoDisplay", "false").lower() == "true" and "Exec" not in g:
                continue
            gorunen = g.get("Name[tr]") or g.get("Name") or ""
            ikon = g.get("Icon", "")
            anahtarlar = {}
            for parca in g.get("Exec", "").split():
                if "=" in parca or parca.startswith("-") or parca.startswith("%"):
                    continue
                taban = os.path.basename(parca.strip('"'))
                if taban in _SARMALAYICILAR or taban == "run":
                    continue
                anahtarlar[taban.lower()] = 1
                break
            if g.get("StartupWMClass"):
                anahtarlar[g["StartupWMClass"].lower()] = 2
            anahtarlar[ad[:-8].lower()] = 3
            for a, oncelik in anahtarlar.items():
                # Dosya adı > pencere sınıfı > Exec eşleşmesi
                if a and gorunen and oncelik >= harita.get(a, (0,))[0]:
                    harita[a] = (oncelik, gorunen, ikon)
    return harita


def uygulama_bilgisi(ad):
    """İşlem adı için (.desktop'taki) görünen ad ve simge adı; yoksa (ad, None)."""
    global _uygulama_haritasi
    if _uygulama_haritasi is None:
        _uygulama_haritasi = _uygulamalari_tara()
    k = ad.lower()
    bilgi = _uygulama_haritasi.get(k) or _uygulama_haritasi.get(k.removesuffix("-bin")) \
        or _uygulama_haritasi.get(k.split(".")[0])
    return bilgi[1:] if bilgi else (ad, None)
