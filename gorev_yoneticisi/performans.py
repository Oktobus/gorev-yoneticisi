# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""Performans sayfası: sol tarafta kaynak listesi, sağda ayrıntılı grafikler."""

import math
import os
import time

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtWidgets import (QAction, QActionGroup, QFrame, QGridLayout, QHBoxLayout,
                             QLabel, QMenu, QScrollArea, QSizePolicy, QStackedWidget,
                             QVBoxLayout, QWidget)

from . import bicim, veri
from .grafik import CubukGrafik, Grafik
from .tema import tema


def etiket(metin, ad="etiket"):
    l = QLabel(metin)
    l.setObjectName(ad)
    return l


# ------------------------------------------------------------- Sol liste öğesi

class KisaEtiket(QLabel):
    """Sığmayan metni üç noktayla kısaltan etiket."""

    def __init__(self, metin="", ad=None):
        super().__init__()
        if ad:
            self.setObjectName(ad)
        self.tam = metin
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setMinimumWidth(10)
        super().setText(metin)

    def setText(self, metin):
        if metin != self.tam:
            self.tam = metin
            self._kisalt()

    def text(self):
        return self.tam

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._kisalt()

    def _kisalt(self):
        kisa = self.fontMetrics().elidedText(self.tam, Qt.ElideRight, max(10, self.width()))
        super().setText(kisa)
        self.setToolTip(self.tam if kisa != self.tam else "")


class KaynakOgesi(QFrame):
    tiklandi = pyqtSignal(object)

    def __init__(self, kaynak):
        super().__init__()
        self.kaynak = kaynak
        self.secili = False
        self.uzerinde = False
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(70)
        d = QHBoxLayout(self)
        d.setContentsMargins(12, 6, 10, 6)
        d.setSpacing(12)
        self.kucuk = Grafik(kaynak.renk_anahtari, len(kaynak.ana_grafik.seriler),
                            kaynak.ana_grafik.sabit_maks, kompakt=True)
        self.kucuk.seriler = kaynak.ana_grafik.seriler
        d.addWidget(self.kucuk)
        sutun = QVBoxLayout()
        sutun.setSpacing(1)
        self.baslik = KisaEtiket(kaynak.kisa_ad)
        self.baslik.setStyleSheet("font-size: 11pt;")
        self.alt1 = KisaEtiket("", "ikincil")
        self.alt2 = KisaEtiket("", "ikincil")
        for l in (self.alt1, self.alt2):
            l.setStyleSheet("font-size: 9pt;")
        sutun.addStretch()
        sutun.addWidget(self.baslik)
        sutun.addWidget(self.alt1)
        sutun.addWidget(self.alt2)
        sutun.addStretch()
        d.addLayout(sutun, 1)

    def yenile(self):
        self.kucuk.maks = self.kaynak.ana_grafik.maks
        self.kucuk.update()
        a1, a2 = self.kaynak.ozet()
        self.alt1.setText(a1)
        self.alt2.setText(a2)
        self.alt2.setVisible(bool(a2))

    def secili_yap(self, s):
        self.secili = s
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.tiklandi.emit(self.kaynak)

    def enterEvent(self, _):
        self.uzerinde = True
        self.update()

    def leaveEvent(self, _):
        self.uzerinde = False
        self.update()

    def paintEvent(self, e):
        t = tema()
        if self.secili or self.uzerinde:
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            renk = QColor(t.secili.lighter(125) if t.koyu else t.secili) if self.secili \
                else QColor(t.uzerinde.lighter(112) if t.koyu else t.uzerinde)
            p.setPen(Qt.NoPen)
            p.setBrush(renk)
            p.drawRoundedRect(self.rect().adjusted(4, 2, -4, -2), 6, 6)
            p.end()
        super().paintEvent(e)


# -------------------------------------------------------- Ayrıntı panel tabanı

class GrafikKutusu(QWidget):
    """Üstünde ve altında Windows tarzı etiketler olan grafik."""

    def __init__(self, grafik, sol_ust, sag_ust="%100", sol_alt="60 saniye", sag_alt="0"):
        super().__init__()
        self.grafik = grafik
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(3)
        ust = QHBoxLayout()
        self.sol_ust = etiket(sol_ust)
        self.sag_ust = etiket(sag_ust)
        ust.addWidget(self.sol_ust)
        ust.addStretch()
        ust.addWidget(self.sag_ust)
        d.addLayout(ust)
        d.addWidget(grafik, 1)
        alt = QHBoxLayout()
        self.sol_alt = etiket(sol_alt)
        self.sag_alt = etiket(sag_alt)
        alt.addWidget(self.sol_alt)
        alt.addStretch()
        alt.addWidget(self.sag_alt)
        d.addLayout(alt)


