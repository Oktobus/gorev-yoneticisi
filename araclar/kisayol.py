#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""KDE Plasma'da Ctrl+Shift+Esc kısayolunu Görev Yöneticisi'ne bağlar veya kaldırır.

Kullanım: kisayol.py [bagla|kaldir|durum]
"""

import sys

from PyQt5.QtCore import QCoreApplication, QMetaType
from PyQt5.QtDBus import QDBusArgument, QDBusConnection, QDBusInterface

CTRL, SHIFT, ESC = 0x04000000, 0x02000000, 0x01000000
TUS = CTRL | SHIFT | ESC
EYLEM = ["gorev-yoneticisi.desktop", "_launch", "Görev Yöneticisi", "Görev Yöneticisi"]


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
        r = i.call("setForeignShortcut", metin_listesi(EYLEM), tus_listesi([TUS]))
        if r.errorMessage():
            print("Kısayol atama hatası:", r.errorMessage())
            return 1
        print("Ctrl+Shift+Esc → Görev Yöneticisi olarak ayarlandı.")
    elif komut == "kaldir":
        i.call("setForeignShortcut", metin_listesi(EYLEM), tus_listesi([]))
        i.call("unregister", EYLEM[0], EYLEM[1])
        print("Kısayol kaldırıldı.")

    sahip = i.call("action", TUS).arguments()
    print("Ctrl+Shift+Esc şu an:", sahip[0][2] + " / " + sahip[0][3]
          if sahip and sahip[0] else "atanmamış")
    return 0


if __name__ == "__main__":
    sys.exit(main())
