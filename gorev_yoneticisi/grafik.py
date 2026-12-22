# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""Windows 11 Görev Yöneticisi tarzı kayan çizgi grafikleri ve çizilmiş simgeler."""

import math
from collections import deque

from PyQt5.QtCore import QPointF, QRectF, QSize, Qt
from PyQt5.QtGui import (QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap,
                         QPolygonF)
from PyQt5.QtWidgets import QSizePolicy, QWidget

from .tema import tema

NOKTA = 60  # 60 saniyelik geçmiş


class Seri:
    def __init__(self, uzunluk=NOKTA, kesikli=False):
        self.veri = deque(maxlen=uzunluk)
        self.kesikli = kesikli

    def ekle(self, x):
        self.veri.append(float(x or 0))


def guzel_ust_sinir(x):
    """Ağ/disk grafiklerinin üst sınırı için yuvarlak bir değer seç."""
    if x <= 0:
        return 1
    us = 10 ** math.floor(math.log10(x))
    for k in (1, 2, 5, 10):
        if x <= k * us:
            return k * us
    return 10 * us


class Grafik(QWidget):
    """Izgaralı, dolgulu, sağdan sola kayan grafik.

    sabit_maks verilirse ölçek sabittir (ör. %100), verilmezse otomatik ölçeklenir.
    """

    def __init__(self, renk_anahtari, seri_sayisi=1, sabit_maks=100.0,
                 kompakt=False, parent=None):
        super().__init__(parent)
        self.renk_anahtari = renk_anahtari
        self.seriler = [Seri(kesikli=(i == 1)) for i in range(seri_sayisi)]
        self.sabit_maks = sabit_maks
        self.kompakt = kompakt
        self.kayma = 0
        self.maks = sabit_maks or 1
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        if kompakt:
            self.setFixedSize(68, 46)
        else:
            self.setMinimumHeight(80)

    def renk(self):
        return tema().renk[self.renk_anahtari]

    def ekle(self, *degerler):
        for s, d in zip(self.seriler, degerler):
            s.ekle(d)
        self.kayma = (self.kayma + 1) % 6
        if self.sabit_maks is None:
            tepe = max((max(s.veri, default=0) for s in self.seriler), default=0)
            self.maks = guzel_ust_sinir(tepe * 1.1)
        self.update()

    def doldur(self, gecmis_listesi):
        """Başka bir grafikle aynı geçmişi paylaşmak için."""
        for s, g in zip(self.seriler, gecmis_listesi):
            s.veri = g
        self.update()

    def paintEvent(self, _):
        t = tema()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        renk = self.renk()

        p.fillRect(r, t.grafik_zemin)
        # Izgara
        izgara = QColor(renk)
        izgara.setAlpha(t.izgara_alfa)
        p.setPen(QPen(izgara, 1))
        if not self.kompakt:
            satir = 10
            for i in range(1, satir):
                y = r.top() + r.height() * i / satir
                p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            hucre = r.width() / 10
            adim = hucre / 6
            x = r.right() - self.kayma * adim
            while x > r.left():
                p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
                x -= hucre

        # Seriler
        for s in self.seriler:
            veri = list(s.veri)
            n = len(veri)
            if n < 2:
                continue
            maks = self.maks or 1
            noktalar = []
            adim = r.width() / (NOKTA - 1)
            for i, v in enumerate(veri):
                x = r.right() - (n - 1 - i) * adim
                y = r.bottom() - r.height() * min(1.0, max(0.0, v / maks))
                noktalar.append(QPointF(x, y))
            yol = QPainterPath()
            yol.moveTo(noktalar[0])
            for nk in noktalar[1:]:
                yol.lineTo(nk)
            if not s.kesikli:
                dolgu = QPainterPath(yol)
                dolgu.lineTo(r.right(), r.bottom())
                dolgu.lineTo(noktalar[0].x(), r.bottom())
                dolgu.closeSubpath()
                d = QColor(renk)
                d.setAlpha(55 if t.koyu else 40)
                p.fillPath(dolgu, d)
            kalem = QPen(renk, 1.2 if self.kompakt else 1.5)
            if s.kesikli:
                kalem.setStyle(Qt.DashLine)
            p.setPen(kalem)
            p.setBrush(Qt.NoBrush)
            p.drawPath(yol)

        p.setPen(QPen(renk, 1))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)
        p.end()