class Kaynak(QWidget):
    renk_anahtari = "cpu"
    kisa_ad = ""

    def __init__(self):
        super().__init__()
        self.kok = QVBoxLayout(self)
        self.kok.setContentsMargins(24, 16, 24, 16)
        self.kok.setSpacing(10)
        ust = QHBoxLayout()
        self.buyuk = etiket(self.kisa_ad, "buyukBaslik")
        self.model = etiket("", "altBaslik")
        self.model.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.model.setWordWrap(True)
        ust.addWidget(self.buyuk)
        ust.addStretch()
        ust.addWidget(self.model, 1)
        self.kok.addLayout(ust)
        self.grafik_alani = QVBoxLayout()
        self.grafik_alani.setSpacing(12)
        self.kok.addLayout(self.grafik_alani, 1)
        self.istatistik_alani = QHBoxLayout()
        self.istatistik_alani.setSpacing(40)
        self.kok.addLayout(self.istatistik_alani)
        self.sol_izgara = QGridLayout()
        self.sol_izgara.setHorizontalSpacing(32)
        self.sol_izgara.setVerticalSpacing(10)
        self.sag_izgara = QGridLayout()
        self.sag_izgara.setHorizontalSpacing(24)
        self.sag_izgara.setVerticalSpacing(2)
        self.istatistik_alani.addLayout(self.sol_izgara)
        self.istatistik_alani.addLayout(self.sag_izgara)
        self.istatistik_alani.addStretch()
        self.degerler = {}
        self.sag_degerler = {}
        self.ana_grafik = None

    def buyuk_istatistik(self, anahtar, baslik, satir, sutun, sutun_genislik=1):
        kutu = QVBoxLayout()
        kutu.setSpacing(0)
        e = etiket(baslik)
        d = etiket("-", "buyukDeger")
        kutu.addWidget(e)
        kutu.addWidget(d)
        self.sol_izgara.addLayout(kutu, satir, sutun, 1, sutun_genislik)
        self.degerler[anahtar] = d
        return d

    def kucuk_istatistik(self, anahtar, baslik):
        satir = self.sag_izgara.rowCount()
        e = etiket(baslik)
        d = etiket("-", "kucukDeger")
        d.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.sag_izgara.addWidget(e, satir, 0)
        self.sag_izgara.addWidget(d, satir, 1)
        self.sag_degerler[anahtar] = d
        return d

    def yaz(self, anahtar, deger):
        l = self.degerler.get(anahtar) or self.sag_degerler.get(anahtar)
        if l is not None and l.text() != deger:
            l.setText(deger)

    def ozet(self):
        return "", ""

    def guncelle(self, gorunur):
        pass


# ------------------------------------------------------------------------ CPU

