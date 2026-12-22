# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve NOTICE dosyalarına bakın.
"""Başlangıç uygulamaları, Hizmetler ve Ayarlar sayfaları."""

import configparser
import os
import shutil
import subprocess

from PyQt5.QtCore import QThread, QTimer, Qt, pyqtSignal
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QCheckBox, QComboBox, QFrame, QHBoxLayout, QHeaderView,
                             QLabel, QMenu, QVBoxLayout, QWidget)

from . import __version__
from .grafik import islem_simgesi
from .islemler import SAYI, SayfaBasligi, agac_olustur, Oge, ISLEM
from .tema import tema

KULLANICI_AUTOSTART = os.path.expanduser("~/.config/autostart")
SISTEM_AUTOSTART = "/etc/xdg/autostart"


# ------------------------------------------------------- Başlangıç uygulamaları

def _desktop_oku(yol):
    c = configparser.ConfigParser(interpolation=None, strict=False)
    c.optionxform = str
    try:
        c.read(yol, encoding="utf-8")
    except (configparser.Error, UnicodeDecodeError):
        return None
    if "Desktop Entry" not in c:
        return None
    return c["Desktop Entry"]


def _yerel_ad(giris):
    for anahtar in ("Name[tr]", "Name"):
        if anahtar in giris:
            return giris[anahtar]
    return ""


class BaslangicSayfasi(QWidget):
    SUTUNLAR = ["Ad", "Yayımcı / Konum", "Durum", "Komut"]

    def __init__(self):
        super().__init__()
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)
        self.baslik = SayfaBasligi("Başlangıç uygulamaları")
        self.etkin_dugme = self.baslik.dugme("Etkinleştir", "etkin", lambda: self._degistir(True))
        self.devre_dugme = self.baslik.dugme("Devre dışı bırak", "devre_disi",
                                             lambda: self._degistir(False))
        d.addWidget(self.baslik)
        self.agac = agac_olustur(self.SUTUNLAR, [], [0, 200, 130, 340])
        self.agac.setRootIsDecorated(False)
        self.agac.header().setSectionResizeMode(0, QHeaderView.Interactive)
        self.agac.header().resizeSection(0, 260)
        self.agac.header().setStretchLastSection(True)
        self.agac.customContextMenuRequested.connect(self._menu)
        self.agac.itemSelectionChanged.connect(self._secim)
        d.addWidget(self.agac, 1)
        self.filtre = ""
        self.yenile()

    def yenile(self):
        self.agac.clear()
        dosyalar = {}
        for kok in (SISTEM_AUTOSTART, KULLANICI_AUTOSTART):
            if os.path.isdir(kok):
                for ad in os.listdir(kok):
                    if ad.endswith(".desktop"):
                        dosyalar[ad] = os.path.join(kok, ad)  # kullanıcı dosyası üstün gelir
        for ad, yol in sorted(dosyalar.items()):
            g = _desktop_oku(yol)
            if g is None:
                continue
            # Başka masaüstlerine özgü girdileri gizle
            sadece = g.get("OnlyShowIn", "")
            if sadece and "KDE" not in sadece.split(";"):
                continue
            if "KDE" in g.get("NotShowIn", "").split(";"):
                continue
            etkin = g.get("Hidden", "false").lower() != "true" and \
                g.get("X-GNOME-Autostart-enabled", "true").lower() != "false"
            o = Oge(ISLEM)
            o.dosya_adi = ad
            o.yol = yol
            o.etkin = etkin
            simge_adi = g.get("Icon", "")
            ikon = QIcon.fromTheme(simge_adi) if simge_adi else QIcon()
            if ikon.isNull():
                ikon = islem_simgesi(ad.replace(".desktop", ""))
            o.setIcon(0, ikon)
            o.setText(0, _yerel_ad(g) or ad)
            o.setText(1, "Kullanıcı" if yol.startswith(KULLANICI_AUTOSTART) else "Sistem")
            o.setText(2, "Etkin" if etkin else "Devre dışı")
            o.setText(3, g.get("Exec", ""))
            o.setToolTip(3, g.get("Exec", ""))
            self.agac.addTopLevelItem(o)
        self.filtre_ayarla(self.filtre)
        self._secim()

    def filtre_ayarla(self, metin):
        self.filtre = metin.strip().lower()
        for i in range(self.agac.topLevelItemCount()):
            o = self.agac.topLevelItem(i)
            o.setHidden(bool(self.filtre) and self.filtre not in o.text(0).lower()
                        and self.filtre not in o.text(3).lower())

    def _secim(self):
        o = self.agac.currentItem() if self.agac.selectedItems() else None
        self.etkin_dugme.setEnabled(bool(o) and not o.etkin)
        self.devre_dugme.setEnabled(bool(o) and o.etkin)

    def _degistir(self, etkin, o=None):
        o = o or self.agac.currentItem()
        if o is None:
            return
        os.makedirs(KULLANICI_AUTOSTART, exist_ok=True)
        hedef = os.path.join(KULLANICI_AUTOSTART, o.dosya_adi)
        if o.yol != hedef:
            shutil.copyfile(o.yol, hedef)
        with open(hedef, encoding="utf-8") as f:
            satirlar = f.read().splitlines()
        cikti, bolum, yazildi = [], None, False
        for s in satirlar:
            if s.startswith("["):
                if bolum == "[Desktop Entry]" and not yazildi:
                    cikti.append(f"Hidden={'false' if etkin else 'true'}")
                    yazildi = True
                bolum = s.strip()
            if bolum == "[Desktop Entry]" and s.startswith(("Hidden=", "X-GNOME-Autostart-enabled=")):
                if s.startswith("Hidden=") and not yazildi:
                    cikti.append(f"Hidden={'false' if etkin else 'true'}")
                    yazildi = True
                elif s.startswith("X-GNOME-Autostart-enabled="):
                    cikti.append(f"X-GNOME-Autostart-enabled={'true' if etkin else 'false'}")
                continue
            cikti.append(s)
        if not yazildi:
            cikti.append(f"Hidden={'false' if etkin else 'true'}")
        with open(hedef, "w", encoding="utf-8") as f:
            f.write("\n".join(cikti) + "\n")
        secili = o.dosya_adi
        self.yenile()
        for i in range(self.agac.topLevelItemCount()):
            if self.agac.topLevelItem(i).dosya_adi == secili:
                self.agac.setCurrentItem(self.agac.topLevelItem(i))

    def _menu(self, konum):
        o = self.agac.itemAt(konum)
        if o is None:
            return
        m = QMenu(self)
        if o.etkin:
            m.addAction("Devre dışı bırak", lambda: self._degistir(False, o))
        else:
            m.addAction("Etkinleştir", lambda: self._degistir(True, o))
        m.addAction("Dosya konumunu aç",
                    lambda: subprocess.Popen(["xdg-open", os.path.dirname(o.yol)]))
        m.exec_(self.agac.viewport().mapToGlobal(konum))

    def tema_uygula(self):
        self.baslik.tema_uygula()


