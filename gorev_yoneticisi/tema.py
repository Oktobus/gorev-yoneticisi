# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""Windows 11 Görev Yöneticisi'ne benzeyen açık ve koyu renk temaları."""

from PyQt5.QtGui import QColor


class Tema:
    def __init__(self, koyu):
        self.koyu = koyu
        if koyu:
            self.pencere = QColor("#202020")
            self.icerik = QColor("#272727")
            self.kart = QColor("#2d2d2d")
            self.kenar = QColor("#1c1c1c")
            self.ayirici = QColor("#3a3a3a")
            self.metin = QColor("#ffffff")
            self.ikincil = QColor("#c8c8c8")
            self.soluk = QColor("#9a9a9a")
            self.secili = QColor("#2d2d2d")
            self.uzerinde = QColor("#2a2a2a")
            self.vurgu = QColor("#4cc2ff")
            self.vurgu_metin = QColor("#000000")
            self.grafik_zemin = QColor("#1f1f1f")
            self.izgara_alfa = 70
            self.isi = QColor(255, 190, 40)
            self.isi_min, self.isi_max = 25, 130
        else:
            self.pencere = QColor("#f3f3f3")
            self.icerik = QColor("#f9f9f9")
            self.kart = QColor("#ffffff")
            self.kenar = QColor("#e5e5e5")
            self.ayirici = QColor("#e0e0e0")
            self.metin = QColor("#1a1a1a")
            self.ikincil = QColor("#444444")
            self.soluk = QColor("#6e6e6e")
            self.secili = QColor("#eaeaea")
            self.uzerinde = QColor("#efefef")
            self.vurgu = QColor("#005fb8")
            self.vurgu_metin = QColor("#ffffff")
            self.grafik_zemin = QColor("#ffffff")
            self.izgara_alfa = 45
            self.isi = QColor(255, 196, 0)
            self.isi_min, self.isi_max = 30, 170

        # Performans grafiklerinin renkleri (Windows 11 paleti)
        if koyu:
            self.renk = {
                "cpu": QColor("#2b9ae0"),
                "bellek": QColor("#b55fd6"),
                "disk": QColor("#6abf2a"),
                "ag": QColor("#d98b3a"),
                "gpu": QColor("#2b9ae0"),
            }
        else:
            self.renk = {
                "cpu": QColor("#117dbb"),
                "bellek": QColor("#8b12ae"),
                "disk": QColor("#4da60c"),
                "ag": QColor("#a74f01"),
                "gpu": QColor("#117dbb"),
            }

    def h(self, c):
        return c.name()

    def stil(self):
        t = self
        return f"""
        QWidget {{ color: {t.h(t.metin)}; font-size: 10pt; }}
        QMainWindow, #kok {{ background: {t.h(t.pencere)}; }}
        #icerik {{ background: {t.h(t.icerik)}; border: 1px solid {t.h(t.kenar)};
                   border-top-left-radius: 8px; border-right: none; border-bottom: none; }}
        #ustCubuk {{ background: {t.h(t.pencere)}; }}
        #sayfaBasligi {{ font-size: 15pt; font-weight: 600; }}
        #buyukBaslik {{ font-size: 21pt; font-weight: 600; }}
        #altBaslik {{ font-size: 12pt; color: {t.h(t.ikincil)}; }}
        #etiket {{ color: {t.h(t.soluk)}; font-size: 9pt; }}
        #buyukDeger {{ font-size: 15pt; }}
        #kucukDeger {{ font-size: 9.5pt; }}
        #ikincil {{ color: {t.h(t.ikincil)}; }}
        QLineEdit#arama {{
            background: {t.h(t.kart)}; border: 1px solid {t.h(t.ayirici)};
            border-bottom: 1px solid {t.h(t.soluk)};
            border-radius: 6px; padding: 5px 10px; min-height: 20px;
        }}
        QLineEdit#arama:focus {{ border-bottom: 2px solid {t.h(t.vurgu)}; }}
        QPushButton {{
            background: transparent; border: none; border-radius: 5px;
            padding: 6px 12px;
        }}
        QPushButton:hover {{ background: {t.h(t.uzerinde)}; }}
        QPushButton:pressed {{ background: {t.h(t.secili)}; }}
        QPushButton:disabled {{ color: {t.h(t.soluk)}; }}
        QPushButton#vurguDugme {{
            background: {t.h(t.vurgu)}; color: {t.h(t.vurgu_metin)};
        }}
        QPushButton#vurguDugme:hover {{ background: {t.h(t.vurgu.lighter(110))}; }}
        QTreeView, QTableView {{
            background: transparent; border: none; outline: 0;
            alternate-background-color: transparent;
        }}
        QTreeView::item {{ height: 30px; border: none; }}
        QTreeView::item:hover {{ background: {t.h(t.uzerinde)}; }}
        QTreeView::item:selected {{ background: {t.h(t.secili.lighter(118) if t.koyu else t.secili.darker(104))};
                                   color: {t.h(t.metin)}; }}
        QHeaderView {{ background: transparent; }}
        QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
        QScrollBar::handle:vertical {{ background: {t.h(t.soluk)}; border-radius: 3px; min-height: 30px; }}
        QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
        QScrollBar::handle:horizontal {{ background: {t.h(t.soluk)}; border-radius: 3px; min-width: 30px; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
        QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
        QScrollArea {{ background: transparent; border: none; }}
        QScrollArea > QWidget > QWidget {{ background: transparent; }}
        QMenu {{
            background: {t.h(t.kart)}; border: 1px solid {t.h(t.ayirici)};
            border-radius: 8px; padding: 4px;
        }}
        QMenu::item {{ padding: 6px 28px 6px 14px; border-radius: 4px; }}
        QMenu::item:selected {{ background: {t.h(t.uzerinde.lighter(115) if t.koyu else t.secili)}; }}
        QMenu::separator {{ height: 1px; background: {t.h(t.ayirici)}; margin: 4px 8px; }}
        QComboBox {{
            background: {t.h(t.kart)}; border: 1px solid {t.h(t.ayirici)};
            border-radius: 5px; padding: 5px 10px; min-width: 160px;
        }}
        QComboBox QAbstractItemView {{ background: {t.h(t.kart)}; border: 1px solid {t.h(t.ayirici)};
                                      selection-background-color: {t.h(t.secili)}; }}
        QCheckBox::indicator {{ width: 18px; height: 18px; }}
        #ayarKarti {{ background: {t.h(t.kart)}; border-radius: 6px; border: 1px solid {t.h(t.kenar)}; }}
        QToolTip {{ background: {t.h(t.kart)}; color: {t.h(t.metin)};
                    border: 1px solid {t.h(t.ayirici)}; padding: 4px; }}
        QDialog {{ background: {t.h(t.icerik)}; }}
        QLineEdit {{ background: {t.h(t.kart)}; border: 1px solid {t.h(t.ayirici)};
                     border-radius: 5px; padding: 5px; }}
        """


_etkin = Tema(True)


def tema():
    return _etkin


def tema_ayarla(koyu):
    global _etkin
    _etkin = Tema(koyu)
    return _etkin
