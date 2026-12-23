#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus
# Görev Yöneticisi'ni kullanıcı için kurar ve Ctrl+Shift+Esc kısayolunu bağlar.
# Kaldırmak için: ./kur.sh --kaldir
# Oturum açılışında arka planda başlatmadan kurmak için: ./kur.sh --otobaslatma-yok
set -e

DIZIN="$(cd "$(dirname "$0")" && pwd)"
UYGULAMALAR="$HOME/.local/share/applications"
MASAUSTU="$UYGULAMALAR/gorev-yoneticisi.desktop"
OTOBASLAT="$HOME/.config/autostart/gorev-yoneticisi.desktop"

if [ "$1" = "--kaldir" ]; then
    python3 "$DIZIN/araclar/kisayol.py" kaldir || true
    rm -f "$MASAUSTU" "$OTOBASLAT"
    kbuildsycoca5 >/dev/null 2>&1 || true
    echo "Görev Yöneticisi kaldırıldı."
    exit 0
fi

if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "PyQt5 gerekli: sudo apt install python3-pyqt5"
    exit 1
fi
command -v wmctrl >/dev/null || echo "Not: 'wmctrl' kurulu değilse Uygulamalar grubu boş kalır (sudo apt install wmctrl)."

chmod +x "$DIZIN/gorev-yoneticisi"
mkdir -p "$UYGULAMALAR"
cat > "$MASAUSTU" <<EOF
[Desktop Entry]
Type=Application
Name=Görev Yöneticisi
GenericName=Görev Yöneticisi
Comment=İşlemleri ve sistem performansını izleyin
Exec="$DIZIN/gorev-yoneticisi"
Icon=$DIZIN/assets/gorev-yoneticisi.svg
Terminal=false
Categories=System;Monitor;
Keywords=görev;işlem;cpu;bellek;gpu;performans;task;manager;
StartupNotify=false
StartupWMClass=gorev-yoneticisi
EOF
kbuildsycoca5 >/dev/null 2>&1 || true

# Oturum açılınca pencere göstermeden arka planda başlar; Ctrl+Shift+Esc anında açar.
if [ "$1" = "--otobaslatma-yok" ]; then
    rm -f "$OTOBASLAT"
else
    mkdir -p "$(dirname "$OTOBASLAT")"
    cat > "$OTOBASLAT" <<EOF
[Desktop Entry]
Type=Application
Name=Görev Yöneticisi (arka plan)
Exec="$DIZIN/gorev-yoneticisi" --arka-plan
Icon=$DIZIN/assets/gorev-yoneticisi.svg
Terminal=false
NoDisplay=true
X-KDE-autostart-phase=2
EOF
fi

python3 "$DIZIN/araclar/kisayol.py" bagla
echo "Kurulum tamam. Ctrl+Shift+Esc ile açabilirsiniz."