class CubukGrafik(QWidget):
    """Bellek bileşimi çubuğu: kullanımda / değiştirilmiş / önbellek / boş."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(46)
        self.parcalar = []  # (oran, ipucu)
        self.setMouseTracking(True)

    def ayarla(self, parcalar):
        self.parcalar = parcalar
        self.update()

    def _dilimler(self):
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        x = r.left()
        sonuc = []
        for oran, ipucu in self.parcalar:
            w = r.width() * max(0.0, oran)
            sonuc.append((QRectF(x, r.top(), w, r.height()), ipucu))
            x += w
        return r, sonuc

    def mouseMoveEvent(self, e):
        _, dilimler = self._dilimler()
        for d, ipucu in dilimler:
            if d.contains(QPointF(e.pos())):
                self.setToolTip(ipucu)
                return
        self.setToolTip("")

    def paintEvent(self, _):
        t = tema()
        renk = t.renk["bellek"]
        p = QPainter(self)
        r, dilimler = self._dilimler()
        p.fillRect(r, t.grafik_zemin)
        alfalar = [90, 50, 22, 0]
        for i, (d, _) in enumerate(dilimler):
            c = QColor(renk)
            c.setAlpha(alfalar[min(i, 3)])
            p.fillRect(d, c)
            if i < len(dilimler) - 1:
                p.setPen(QPen(renk, 1))
                p.drawLine(d.topRight(), d.bottomRight())
        p.setPen(QPen(renk, 1))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)
        p.end()


# ---------------------------------------------------------------- Simgeler

def simge(ad, renk, boyut=20):
    """Gezinti çubuğu için Fluent tarzı ince çizgili simgeler çizer."""
    olcek = 2
    pm = QPixmap(boyut * olcek, boyut * olcek)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(boyut * olcek / 20.0, boyut * olcek / 20.0)
    kalem = QPen(renk, 1.3)
    kalem.setCapStyle(Qt.RoundCap)
    kalem.setJoinStyle(Qt.RoundJoin)
    p.setPen(kalem)
    p.setBrush(Qt.NoBrush)

    if ad == "islemler":
        for x, y in ((3, 3), (11, 3), (3, 11), (11, 11)):
            p.drawRoundedRect(QRectF(x, y, 6, 6), 1.5, 1.5)
    elif ad == "performans":
        p.drawRoundedRect(QRectF(2.5, 3.5, 15, 13), 2, 2)
        p.drawPolyline(QPolygonF([QPointF(5, 12), QPointF(8, 8.5), QPointF(10.5, 11),
                                  QPointF(15, 6.5)]))
    elif ad == "baslangic":
        p.drawArc(QRectF(3, 4, 14, 14), 0 * 16, 180 * 16)
        p.drawLine(QPointF(3, 11), QPointF(17, 11))
        p.drawLine(QPointF(10, 11), QPointF(13, 6.5))
        p.drawEllipse(QPointF(10, 11), 1, 1)
    elif ad == "ayrintilar":
        for y in (5, 10, 15):
            p.drawEllipse(QPointF(4, y), 0.8, 0.8)
            p.drawLine(QPointF(7, y), QPointF(17, y))
    elif ad == "hizmetler":
        merkez = QPointF(10, 10)
        for i in range(8):
            a = math.radians(i * 45)
            p.drawLine(QPointF(10 + 5.2 * math.cos(a), 10 + 5.2 * math.sin(a)),
                       QPointF(10 + 7.3 * math.cos(a), 10 + 7.3 * math.sin(a)))
        p.drawEllipse(merkez, 5.2, 5.2)
        p.drawEllipse(merkez, 2, 2)
    elif ad == "ayarlar":
        merkez = QPointF(10, 10)
        yol = QPainterPath()
        for i in range(16):
            a = math.radians(i * 22.5 - 90)
            rr = 7.5 if i % 2 == 0 else 5.8
            nk = QPointF(10 + rr * math.cos(a), 10 + rr * math.sin(a))
            yol.moveTo(nk) if i == 0 else yol.lineTo(nk)
        yol.closeSubpath()
        p.drawPath(yol)
        p.drawEllipse(merkez, 2.4, 2.4)
    elif ad == "menu":
        for y in (5.5, 10, 14.5):
            p.drawLine(QPointF(3, y), QPointF(17, y))
    elif ad == "calistir":
        p.drawRoundedRect(QRectF(3, 3, 14, 14), 2, 2)
        p.drawLine(QPointF(10, 7), QPointF(10, 13))
        p.drawLine(QPointF(7, 10), QPointF(13, 10))
    elif ad == "sonlandir":
        p.drawEllipse(QPointF(10, 10), 7, 7)
        p.drawLine(QPointF(5.2, 14.8), QPointF(14.8, 5.2))
    elif ad == "arama":
        p.drawEllipse(QPointF(8.5, 8.5), 5, 5)
        p.drawLine(QPointF(12.2, 12.2), QPointF(17, 17))
    elif ad == "etkin":
        p.drawEllipse(QPointF(10, 10), 7, 7)
        p.drawPolyline(QPolygonF([QPointF(6.5, 10), QPointF(9, 12.5), QPointF(13.5, 7.5)]))
    elif ad == "devre_disi":
        p.drawEllipse(QPointF(10, 10), 7, 7)
        p.drawLine(QPointF(7, 10), QPointF(13, 10))
    elif ad == "yeniden":
        p.drawArc(QRectF(4, 4, 12, 12), 60 * 16, 290 * 16)
        p.drawPolyline(QPolygonF([QPointF(13, 2.5), QPointF(13.5, 5.5), QPointF(10.5, 6)]))
    elif ad == "uygulama":
        p.drawRoundedRect(QRectF(3, 4, 14, 12), 2, 2)
        p.drawLine(QPointF(3, 7.5), QPointF(17, 7.5))
    p.end()
    pm.setDevicePixelRatio(olcek)
    return QIcon(pm)


_ikon_onbellek = {}


def islem_simgesi(ad, exe=""):
    """İşlem adından tema simgesi bul; bulunamazsa genel uygulama simgesi."""
    anahtar = ad
    if anahtar in _ikon_onbellek:
        return _ikon_onbellek[anahtar]
    adaylar = [ad, ad.lower(), ad.lower().split("-")[0], ad.lower().split(".")[0],
               f"org.kde.{ad.lower()}"]
    ikon = None
    for a in adaylar:
        if a and QIcon.hasThemeIcon(a):
            ikon = QIcon.fromTheme(a)
            break
    if ikon is None:
        ikon = QIcon.fromTheme("application-x-executable")
        if ikon.isNull():
            ikon = simge("uygulama", tema().ikincil, 16)
    _ikon_onbellek[anahtar] = ikon
    return ikon


SIMGE_BOYUT = QSize(16, 16)
