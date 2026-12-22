#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""README için ekran görüntülerini ve tanıtım görselini üretir.

Kişisel bilgiler (Wi-Fi adı, IP adresleri, pencere başlıkları, kullanıcı adı,
ev dizini yolları) görüntülere girmeden önce maskelenir.

Kullanım: [GIZLE="işlem1,işlem2"] python3 araclar/ekran_goruntusu.py [çıktı_dizini]
"""

import getpass
import multiprocessing
import os
import sys
import time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from PyQt5.QtCore import QPointF, QRectF, Qt, QTimer  # noqa: E402
from PyQt5.QtGui import (QColor, QFont, QIcon, QImage, QLinearGradient,  # noqa: E402
                         QPainter, QPainterPath, QPixmap)
from PyQt5.QtWidgets import QApplication  # noqa: E402

from gorev_yoneticisi import veri  # noqa: E402

CIKTI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "docs", "ekran-goruntuleri")
KULLANICI = getpass.getuser()
EV = os.path.expanduser("~")
# Görüntüde görünmesini istemediğiniz işlemler: GIZLE="ad1,ad2" python3 ...
GIZLE = tuple(["ekran_goruntusu"] + [x.strip().lower() for x in
                                     os.environ.get("GIZLE", "").split(",") if x.strip()])


# ------------------------------------------------------------- Gizlilik maskesi

def maskele():
    eski_ayrinti = veri.Ag._ayrinti

    def ayrinti(self):
        eski_ayrinti(self)
        self.ssid = "Ev Ağı 5G" if self.kablosuz else ""
        self.ipv4 = "192.168.1.100" if self.ipv4 else ""
        self.ipv6 = "fe80::1a2b:3c4d:5e6f:7a8b" if self.ipv6 else ""
    veri.Ag._ayrinti = ayrinti

    veri.pencereleri_oku_asil = veri.pencereleri_oku
    veri.pencereleri_oku = lambda: {pid: "" for pid in veri.pencereleri_oku_asil()}

    eski_guncelle = veri.IslemListesi.guncelle

    def guncelle(self):
        sonuc = eski_guncelle(self)
        temiz = {}
        for pid, b in sonuc.items():
            metin = (b.ad + " " + b.komut).lower()
            if any(g in metin for g in GIZLE):
                continue
            b.komut = b.komut.replace(EV, "/home/kullanici")
            b.exe = b.exe.replace(EV, "/home/kullanici")
            if b.kullanici == KULLANICI:
                b.kullanici = "kullanici"
            temiz[pid] = b
        self.islemler = temiz
        return temiz
    veri.IslemListesi.guncelle = guncelle


# ------------------------------------------------------- Grafikler için yük üret

def yuk_uret(sure):
    son = time.time() + sure
    while time.time() < son:
        t = time.time()
        while time.time() - t < 0.35:
            pass
        time.sleep(0.5 + (hash(time.time()) % 10) / 10)


# --------------------------------------------------------------- Tanıtım görseli

def yuvarlak_resim(p, resim, hedef, yaricap=14, golge=True):
    if golge:
        for i in range(18, 0, -2):
            c = QColor(0, 0, 0, 7)
            p.setPen(Qt.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(hedef.adjusted(-i, -i + 10, i, i + 10), yaricap + i, yaricap + i)
    yol = QPainterPath()
    yol.addRoundedRect(hedef, yaricap, yaricap)
    p.save()
    p.setClipPath(yol)
    p.drawImage(hedef, resim)
    p.restore()


def tanitim_gorseli(cikti):
    G, Y = 1600, 800
    img = QImage(G, Y, QImage.Format_ARGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.SmoothPixmapTransform)
    gr = QLinearGradient(0, 0, G, Y)
    gr.setColorAt(0, QColor("#0b1a2e"))
    gr.setColorAt(0.55, QColor("#10365f"))
    gr.setColorAt(1, QColor("#1b6fb5"))
    p.fillRect(img.rect(), gr)
    # hafif ızgara
    p.setPen(QColor(255, 255, 255, 14))
    for x in range(0, G, 40):
        p.drawLine(x, 0, x, Y)
    for y in range(0, Y, 40):
        p.drawLine(0, y, G, y)

    ikon = QIcon(os.path.join(KOK, "assets", "gorev-yoneticisi.svg")).pixmap(112, 112)
    p.drawPixmap(80, 96, ikon)
    p.setPen(QColor("#ffffff"))
    f = QFont()
    f.setPixelSize(64)
    f.setWeight(QFont.DemiBold)
    p.setFont(f)
    p.drawText(QRectF(80, 230, 560, 80), Qt.AlignLeft | Qt.AlignVCenter, "Görev Yöneticisi")
    f.setPixelSize(27)
    f.setWeight(QFont.Normal)
    p.setFont(f)
    p.setPen(QColor(255, 255, 255, 215))
    p.drawText(QRectF(82, 318, 500, 140), Qt.AlignLeft | Qt.TextWordWrap,
               "Linux için Windows 11 tarzı görev yöneticisi. CPU, bellek, disk, ağ ve GPU "
               "tek bakışta.")
    # etiketler
    f.setPixelSize(20)
    p.setFont(f)
    x = 82
    for etiket in ("KDE Plasma", "Python", "PyQt5", "AMD · NVIDIA"):
        w = p.fontMetrics().horizontalAdvance(etiket) + 32
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255, 30))
        p.drawRoundedRect(QRectF(x, 486, w, 40), 20, 20)
        p.setPen(QColor("#ffffff"))
        p.drawText(QRectF(x, 486, w, 40), Qt.AlignCenter, etiket)
        x += w + 12

    arka = QImage(os.path.join(cikti, "islemler-acik.png"))
    on = QImage(os.path.join(cikti, "performans-cpu-koyu.png"))
    if not arka.isNull():
        yuvarlak_resim(p, arka, QRectF(860, 60, 700, 700 * arka.height() / arka.width()))
    if not on.isNull():
        yuvarlak_resim(p, on, QRectF(640, 250, 780, 780 * on.height() / on.width()))
    p.end()
    img.save(os.path.join(os.path.dirname(cikti), "tanitim.png"))


# ------------------------------------------------------------------- Ana akış

def main():
    os.makedirs(CIKTI, exist_ok=True)
    maskele()
    yukler = [multiprocessing.Process(target=yuk_uret, args=(75,), name="yuk-uretici")
              for _ in range(3)]
    for y in yukler:
        y.start()

    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    uyg = QApplication(sys.argv)
    uyg.setStyle("Fusion")
    from gorev_yoneticisi.ana import AnaPencere
    p = AnaPencere()
    p.hiz_ayarla(1000)
    p.setWindowFlag(Qt.WindowStaysOnTopHint, False)
    p.resize(1200, 780)
    p.show()
    perf = p.performans

    def perf_sec(i, cekirdek=False):
        p.sayfa_sec(1)
        perf.sec(perf.kaynaklar[i])
        perf.cpu.yigin.setCurrentIndex(1 if cekirdek else 0)

    gpu = len(perf.kaynaklar) - 1
    ag = 2 + len(perf.diskler)
    adimlar = [
        ("", lambda: (p.tema_degistir("koyu"), perf_sec(0)), int(os.environ.get("ISINMA_MS", "50000"))),
        ("performans-cpu-koyu", lambda: perf_sec(0, True), 1500),
        ("performans-cekirdekler-koyu", lambda: perf_sec(1), 1500),
        ("performans-bellek-koyu", lambda: perf_sec(ag), 1500),
        ("performans-ag-koyu", lambda: perf_sec(2), 1500),
        ("performans-disk-koyu", lambda: perf_sec(gpu), 1500),
        ("performans-gpu-koyu", lambda: p.sayfa_sec(0), 4000),
        ("islemler-koyu", lambda: p.sayfa_sec(4), 4000),
        ("hizmetler-koyu", lambda: p.sayfa_sec(5), 1500),
        ("ayarlar-koyu", lambda: (p.tema_degistir("acik"), p.sayfa_sec(0)), 3000),
        ("islemler-acik", lambda: perf_sec(0), 1500),
        ("performans-cpu-acik", lambda: perf_sec(gpu), 1500),
        ("performans-gpu-acik", lambda: None, 500),
    ]

    def calis(i=0):
        if i >= len(adimlar):
            tanitim_gorseli(CIKTI)
            p.tema_degistir(p.ayarlar.value("tema", "koyu"))
            uyg.quit()
            return
        ad, sonraki, bekle = adimlar[i]
        if ad:
            p.grab().save(os.path.join(CIKTI, ad + ".png"))
            print("kaydedildi:", ad)
        sonraki()
        QTimer.singleShot(bekle, lambda: calis(i + 1))

    QTimer.singleShot(300, calis)
    uyg.exec_()
    for y in yukler:
        y.terminate()


if __name__ == "__main__":
    main()
