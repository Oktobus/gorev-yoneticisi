# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""Sayıları Türkçe biçimde (ondalık virgülle) gösterme yardımcıları."""


def ondalik(x, basamak=1):
    return f"{x:.{basamak}f}".replace(".", ",")


def bayt(x, basamak=1):
    if x is None:
        return "-"
    birimler = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    x = float(x)
    while abs(x) >= 1024 and i < len(birimler) - 1:
        x /= 1024
        i += 1
    if i == 0:
        return f"{int(x)} B"
    return f"{ondalik(x, basamak)} {birimler[i]}"


def bellek_mb(x):
    """İşlem listesi için Windows tarzı MB gösterimi."""
    return f"{ondalik(x / 1048576, 1)} MB"


def hiz_bayt(x):
    """Saniyede bayt -> KB/sn, MB/sn."""
    if x < 1024 * 1024:
        return f"{ondalik(x / 1024, 0 if x >= 100 * 1024 else 1)} KB/sn"
    return f"{ondalik(x / 1048576, 1)} MB/sn"


def hiz_disk_kisa(x):
    return f"{ondalik(x / 1048576, 1)} MB/sn"


def hiz_bit(x):
    """Saniyede bit -> Kb/sn, Mb/sn, Gb/sn."""
    if x < 1000 * 1000:
        return f"{ondalik(x / 1000, 0)} Kb/sn"
    if x < 1000 ** 3:
        return f"{ondalik(x / 1e6, 1)} Mb/sn"
    return f"{ondalik(x / 1e9, 1)} Gb/sn"


def sure(saniye):
    saniye = int(saniye)
    g, kalan = divmod(saniye, 86400)
    s, kalan = divmod(kalan, 3600)
    d, sn = divmod(kalan, 60)
    return f"{g}:{s:02d}:{d:02d}:{sn:02d}"


def yuzde(x):
    return "-" if x is None else f"%{int(round(x))}"


def baglanti_hizi(metin):
    """'650.0 Mbps' -> '650 Mbps'"""
    if not metin:
        return "-"
    parca = metin.split()
    try:
        x = float(parca[0])
    except (ValueError, IndexError):
        return metin
    sayi = str(int(x)) if x == int(x) else ondalik(x)
    return f"{sayi} {parca[1] if len(parca) > 1 else 'Mbps'}"
