#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve NOTICE dosyalarına bakın.
"""KDE Plasma'da Ctrl+Shift+Esc kısayolunu Görev Yöneticisi'ne bağlar veya kaldırır.

Kullanım: kisayol.py [bagla|kaldir|durum]
"""

import subprocess
import sys

from PyQt5.QtCore import QCoreApplication, QMetaType, QVariant
from PyQt5.QtDBus import QDBusArgument, QDBusConnection, QDBusInterface

CTRL, SHIFT, ESC = 0x04000000, 0x02000000, 0x01000000
TUS = CTRL | SHIFT | ESC
EYLEM = ["gorev-yoneticisi.desktop", "_launch", "Görev Yöneticisi", "Görev Yöneticisi"]

# KGlobalAccel bayrakları: SetPresent (2) kısayolu klavyeden dinlenir hâle getirir,
# NoAutoloading (4) kayıtlı değer yerine verilen tuşu kullanır.
SET_PRESENT, NO_AUTOLOADING = 2, 4


def bayrak(deger):
    v = QVariant(deger)
    v.convert(QMetaType.UInt)
    return v


def tus_listesi(tuslar):
    arg = QDBusArgument()
    arg.beginArray(QMetaType.Int)
    for t in tuslar:
        arg.add(t, QMetaType.Int)
    arg.endArray()
    return arg


def metin_listesi(liste):
    arg = QDBusArgument()
    arg.beginArray(QMetaType.QString)
    for m in liste:
        arg.add(m, QMetaType.QString)
    arg.endArray()
    return arg


def sag_tus_uyarisi():
    """Sağ Ctrl + sağ Shift düzen değiştirmeye atanmışsa kısayol sağ tuşlarla çalışmaz."""
    try:
        cikti = subprocess.run(["setxkbmap", "-query"], capture_output=True, text=True,
                               timeout=2).stdout
    except (OSError, subprocess.SubprocessError):
        return
    secenekler = next((satir.split(":", 1)[1].strip() for satir in cikti.splitlines()
                       if satir.startswith("options:")), "")
    if "grp:rctrl_rshift_toggle" in secenekler.split(","):
        print("Uyarı: klavyede sağ Ctrl + sağ Shift düzen değiştirmeye atanmış "
              "(grp:rctrl_rshift_toggle);\n"
              "  kısayol bu yüzden sağdaki tuşlarla çalışmaz. Sistem Ayarları → Giriş "
              "Aygıtları → Klavye → Gelişmiş bölümünden bu seçeneği kaldırın.")


def main():
    QCoreApplication(sys.argv)
    komut = sys.argv[1] if len(sys.argv) > 1 else "durum"
    i = QDBusInterface("org.kde.kglobalaccel", "/kglobalaccel", "org.kde.KGlobalAccel",
                       QDBusConnection.sessionBus())
    if not i.isValid():
        print("KDE kısayol servisine (kglobalaccel) ulaşılamadı.")
        return 1

    if komut == "bagla":
        sahip = i.call("action", TUS).arguments()
        if sahip and sahip[0] and sahip[0][0] != EYLEM[0]:
            print(f"Ctrl+Shift+Esc şu an '{sahip[0][1]}' ({sahip[0][2]}) eylemine bağlı; "
                  "üzerine yazılıyor.")
        r = i.call("doRegister", metin_listesi(EYLEM))
        if r.errorMessage():
            print("Kayıt hatası:", r.errorMessage())
            return 1
        # setForeignShortcut yalnızca ayarı kaydeder; kısayolu etkinleştirmez.
        r = i.call("setShortcut", metin_listesi(EYLEM), tus_listesi([TUS]),
                   bayrak(SET_PRESENT | NO_AUTOLOADING))
        if r.errorMessage():
            print("Kısayol atama hatası:", r.errorMessage())
            return 1
        print("Ctrl+Shift+Esc → Görev Yöneticisi olarak ayarlandı.")
    elif komut == "kaldir":
        i.call("setShortcut", metin_listesi(EYLEM), tus_listesi([]), bayrak(NO_AUTOLOADING))
        i.call("unregister", EYLEM[0], EYLEM[1])
        print("Kısayol kaldırıldı.")

    if komut == "bagla":
        bilesen = QDBusInterface("org.kde.kglobalaccel", "/component/gorev_yoneticisi_desktop",
                                 "org.kde.kglobalaccel.Component", QDBusConnection.sessionBus())
        etkin = bilesen.call("isActive").arguments()
        if not (etkin and etkin[0]):
            print("Uyarı: kısayol kaydedildi ancak etkin görünmüyor; oturumu kapatıp açın.")
    sag_tus_uyarisi()
    sahip = i.call("action", TUS).arguments()
    print("Ctrl+Shift+Esc şu an:", sahip[0][2] + " / " + sahip[0][3]
          if sahip and sahip[0] else "atanmamış")
    return 0


if __name__ == "__main__":
    sys.exit(main())