# ------------------------------------------------------------------- Hizmetler

SYSTEMD = os.path.isdir("/run/systemd/system")

SYSTEMD_DURUM = {"running": "Çalışıyor", "exited": "Tamamlandı", "dead": "Durduruldu",
                 "failed": "Başarısız", "waiting": "Bekliyor",
                 "auto-restart": "Yeniden başlıyor", "start": "Başlıyor", "stop": "Duruyor"}
SYSTEMD_ETKIN = {"active": "Etkin", "inactive": "Etkin değil", "failed": "Hatalı",
                 "activating": "Etkinleşiyor", "deactivating": "Kapanıyor"}


class HizmetOkuyucu(QThread):
    """Hizmetleri systemd ya da SysVinit (/etc/init.d) üzerinden okur.

    Her satır: (ad, pid, açıklama, durum, ayrıntı)
    """
    hazir = pyqtSignal(list)

    def run(self):
        try:
            sonuc = self._systemd() if SYSTEMD else self._sysv()
        except (OSError, subprocess.SubprocessError):
            sonuc = []
        self.hazir.emit(sonuc)

    def _systemd(self):
        cikti = subprocess.run(
            ["systemctl", "list-units", "--type=service", "--all", "--no-pager",
             "--plain", "--no-legend"], capture_output=True, text=True, timeout=10).stdout
        pidler = {}
        show = subprocess.run(
            ["systemctl", "show", "--type=service", "--state=running",
             "--property=Id,MainPID", "--no-pager"],
            capture_output=True, text=True, timeout=10).stdout
        for blok in show.split("\n\n"):
            alanlar = dict(x.split("=", 1) for x in blok.splitlines() if "=" in x)
            if alanlar.get("Id") and alanlar.get("MainPID", "0") != "0":
                pidler[alanlar["Id"]] = alanlar["MainPID"]
        sonuc = []
        for s in cikti.splitlines():
            p = s.split(None, 4)
            if len(p) < 4:
                continue
            birim, yuk, etkin, alt = p[:4]
            ayrinti = SYSTEMD_ETKIN.get(etkin, etkin) if yuk == "loaded" else yuk
            sonuc.append((birim, pidler.get(birim, ""), p[4] if len(p) > 4 else "",
                          SYSTEMD_DURUM.get(alt, alt), ayrinti))
        return sonuc

    def _sysv(self):
        cikti = subprocess.run(["service", "--status-all"], capture_output=True,
                               text=True, timeout=20).stdout
        acilista = set()
        for seviye in ("2", "3", "4", "5", "S"):
            kok = f"/etc/rc{seviye}.d"
            if os.path.isdir(kok):
                for ad in os.listdir(kok):
                    if ad.startswith("S"):
                        acilista.add(ad[3:])
        komutlar = {}
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    with open(f"/proc/{d}/comm") as f:
                        komutlar.setdefault(f.read().strip(), d)
                except OSError:
                    pass
        sonuc = []
        for s in cikti.splitlines():
            p = s.replace("[", " ").replace("]", " ").split()
            if len(p) < 2:
                continue
            isaret, ad = p[0], p[1]
            durum = {"+": "Çalışıyor", "-": "Durduruldu"}.get(isaret, "Bilinmiyor")
            aciklama = ""
            try:
                with open(f"/etc/init.d/{ad}", errors="replace") as f:
                    for satir in f:
                        if "Short-Description:" in satir:
                            aciklama = satir.split("Short-Description:", 1)[1].strip()
                            break
                        if satir.startswith("### END INIT INFO"):
                            break
            except OSError:
                pass
            pid = ""
            if isaret == "+":
                pid = self._pid_bul(ad) or komutlar.get(ad, "") or komutlar.get(ad + "d", "") \
                    or komutlar.get(ad.removesuffix("-daemon"), "")
            ayrinti = "Otomatik" if ad in acilista else "El ile"
            sonuc.append((ad, pid, aciklama, durum, ayrinti))
        return sonuc

    @staticmethod
    def _pid_bul(ad):
        kok = ad.removesuffix("-daemon").removesuffix(".sh")
        for yol in (f"/run/{ad}.pid", f"/run/{kok}.pid", f"/run/{kok}d.pid",
                    f"/run/{ad}/{ad}.pid", f"/run/{kok}/{kok}.pid", f"/run/{kok}/pid",
                    f"/var/run/{ad}.pid"):
            try:
                with open(yol) as f:
                    pid = f.read().split()[0]
                if pid.isdigit() and os.path.exists(f"/proc/{pid}"):
                    return pid
            except (OSError, IndexError):
                continue
        return ""


