# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve NOTICE dosyalarına bakın.
"""X11'de pencere yöneticisinin etkin saydığı pencereyi okur (_NET_ACTIVE_WINDOW).

Qt, yeni gösterilen bir pencerenin etkinleştiğini bazen geç öğrenir. Aç/kapat kararında
pencere yöneticisinin bilgisi daha güvenilirdir. X11 yoksa None döner.
"""

import ctypes
import ctypes.util

_x = None
_ekran = None
_atom = None


def _hazirla():
    global _x, _ekran, _atom
    if _x is not None:
        return _ekran is not None
    try:
        _x = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
    except OSError:
        _x = False
        return False
    _x.XOpenDisplay.restype = ctypes.c_void_p
    _x.XOpenDisplay.argtypes = [ctypes.c_char_p]
    _x.XDefaultRootWindow.restype = ctypes.c_ulong
    _x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
    _x.XInternAtom.restype = ctypes.c_ulong
    _x.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
    _x.XGetWindowProperty.argtypes = [
        ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_long, ctypes.c_long,
        ctypes.c_int, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
        ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_ulong),
        ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_void_p)]
    _x.XFree.argtypes = [ctypes.c_void_p]
    ekran = _x.XOpenDisplay(None)
    if not ekran:
        return False
    _ekran = ctypes.c_void_p(ekran)
    _atom = _x.XInternAtom(_ekran, b"_NET_ACTIVE_WINDOW", 0)
    return True


def etkin_pencere():
    """Etkin pencerenin X kimliği; okunamazsa None."""
    if not _hazirla():
        return None
    tur, bicim = ctypes.c_ulong(), ctypes.c_int()
    adet, kalan, veri = ctypes.c_ulong(), ctypes.c_ulong(), ctypes.c_void_p()
    XA_WINDOW = 33
    durum = _x.XGetWindowProperty(_ekran, _x.XDefaultRootWindow(_ekran), _atom, 0, 1, 0,
                                  XA_WINDOW, ctypes.byref(tur), ctypes.byref(bicim),
                                  ctypes.byref(adet), ctypes.byref(kalan), ctypes.byref(veri))
    if durum != 0 or not veri.value:
        return None
    try:
        if bicim.value != 32 or adet.value < 1:
            return None
        return ctypes.cast(veri, ctypes.POINTER(ctypes.c_ulong))[0]
    finally:
        _x.XFree(veri)