class CekirdekIzgara(QWidget):
    def __init__(self, adet):
        super().__init__()
        izgara = QGridLayout(self)
        izgara.setContentsMargins(0, 0, 0, 0)
        izgara.setSpacing(4)
        # Satırlar dolu olsun diye hedef genişliğe en yakın böleni seç (16 -> 4x4)
        hedef = math.sqrt(adet * 1.6)
        bolenler = [b for b in range(1, adet + 1) if adet % b == 0 and b * b >= adet]
        sutun = min(bolenler, key=lambda b: abs(b - hedef)) if bolenler else adet
        if adet > 3 and sutun == adet:  # asal sayılar için
            sutun = math.ceil(hedef)
        self.grafikler = []
        for i in range(adet):
            g = Grafik("cpu", 1, 100.0)
            g.setMinimumHeight(30)
            g.setToolTip(f"Mantıksal işlemci {i}")
            izgara.addWidget(g, i // sutun, i % sutun)
            self.grafikler.append(g)


class CpuKaynagi(Kaynak):
    renk_anahtari = "cpu"
    kisa_ad = "CPU"

    def __init__(self):
        super().__init__()
        self.cpu = veri.Islemci()
        self.model.setText(self.cpu.ad)
        self.ana_grafik = Grafik("cpu", 1, 100.0)
        self.genel = GrafikKutusu(self.ana_grafik, "% Kullanım")
        self.cekirdekler = CekirdekIzgara(self.cpu.mantiksal)
        self.cekirdek_kutu = GrafikKutusu(self.cekirdekler,
                                          "Mantıksal işlemcilere göre % Kullanım")
        self.yigin = QStackedWidget()
        self.yigin.addWidget(self.genel)
        self.yigin.addWidget(self.cekirdek_kutu)
        self.grafik_alani.addWidget(self.yigin, 1)
        for w in (self.ana_grafik, self.cekirdek_kutu, self.cekirdekler):
            w.setContextMenuPolicy(Qt.CustomContextMenu)
            w.customContextMenuRequested.connect(self._menu)
        for g in self.cekirdekler.grafikler:
            g.setContextMenuPolicy(Qt.CustomContextMenu)
            g.customContextMenuRequested.connect(self._menu)

        self.buyuk_istatistik("kullanim", "Kullanım", 0, 0)
        self.buyuk_istatistik("hiz", "Hız", 0, 1)
        self.buyuk_istatistik("islem", "İşlemler", 1, 0)
        self.buyuk_istatistik("parcacik", "İş parçacıkları", 1, 1)
        self.buyuk_istatistik("tanitici", "Tanıtıcılar", 1, 2)
        self.buyuk_istatistik("sure", "Çalışma süresi", 2, 0, 2)

        self.kucuk_istatistik("maks", "Maksimum hız:").setText(f"{bicim.ondalik(self.cpu.max_hiz, 2)} GHz")
        self.kucuk_istatistik("yuva", "Yuvalar:").setText(str(self.cpu.yuva))
        self.kucuk_istatistik("cekirdek", "Çekirdekler:").setText(str(self.cpu.cekirdek))
        self.kucuk_istatistik("mantiksal", "Mantıksal işlemciler:").setText(str(self.cpu.mantiksal))
        self.kucuk_istatistik("sanal", "Sanallaştırma:").setText(self.cpu.sanallastirma)
        ob = self.cpu.onbellek
        l1 = ob.get("L1", 0) + ob.get("L1i", 0)
        for ad, kb in (("L1 önbellek:", l1), ("L2 önbellek:", ob.get("L2", 0)),
                       ("L3 önbellek:", ob.get("L3", 0))):
            if kb:
                self.kucuk_istatistik(ad, ad).setText(bicim.bayt(kb * 1024))
        self.kucuk_istatistik("sicaklik", "Sıcaklık:")
        self.kucuk_istatistik("surucu", "Ölçekleme:").setText(
            veri.oku("/sys/devices/system/cpu/cpu0/cpufreq/scaling_driver") or "-")

    def _menu(self, konum):
        m = QMenu(self)
        alt = m.addMenu("Grafiği değiştir")
        grup = QActionGroup(alt)
        for i, ad in enumerate(("Genel kullanım", "Mantıksal işlemciler")):
            a = QAction(ad, alt, checkable=True)
            a.setChecked(self.yigin.currentIndex() == i)
            a.triggered.connect(lambda _=False, i=i: self.yigin.setCurrentIndex(i))
            grup.addAction(a)
            alt.addAction(a)
        m.exec_(self.sender().mapToGlobal(konum))

    def guncelle(self, gorunur):
        c = self.cpu
        c.guncelle()
        self.ana_grafik.ekle(c.kullanim)
        for g, v in zip(self.cekirdekler.grafikler, c.cekirdek_kullanim):
            g.ekle(v)
        if not gorunur:
            return
        islem, parcacik, tanitici, sure = veri.Islemci.sayaclar()
        self.yaz("kullanim", bicim.yuzde(c.kullanim))
        self.yaz("hiz", f"{bicim.ondalik(c.hiz, 2)} GHz")
        self.yaz("islem", str(islem))
        self.yaz("parcacik", str(parcacik))
        self.yaz("tanitici", str(tanitici))
        self.yaz("sure", bicim.sure(sure))
        self.yaz("sicaklik", f"{bicim.ondalik(c.sicaklik)} °C" if c.sicaklik is not None else "-")

    def ozet(self):
        return f"{bicim.yuzde(self.cpu.kullanim)}  {bicim.ondalik(self.cpu.hiz, 2)} GHz", ""


# --------------------------------------------------------------------- Bellek

class BellekKaynagi(Kaynak):
    renk_anahtari = "bellek"
    kisa_ad = "Bellek"

    def __init__(self):
        super().__init__()
        self.b = veri.Bellek()
        self.model.setText(f"{bicim.bayt(self.b.toplam)}")
        self.ana_grafik = Grafik("bellek", 1, 100.0)
        self.kutu = GrafikKutusu(self.ana_grafik, "Bellek kullanımı", bicim.bayt(self.b.toplam))
        self.grafik_alani.addWidget(self.kutu, 1)
        self.grafik_alani.addWidget(etiket("Bellek bileşimi"))
        self.cubuk = CubukGrafik()
        self.grafik_alani.addWidget(self.cubuk)

        self.buyuk_istatistik("kullanimda", "Kullanımda", 0, 0)
        self.buyuk_istatistik("kullanilabilir", "Kullanılabilir", 0, 1)
        self.buyuk_istatistik("ayrilan", "Kaydedilen", 1, 0)
        self.buyuk_istatistik("onbellek", "Önbelleğe alınan", 1, 1)
        self.buyuk_istatistik("takas", "Takas alanı (swap)", 2, 0)
        self.buyuk_istatistik("paylasilan", "Paylaşılan", 2, 1)
        self.kucuk_istatistik("toplam", "Toplam:")
        self.kucuk_istatistik("arabellek", "Arabellek:")
        self.kucuk_istatistik("kirli", "Değiştirilmiş:")
        self.kucuk_istatistik("cekirdek", "Çekirdek belleği:")
        self.kucuk_istatistik("bos", "Boş:")

    def guncelle(self, gorunur):
        b = self.b
        b.guncelle()
        self.ana_grafik.ekle(b.oran)
        if not gorunur:
            return
        T = b.toplam or 1
        self.cubuk.ayarla([
            (b.kullanilan / T, f"Kullanımda: {bicim.bayt(b.kullanilan)}"),
            (b.kirli / T, f"Değiştirilmiş: {bicim.bayt(b.kirli)}"),
            ((b.onbellek + b.arabellek) / T, f"Önbellek: {bicim.bayt(b.onbellek + b.arabellek)}"),
            (b.bos / T, f"Boş: {bicim.bayt(b.bos)}"),
        ])
        self.yaz("kullanimda", bicim.bayt(b.kullanilan))
        self.yaz("kullanilabilir", bicim.bayt(b.kullanilabilir))
        self.yaz("ayrilan", f"{bicim.ondalik(b.ayrilan / 2**30)}/{bicim.bayt(b.ayrilan_sinir)}")
        self.yaz("onbellek", bicim.bayt(b.onbellek))
        self.yaz("takas", f"{bicim.ondalik(b.takas_kullanilan / 2**30)}/{bicim.bayt(b.takas_toplam)}")
        self.yaz("paylasilan", bicim.bayt(b.paylasilan))
        self.yaz("toplam", bicim.bayt(b.toplam))
        self.yaz("arabellek", bicim.bayt(b.arabellek))
        self.yaz("kirli", bicim.bayt(b.kirli))
        self.yaz("cekirdek", bicim.bayt(b.cekirdek_bellek))
        self.yaz("bos", bicim.bayt(b.bos))

    def ozet(self):
        b = self.b
        return (f"{bicim.ondalik(b.kullanilan / 2**30)}/{bicim.bayt(b.toplam)} "
                f"({bicim.yuzde(b.oran)})"), ""


# ----------------------------------------------------------------------- Disk

class DiskKaynagi(Kaynak):
    renk_anahtari = "disk"

    def __init__(self, disk):
        self.d = disk
        self.kisa_ad = disk.baslik
        super().__init__()
        self.buyuk.setText(f"Disk {disk.sira}")
        self.model.setText(disk.model)
        self.ana_grafik = Grafik("disk", 1, 100.0)
        self.grafik_alani.addWidget(GrafikKutusu(self.ana_grafik, "Etkin süre"), 3)
        self.hiz_grafik = Grafik("disk", 2, None)
        self.hiz_kutu = GrafikKutusu(self.hiz_grafik, "Disk aktarım hızı", "", "60 saniye", "0")
        self.grafik_alani.addWidget(self.hiz_kutu, 2)

        self.buyuk_istatistik("etkin", "Etkin süre", 0, 0)
        self.buyuk_istatistik("yanit", "Ortalama yanıt süresi", 0, 1)
        renk = tema().renk["disk"].name()
        self.buyuk_istatistik("okuma", "Okuma hızı", 1, 0)
        self.buyuk_istatistik("yazma", "Yazma hızı", 1, 1)
        self._lejant(renk)
        self.kucuk_istatistik("kapasite", "Kapasite:").setText(bicim.bayt(disk.kapasite))
        self.kucuk_istatistik("tur", "Tür:").setText(disk.tur)
        self.kucuk_istatistik("aygit", "Aygıt:").setText(f"/dev/{disk.aygit}")
        self.kucuk_istatistik("noktalar", "Bağlama noktaları:")
        self._son_baglama = 0

    def _lejant(self, renk):
        # Okuma = düz çizgi, yazma = kesikli çizgi
        izgara = self.sol_izgara
        for satir, sutun, isaret in ((1, 0, "━━"), (1, 1, "┅┅")):
            kutu = izgara.itemAtPosition(satir, sutun).layout()
            e = kutu.itemAt(0).widget()
            e.setText(f'<span style="color:{renk}">{isaret}</span> {e.text()}')

    def guncelle_disk(self, istatistik, zaman, gorunur):
        d = self.d
        d.guncelle(istatistik, zaman)
        self.ana_grafik.ekle(d.etkin)
        self.hiz_grafik.ekle(d.okuma, d.yazma)
        if not gorunur:
            return
        self.hiz_kutu.sag_ust.setText(bicim.hiz_bayt(self.hiz_grafik.maks))
        self.yaz("etkin", bicim.yuzde(d.etkin))
        self.yaz("yanit", f"{bicim.ondalik(d.yanit)} ms")
        self.yaz("okuma", bicim.hiz_bayt(d.okuma))
        self.yaz("yazma", bicim.hiz_bayt(d.yazma))
        if zaman - self._son_baglama > 10:
            self._son_baglama = zaman
            self.yaz("noktalar", ", ".join(d.baglama_noktalari) or "-")

    def ozet(self):
        return self.d.tur, bicim.yuzde(self.d.etkin)


# ------------------------------------------------------------------------- Ağ

class AgKaynagi(Kaynak):
    renk_anahtari = "ag"

    def __init__(self, ag):
        self.a = ag
        self.kisa_ad = ag.tur
        super().__init__()
        self.model.setText(ag.arayuz)
        self.ana_grafik = Grafik("ag", 2, None)
        self.kutu = GrafikKutusu(self.ana_grafik, "Aktarım hızı", "")
        self.grafik_alani.addWidget(self.kutu, 1)
        renk = tema().renk["ag"].name()
        self.buyuk_istatistik("gonder", "Gönder", 0, 0)
        self.buyuk_istatistik("al", "Al", 1, 0)
        for satir, isaret in ((0, "┅┅"), (1, "━━")):
            e = self.sol_izgara.itemAtPosition(satir, 0).layout().itemAt(0).widget()
            e.setText(f'<span style="color:{renk}">{isaret}</span> {e.text()}')
        self.kucuk_istatistik("arayuz", "Bağdaştırıcı adı:").setText(ag.arayuz)
        if ag.kablosuz:
            self.kucuk_istatistik("ssid", "SSID:")
        self.kucuk_istatistik("tur", "Bağlantı türü:").setText(
            "802.11 (Kablosuz)" if ag.kablosuz else "Ethernet")
        self.kucuk_istatistik("ipv4", "IPv4 adresi:")
        self.kucuk_istatistik("ipv6", "IPv6 adresi:")
        if ag.kablosuz:
            self.kucuk_istatistik("sinyal", "Sinyal gücü:")
        self.kucuk_istatistik("hiz", "Bağlantı hızı:")
        self.kucuk_istatistik("surucu", "Sürücü:").setText(ag.surucu)

    def guncelle_ag(self, istatistik, zaman, gorunur):
        a = self.a
        a.guncelle(istatistik, zaman)
        # Seri 0 = al (düz, dolgulu), seri 1 = gönder (kesikli)
        self.ana_grafik.ekle(a.alim, a.gonderim)
        if not gorunur:
            return
        self.kutu.sag_ust.setText(bicim.hiz_bit(self.ana_grafik.maks))
        self.yaz("gonder", bicim.hiz_bit(a.gonderim))
        self.yaz("al", bicim.hiz_bit(a.alim))
        self.yaz("ssid", a.ssid or "-")
        self.yaz("ipv4", a.ipv4 or "-")
        self.yaz("ipv6", a.ipv6 or "-")
        self.yaz("sinyal", f"%{a.sinyal}" if a.sinyal is not None else "-")
        self.yaz("hiz", bicim.baglanti_hizi(a.hiz))

    def ozet(self):
        a = self.a
        if not a.bagli:
            return a.arayuz, "Bağlı değil"
        ust = a.ssid if a.kablosuz and a.ssid else a.arayuz
        return ust, f"G: {_kisa_bit(a.gonderim)} A: {_kisa_bit(a.alim)} Kb/sn"


def _kisa_bit(x):
    return bicim.ondalik(x / 1000, 0)


# ------------------------------------------------------------------------ GPU

class GpuKaynagi(Kaynak):
    renk_anahtari = "gpu"

    def __init__(self, gpu):
        self.g = gpu
        self.kisa_ad = f"GPU {gpu.sira}"
        super().__init__()
        self.model.setText(gpu.ad)
        gpu.guncelle()
        self.ana_grafik = Grafik("gpu", 1, 100.0)
        self.grafik_alani.addWidget(GrafikKutusu(self.ana_grafik, "Kullanım"), 3)
        alt = QHBoxLayout()
        alt.setSpacing(16)
        self.ozel_grafik = Grafik("gpu", 1, 100.0)
        self.ozel_kutu = GrafikKutusu(self.ozel_grafik, "Ayrılmış GPU belleği kullanımı",
                                      bicim.bayt(gpu.ozel_toplam), "", "")
        alt.addWidget(self.ozel_kutu)
        self.paylasilan_grafik = None
        if gpu.paylasilan_toplam:
            self.paylasilan_grafik = Grafik("gpu", 1, 100.0)
            self.paylasilan_kutu = GrafikKutusu(self.paylasilan_grafik,
                                                "Paylaşılan GPU belleği kullanımı",
                                                bicim.bayt(gpu.paylasilan_toplam), "", "")
            alt.addWidget(self.paylasilan_kutu)
        kap = QWidget()
        kap.setLayout(alt)
        alt.setContentsMargins(0, 0, 0, 0)
        self.grafik_alani.addWidget(kap, 2)

        self.buyuk_istatistik("kullanim", "Kullanım", 0, 0)
        self.buyuk_istatistik("ozel", "Ayrılmış GPU belleği", 0, 1)
        self.buyuk_istatistik("gpu_bellek", "GPU belleği", 1, 0)
        if gpu.paylasilan_toplam:
            self.buyuk_istatistik("paylasilan", "Paylaşılan GPU belleği", 1, 1)
        self.kucuk_istatistik("surucu", "Sürücü:").setText(gpu.surucu)
        konum = os.path.basename(os.path.realpath(gpu.kok))
        self.kucuk_istatistik("konum", "Fiziksel konum:").setText(f"PCI {konum}")
        self.kucuk_istatistik("sicaklik", "GPU sıcaklığı:")
        self.kucuk_istatistik("saat", "Çekirdek saati:")
        self.kucuk_istatistik("bellek_saat", "Bellek saati:")
        self.kucuk_istatistik("bellek_kullanim", "Bellek denetleyici yükü:")
        self.kucuk_istatistik("guc", "Güç:")

    def guncelle(self, gorunur):
        g = self.g
        g.guncelle()
        self.ana_grafik.ekle(g.kullanim or 0)
        if g.ozel_toplam:
            self.ozel_grafik.ekle(100 * (g.ozel_kullanilan or 0) / g.ozel_toplam)
        if self.paylasilan_grafik and g.paylasilan_toplam:
            self.paylasilan_grafik.ekle(100 * (g.paylasilan_kullanilan or 0) / g.paylasilan_toplam)
        if not gorunur:
            return
        self.yaz("kullanim", bicim.yuzde(g.kullanim))
        if g.ozel_toplam:
            self.yaz("ozel", f"{bicim.ondalik((g.ozel_kullanilan or 0) / 2**30)}/{bicim.bayt(g.ozel_toplam)}")
        toplam = (g.ozel_toplam or 0) + (g.paylasilan_toplam or 0)
        kullanilan = (g.ozel_kullanilan or 0) + (g.paylasilan_kullanilan or 0)
        if toplam:
            self.yaz("gpu_bellek", f"{bicim.ondalik(kullanilan / 2**30)}/{bicim.bayt(toplam)}")
        if g.paylasilan_toplam:
            self.yaz("paylasilan",
                     f"{bicim.ondalik((g.paylasilan_kullanilan or 0) / 2**30)}/{bicim.bayt(g.paylasilan_toplam)}")
        self.yaz("sicaklik", f"{bicim.ondalik(g.sicaklik, 0)} °C" if g.sicaklik is not None else "-")
        self.yaz("saat", f"{int(g.saat)} MHz" if g.saat else "-")
        self.yaz("bellek_saat", f"{int(g.bellek_saat)} MHz" if g.bellek_saat else "-")
        self.yaz("bellek_kullanim", bicim.yuzde(g.bellek_kullanim))
        self.yaz("guc", f"{bicim.ondalik(g.guc)} W" if g.guc is not None else "-")

    def ozet(self):
        g = self.g
        ad = g.ad
        alt = bicim.yuzde(g.kullanim)
        if g.sicaklik is not None:
            alt += f" ({bicim.ondalik(g.sicaklik, 0)} °C)"
        return ad, alt


# --------------------------------------------------------------- Sayfanın kendisi

class PerformansSayfasi(QWidget):
    def __init__(self):
        super().__init__()
        d = QHBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)

        self.liste_kap = QWidget()
        self.liste = QVBoxLayout(self.liste_kap)
        self.liste.setContentsMargins(6, 6, 6, 6)
        self.liste.setSpacing(2)
        kaydir = QScrollArea()
        kaydir.setWidgetResizable(True)
        kaydir.setWidget(self.liste_kap)
        kaydir.setFixedWidth(250)
        self.liste_kap.setMinimumWidth(0)
        kaydir.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        d.addWidget(kaydir)
        cizgi = QFrame()
        cizgi.setFixedWidth(1)
        cizgi.setObjectName("ayirici")
        self.cizgi = cizgi
        d.addWidget(cizgi)

        self.yigin = QStackedWidget()
        d.addWidget(self.yigin, 1)

        self.cpu = CpuKaynagi()
        self.bellek = BellekKaynagi()
        self.diskler = [DiskKaynagi(x) for x in veri.diskleri_bul()]
        self.aglar = [AgKaynagi(x) for x in veri.aglari_bul()]
        self.gpular = [GpuKaynagi(x) for x in veri.gpulari_bul()]
        self.kaynaklar = [self.cpu, self.bellek, *self.diskler, *self.aglar, *self.gpular]
        self.ogeler = []
        for k in self.kaynaklar:
            o = KaynakOgesi(k)
            o.tiklandi.connect(self.sec)
            self.liste.addWidget(o)
            self.ogeler.append(o)
            self.yigin.addWidget(k)
        self.liste.addStretch()
        self.sec(self.cpu)
        self._son_baglama = 0
        self.tema_uygula()

    def tema_uygula(self):
        self.cizgi.setStyleSheet(f"background: {tema().ayirici.name()};")

    def sec(self, kaynak):
        self.yigin.setCurrentWidget(kaynak)
        for o in self.ogeler:
            o.secili_yap(o.kaynak is kaynak)
        self.guncelle_gorunum()

    def guncelle_gorunum(self):
        for o in self.ogeler:
            o.yenile()

    def guncelle(self, sayfa_gorunur):
        zaman = time.monotonic()
        secili = self.yigin.currentWidget()
        self.cpu.guncelle(sayfa_gorunur and secili is self.cpu)
        self.bellek.guncelle(sayfa_gorunur and secili is self.bellek)
        if self.diskler:
            if zaman - self._son_baglama > 30:
                self._son_baglama = zaman
                veri.baglama_noktalarini_guncelle([k.d for k in self.diskler])
            ist = veri.Disk.istatistik()
            for k in self.diskler:
                k.guncelle_disk(ist, zaman, sayfa_gorunur and secili is k)
        if self.aglar:
            ist = veri.Ag.istatistik()
            for k in self.aglar:
                k.guncelle_ag(ist, zaman, sayfa_gorunur and secili is k)
        for k in self.gpular:
            k.guncelle(sayfa_gorunur and secili is k)
        if sayfa_gorunur:
            self.guncelle_gorunum()