class HizmetlerSayfasi(QWidget):
    SUTUNLAR = ["Ad", "PID", "Açıklama", "Durum", "Başlangıç türü"]

    def __init__(self):
        super().__init__()
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)
        self.baslik = SayfaBasligi("Hizmetler")
        self.baslik.dugme("Başlat", "etkin", lambda: self._islem("start"))
        self.baslik.dugme("Durdur", "devre_disi", lambda: self._islem("stop"))
        self.baslik.dugme("Yeniden başlat", "yeniden", lambda: self._islem("restart"))
        d.addWidget(self.baslik)
        self.agac = agac_olustur(self.SUTUNLAR, [], [0, 80, 380, 120, 130])
        self.agac.setRootIsDecorated(False)
        self.agac.header().setSectionResizeMode(0, QHeaderView.Interactive)
        self.agac.header().resizeSection(0, 240)
        self.agac.header().setSectionResizeMode(2, QHeaderView.Stretch)
        self.agac.sortByColumn(0, Qt.AscendingOrder)
        self.agac.customContextMenuRequested.connect(self._menu)
        d.addWidget(self.agac, 1)
        self.filtre = ""
        self.okuyucu = None
        self.ilk = True

    def yenile(self):
        if self.okuyucu and self.okuyucu.isRunning():
            return
        self.okuyucu = HizmetOkuyucu()
        self.okuyucu.hazir.connect(self._doldur)
        self.okuyucu.start()

    def _doldur(self, hizmetler):
        secili = self.agac.currentItem().text(0) if self.agac.currentItem() else None
        kaydirma = self.agac.verticalScrollBar().value()
        self.agac.setUpdatesEnabled(False)
        self.agac.clear()
        for ad, pid, aciklama, durum, ayrinti in hizmetler:
            o = Oge(ISLEM)
            o.setText(0, ad.removesuffix(".service"))
            o.hizmet = ad
            o.setText(1, pid)
            o.setData(1, SAYI, int(pid) if pid.isdigit() else -1)
            o.setText(2, aciklama)
            o.setToolTip(2, aciklama)
            o.setText(3, durum)
            o.setText(4, ayrinti)
            self.agac.addTopLevelItem(o)
            if o.text(0) == secili:
                self.agac.setCurrentItem(o)
        self.filtre_ayarla(self.filtre)
        self.agac.sortItems(self.agac.sortColumn(), self.agac.header().sortIndicatorOrder())
        self.agac.setUpdatesEnabled(True)
        self.agac.verticalScrollBar().setValue(kaydirma)

    def filtre_ayarla(self, metin):
        self.filtre = metin.strip().lower()
        for i in range(self.agac.topLevelItemCount()):
            o = self.agac.topLevelItem(i)
            o.setHidden(bool(self.filtre) and self.filtre not in o.text(0).lower()
                        and self.filtre not in o.text(2).lower())

    def _islem(self, eylem, o=None):
        o = o or self.agac.currentItem()
        if o is None:
            return
        if SYSTEMD:
            subprocess.Popen(["systemctl", eylem, o.hizmet])
        else:
            subprocess.Popen(["pkexec", "service", o.hizmet, eylem])
        QTimer.singleShot(1500, self.yenile)

    def _menu(self, konum):
        o = self.agac.itemAt(konum)
        if o is None:
            return
        m = QMenu(self)
        m.addAction("Başlat", lambda: self._islem("start", o))
        m.addAction("Durdur", lambda: self._islem("stop", o))
        m.addAction("Yeniden başlat", lambda: self._islem("restart", o))
        m.addSeparator()
        m.addAction("Yenile", self.yenile)
        m.exec_(self.agac.viewport().mapToGlobal(konum))

    def tema_uygula(self):
        self.baslik.tema_uygula()


# --------------------------------------------------------------------- Ayarlar

class AyarlarSayfasi(QWidget):
    tema_degisti = pyqtSignal(str)
    hiz_degisti = pyqtSignal(int)
    ustte_degisti = pyqtSignal(bool)

    HIZLAR = [("Yüksek (0,5 sn)", 500), ("Normal (1 sn)", 1000),
              ("Düşük (4 sn)", 4000), ("Duraklatıldı", 0)]
    TEMALAR = [("Koyu", "koyu"), ("Açık", "acik")]
    SAYFALAR = [("İşlemler", 0), ("Performans", 1), ("Başlangıç uygulamaları", 2),
                ("Ayrıntılar", 3), ("Hizmetler", 4)]

    def __init__(self, ayarlar):
        super().__init__()
        self.ayarlar = ayarlar
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)
        self.baslik = SayfaBasligi("Ayarlar")
        d.addWidget(self.baslik)
        govde = QVBoxLayout()
        govde.setContentsMargins(24, 8, 24, 24)
        govde.setSpacing(6)
        d.addLayout(govde)

        self.tema_kutu = QComboBox()
        for ad, deger in self.TEMALAR:
            self.tema_kutu.addItem(ad, deger)
        self.tema_kutu.setCurrentIndex(
            [v for _, v in self.TEMALAR].index(ayarlar.value("tema", "koyu")))
        self.tema_kutu.currentIndexChanged.connect(
            lambda i: (ayarlar.setValue("tema", self.tema_kutu.itemData(i)),
                       self.tema_degisti.emit(self.tema_kutu.itemData(i))))
        govde.addWidget(QLabel("<b>Genel</b>"))
        govde.addWidget(self._kart("Uygulama teması", "Görev Yöneticisi'nin renklerini seçin",
                                   self.tema_kutu))

        self.sayfa_kutu = QComboBox()
        for ad, deger in self.SAYFALAR:
            self.sayfa_kutu.addItem(ad, deger)
        self.sayfa_kutu.setCurrentIndex(int(ayarlar.value("varsayilan_sayfa", 0)))
        self.sayfa_kutu.currentIndexChanged.connect(
            lambda i: ayarlar.setValue("varsayilan_sayfa", i))
        govde.addWidget(self._kart("Varsayılan başlangıç sayfası",
                                   "Görev Yöneticisi açıldığında gösterilecek sayfa",
                                   self.sayfa_kutu))

        self.hiz_kutu = QComboBox()
        for ad, deger in self.HIZLAR:
            self.hiz_kutu.addItem(ad, deger)
        mevcut = int(ayarlar.value("hiz", 1000))
        self.hiz_kutu.setCurrentIndex(max(0, [v for _, v in self.HIZLAR].index(mevcut)
                                          if mevcut in [v for _, v in self.HIZLAR] else 1))
        self.hiz_kutu.currentIndexChanged.connect(
            lambda i: (ayarlar.setValue("hiz", self.hiz_kutu.itemData(i)),
                       self.hiz_degisti.emit(self.hiz_kutu.itemData(i))))
        govde.addWidget(self._kart("Gerçek zamanlı güncelleştirme hızı",
                                   "Verilerin ne sıklıkla yenileneceği", self.hiz_kutu))

        govde.addSpacing(10)
        govde.addWidget(QLabel("<b>Pencere yönetimi</b>"))
        self.ustte = QCheckBox("Her zaman üstte")
        self.ustte.setChecked(ayarlar.value("ustte", "false") == "true")
        self.ustte.toggled.connect(lambda v: (ayarlar.setValue("ustte", "true" if v else "false"),
                                              self.ustte_degisti.emit(v)))
        govde.addWidget(self._kart("Her zaman üstte", "Pencereyi diğer pencerelerin üstünde tut",
                                   self.ustte))
        self.kucult = QCheckBox("Kullanımda küçült")
        self.kucult.setChecked(ayarlar.value("kucult", "false") == "true")
        self.kucult.toggled.connect(lambda v: ayarlar.setValue("kucult", "true" if v else "false"))
        govde.addWidget(self._kart("Kullanımda küçült",
                                   "\"Yeni görev çalıştır\" ile görev başlatınca pencereyi küçült",
                                   self.kucult))
        self.arka_plan = QCheckBox("Arka planda çalışmaya devam et")
        self.arka_plan.setChecked(ayarlar.value("arka_plan", "true") == "true")
        self.arka_plan.toggled.connect(
            lambda v: ayarlar.setValue("arka_plan", "true" if v else "false"))
        govde.addWidget(self._kart("Kapatınca arka planda kal",
                                   "Pencere kapatılınca gizlenir, sonraki açılış anında olur "
                                   "(tamamen çıkmak için Ctrl+Q)", self.arka_plan))

        govde.addSpacing(10)
        govde.addWidget(QLabel("<b>Hakkında</b>"))
        hakkinda = QLabel(
            f"Görev Yöneticisi {__version__} — Telif © 2026 Oktobus<br>"
            "GNU GPL v3 ya da sonrası ile lisanslanmıştır. "
            '<a href="https://github.com/Oktobus/gorev-yoneticisi">'
            "github.com/Oktobus/gorev-yoneticisi</a>")
        hakkinda.setOpenExternalLinks(True)
        hakkinda.setObjectName("ikincil")
        govde.addWidget(hakkinda)
        govde.addStretch()

    def _kart(self, baslik, aciklama, denetim):
        kart = QFrame()
        kart.setObjectName("ayarKarti")
        y = QHBoxLayout(kart)
        y.setContentsMargins(16, 12, 16, 12)
        metin = QVBoxLayout()
        metin.setSpacing(2)
        metin.addWidget(QLabel(baslik))
        a = QLabel(aciklama)
        a.setObjectName("etiket")
        metin.addWidget(a)
        y.addLayout(metin, 1)
        if isinstance(denetim, QCheckBox):
            denetim.setText("")
        y.addWidget(denetim)
        return kart

    def tema_uygula(self):
        self.baslik.tema_uygula()
