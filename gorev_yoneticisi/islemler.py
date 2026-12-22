# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve ATIF.md dosyalarına bakın.
"""İşlemler ve Ayrıntılar sayfaları."""

import os
import signal
import subprocess

from PyQt5.QtCore import QPointF, QRect, QRectF, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QIcon, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import (QAbstractItemView, QHBoxLayout, QHeaderView, QLabel,
                             QMenu, QMessageBox, QPushButton, QStyle,
                             QStyledItemDelegate, QStyleOptionViewItem, QTreeWidget,
                             QTreeWidgetItem, QVBoxLayout, QWidget)

from . import bicim, veri
from .grafik import SIMGE_BOYUT, islem_simgesi, simge
from .tema import tema

SAYI = Qt.UserRole          # sıralama için sayısal değer
ISI = Qt.UserRole + 1       # ısı rengi oranı (0..1)
TUR = Qt.UserRole + 2       # öğe türü

BOLUM, GRUP, ISLEM = 0, 1, 2


# --------------------------------------------------------------- Ortak parçalar

class Oge(QTreeWidgetItem):
    def __init__(self, tur, sira=0):
        super().__init__()
        self.tur = tur
        self.sira = sira          # bölümlerin sabit sırası
        self.pidler = []

    def __lt__(self, diger):
        agac = self.treeWidget()
        sutun = agac.sortColumn() if agac else 0
        if self.tur == BOLUM and getattr(diger, "tur", None) == BOLUM:
            azalan = agac and agac.header().sortIndicatorOrder() == Qt.DescendingOrder
            return (self.sira > diger.sira) if azalan else (self.sira < diger.sira)
        a = self.data(sutun, SAYI)
        b = diger.data(sutun, SAYI)
        if a is not None and b is not None:
            if a == b:
                return self.text(0).lower() < diger.text(0).lower()
            return a < b
        return self.text(sutun).lower() < diger.text(sutun).lower()


class IsiTemsilcisi(QStyledItemDelegate):
    """Sayısal hücreleri kullanım oranına göre sarı tonla boyar (Windows tarzı)."""

    def __init__(self, sayisal_sutunlar, parent=None):
        super().__init__(parent)
        self.sayisal = set(sayisal_sutunlar)

    def paint(self, p, secenek, indeks):
        oran = indeks.data(ISI)
        t = tema()
        if indeks.column() in self.sayisal and oran is not None and \
                indeks.data(TUR) != BOLUM:
            alfa = int(t.isi_min + (t.isi_max - t.isi_min) * min(1.0, oran))
            c = QColor(t.isi)
            c.setAlpha(alfa)
            p.fillRect(secenek.rect, c)
        if indeks.column() in self.sayisal:
            o = QStyleOptionViewItem(secenek)
            self.initStyleOption(o, indeks)
            o.displayAlignment = Qt.AlignRight | Qt.AlignVCenter
            o.rect = o.rect.adjusted(0, 0, -10, 0)
            if oran is not None and oran > 0.6 and indeks.data(TUR) != BOLUM:
                o.palette.setColor(o.palette.Text, QColor("#000000") if not t.koyu else t.metin)
            super().paint(p, o, indeks)
        else:
            if indeks.data(TUR) == BOLUM:
                o = QStyleOptionViewItem(secenek)
                self.initStyleOption(o, indeks)
                o.font.setBold(True)
                o.palette.setColor(o.palette.Text, t.metin)
                super().paint(p, o, indeks)
            else:
                super().paint(p, secenek, indeks)

    def sizeHint(self, secenek, indeks):
        s = super().sizeHint(secenek, indeks)
        s.setHeight(30)
        return s


class OzetBasligi(QHeaderView):
    """Sütun başlıklarının üstünde toplam yüzdeleri gösteren başlık (ör. %12 / CPU)."""

    def __init__(self, parent=None):
        super().__init__(Qt.Horizontal, parent)
        self.ozetler = {}
        self.sag_hizali = set()
        self.setSectionsClickable(True)
        self.setHighlightSections(False)
        self.setDefaultAlignment(Qt.AlignLeft | Qt.AlignBottom)
        self.setMinimumHeight(52)

    def sizeHint(self):
        s = super().sizeHint()
        s.setHeight(54 if self.ozetler else 34)
        return s

    def paintSection(self, p, r, mantiksal):
        t = tema()
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(r, t.icerik)
        p.setPen(QPen(t.ayirici, 1))
        p.drawLine(r.topRight() + QPointF(0, 8).toPoint(), r.bottomRight() - QPointF(0, 8).toPoint())
        p.drawLine(r.bottomLeft(), r.bottomRight())
        metin = self.model().headerData(mantiksal, Qt.Horizontal, Qt.DisplayRole) or ""
        hiza = Qt.AlignRight if mantiksal in self.sag_hizali else Qt.AlignLeft
        ic = r.adjusted(10, 4, -10, -6)
        ozet = self.ozetler.get(mantiksal)
        if ozet is not None:
            f = QFont(p.font())
            f.setPointSizeF(f.pointSizeF() * 1.25)
            p.setFont(f)
            p.setPen(t.metin)
            p.drawText(ic, hiza | Qt.AlignTop, ozet)
            p.setFont(self.font())
        p.setPen(t.ikincil)
        p.drawText(ic, hiza | Qt.AlignBottom, metin)
        # Sıralama işareti (sütunun üst ortasında küçük ok)
        if self.isSortIndicatorShown() and self.sortIndicatorSection() == mantiksal:
            cx = r.center().x()
            y = r.top() + 6
            if self.sortIndicatorOrder() == Qt.AscendingOrder:
                ucgen = [QPointF(cx - 4, y + 4), QPointF(cx, y), QPointF(cx + 4, y + 4)]
            else:
                ucgen = [QPointF(cx - 4, y), QPointF(cx, y + 4), QPointF(cx + 4, y)]
            p.setPen(QPen(t.soluk, 1.2))
            p.drawPolyline(QPolygonF(ucgen))
        p.restore()


def agac_olustur(sutunlar, sayisal, genislikler):
    a = QTreeWidget()
    baslik = OzetBasligi(a)
    a.setHeader(baslik)
    a.setColumnCount(len(sutunlar))
    a.setHeaderLabels(sutunlar)
    baslik.sag_hizali = set(sayisal)
    a.setItemDelegate(IsiTemsilcisi(sayisal, a))
    a.setRootIsDecorated(True)
    a.setUniformRowHeights(True)
    a.setSortingEnabled(True)
    a.setSelectionMode(QAbstractItemView.SingleSelection)
    a.setIconSize(SIMGE_BOYUT)
    a.setAllColumnsShowFocus(True)
    a.setContextMenuPolicy(Qt.CustomContextMenu)
    a.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    baslik.setStretchLastSection(False)
    baslik.setSectionResizeMode(0, QHeaderView.Stretch)
    for i, g in enumerate(genislikler):
        if i > 0:
            baslik.resizeSection(i, g)
            baslik.setSectionResizeMode(i, QHeaderView.Interactive)
    return a


def sinyal_gonder(pidler, sinyal_no, ebeveyn):
    hatalar = []
    for pid in pidler:
        try:
            os.kill(pid, sinyal_no)
        except ProcessLookupError:
            pass
        except PermissionError:
            hatalar.append(pid)
    if hatalar:
        yanit = QMessageBox.question(
            ebeveyn, "Erişim reddedildi",
            "Bazı işlemleri sonlandırma izniniz yok (PID: "
            + ", ".join(map(str, hatalar[:10])) +
            ").\nYönetici olarak sonlandırmayı denemek ister misiniz?")
        if yanit == QMessageBox.Yes:
            subprocess.Popen(["pkexec", "kill", f"-{int(sinyal_no)}", *map(str, hatalar)])


def dosya_konumunu_ac(exe):
    if exe and os.path.exists(exe):
        subprocess.Popen(["xdg-open", os.path.dirname(exe)])


class SayfaBasligi(QWidget):
    def __init__(self, baslik):
        super().__init__()
        d = QHBoxLayout(self)
        d.setContentsMargins(24, 14, 16, 8)
        d.setSpacing(4)
        l = QLabel(baslik)
        l.setObjectName("sayfaBasligi")
        d.addWidget(l)
        d.addStretch()
        self.duzen = d

    def dugme(self, metin, simge_adi, tikla):
        b = QPushButton(simge(simge_adi, tema().metin, 16), "  " + metin)
        b.clicked.connect(tikla)
        b.simge_adi = simge_adi
        self.duzen.addWidget(b)
        return b

    def tema_uygula(self):
        for b in self.findChildren(QPushButton):
            if hasattr(b, "simge_adi"):
                b.setIcon(simge(b.simge_adi, tema().metin, 16))


# ------------------------------------------------------------- İşlemler sayfası

class IslemlerSayfasi(QWidget):
    ayrintiya_git = pyqtSignal(int)
    yeni_gorev = pyqtSignal()

    SUTUNLAR = ["Ad", "PID", "Durum", "CPU", "Bellek", "Disk"]
    SAYISAL = [3, 4, 5]

    def __init__(self):
        super().__init__()
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)
        self.baslik = SayfaBasligi("İşlemler")
        self.baslik.dugme("Yeni görev çalıştır", "calistir", self.yeni_gorev.emit)
        self.sonlandir_dugme = self.baslik.dugme("Görevi sonlandır", "sonlandir", self.sonlandir)
        self.sonlandir_dugme.setEnabled(False)
        d.addWidget(self.baslik)
        self.agac = agac_olustur(self.SUTUNLAR, self.SAYISAL, [0, 70, 110, 80, 100, 90])
        self.agac.sortByColumn(0, Qt.AscendingOrder)
        self.agac.customContextMenuRequested.connect(self._menu)
        self.agac.itemSelectionChanged.connect(self._secim)
        d.addWidget(self.agac, 1)

        self.bolumler = {}
        for sira, ad in enumerate(("Uygulamalar", "Arka plan işlemleri")):
            b = Oge(BOLUM, sira)
            b.setText(0, ad)
            b.setFlags(Qt.ItemIsEnabled)
            for s in range(len(self.SUTUNLAR)):
                b.setData(s, TUR, BOLUM)
            b.setFirstColumnSpanned(False)
            self.agac.addTopLevelItem(b)
            b.setExpanded(True)
            self.bolumler[sira] = (b, {})
        self.filtre = ""
        self.toplam_bellek = 1

    def filtre_ayarla(self, metin):
        self.filtre = metin.strip().lower()
        self._filtrele()

    def _eslesir(self, islemler):
        if not self.filtre:
            return True
        f = self.filtre
        for i in islemler:
            if f in i.ad.lower() or f == str(i.pid) or f in i.baslik.lower():
                return True
        return False

    def _filtrele(self):
        for bolum, gruplar in self.bolumler.values():
            gorunen = 0
            for grup in gruplar.values():
                es = self._eslesir(grup.islemler)
                grup.setHidden(not es)
                gorunen += es
            bolum.setHidden(gorunen == 0)

    def guncelle(self, islemler, cpu_toplam, bellek_orani, disk_orani, toplam_bellek):
        self.toplam_bellek = toplam_bellek or 1
        baslik = self.agac.header()
        baslik.ozetler = {3: bicim.yuzde(cpu_toplam), 4: bicim.yuzde(bellek_orani),
                          5: bicim.yuzde(disk_orani)}
        # Ada göre grupla, pencereli grupları "Uygulamalar"a koy
        gruplar = {}
        for b in islemler.values():
            gruplar.setdefault(b.ad, []).append(b)
        hedef = {0: {}, 1: {}}
        for ad, liste in gruplar.items():
            bolum = 0 if any(x.pencere for x in liste) else 1
            hedef[bolum][ad] = sorted(liste, key=lambda x: x.pid)

        self.agac.setUpdatesEnabled(False)
        for sira, (bolum_ogesi, mevcut) in self.bolumler.items():
            for ad in list(mevcut):
                if ad not in hedef[sira]:
                    bolum_ogesi.removeChild(mevcut.pop(ad))
            for ad, liste in hedef[sira].items():
                g = mevcut.get(ad)
                if g is None:
                    g = Oge(GRUP)
                    g.gorunen, ikon_adi = veri.uygulama_bilgisi(ad)
                    ikon = QIcon.fromTheme(ikon_adi) if ikon_adi else QIcon()
                    if ikon.isNull() and ikon_adi and os.path.isfile(ikon_adi):
                        ikon = QIcon(ikon_adi)
                    g.ikon = ikon if not ikon.isNull() else islem_simgesi(ad, liste[0].exe)
                    g.setIcon(0, g.ikon)
                    for s in range(len(self.SUTUNLAR)):
                        g.setData(s, TUR, GRUP)
                    g.cocuklar = {}
                    bolum_ogesi.addChild(g)
                    mevcut[ad] = g
                g.islemler = liste
                self._grup_doldur(g, ad, liste)
            bolum_ogesi.setText(0, f"{('Uygulamalar', 'Arka plan işlemleri')[sira]} ({len(hedef[sira])})")
        self._filtrele()
        if self.agac.isSortingEnabled():
            self.agac.sortItems(self.agac.sortColumn(), baslik.sortIndicatorOrder())
        self.agac.setUpdatesEnabled(True)
        baslik.viewport().update()
        self._secim()

    def _degerleri_yaz(self, oge, cpu, bellek, disk):
        oge.setText(3, f"%{bicim.ondalik(cpu)}")
        oge.setData(3, SAYI, cpu)
        oge.setData(3, ISI, min(1.0, cpu / 25))
        oge.setText(4, bicim.bellek_mb(bellek))
        oge.setData(4, SAYI, bellek)
        oge.setData(4, ISI, min(1.0, bellek / self.toplam_bellek * 8))
        oge.setText(5, f"{bicim.ondalik(disk / 1048576)} MB/sn")
        oge.setData(5, SAYI, disk)
        oge.setData(5, ISI, min(1.0, disk / (20 * 1048576)))

    def _grup_doldur(self, g, ad, liste):
        g.pidler = [x.pid for x in liste]
        cpu = sum(x.cpu for x in liste)
        bellek = sum(x.bellek for x in liste)
        disk = sum(x.disk for x in liste)
        gorunen = g.gorunen
        if len(liste) == 1:
            x = liste[0]
            g.setText(0, gorunen)
            g.setToolTip(0, (x.baslik + "\n" if x.baslik else "") + (x.komut or ad))
            g.setText(1, str(x.pid))
            g.setData(1, SAYI, x.pid)
            g.setText(2, "Askıya alındı" if x.durum == "T" else "")
        else:
            g.setText(0, f"{gorunen} ({len(liste)})")
            g.setToolTip(0, ad)
            g.setText(1, "")
            g.setData(1, SAYI, liste[0].pid)
            g.setText(2, "")
        g.setData(0, SAYI, None)
        g.setData(2, SAYI, None)
        self._degerleri_yaz(g, cpu, bellek, disk)

        # Alt öğeler
        istenen = {x.pid: x for x in liste} if len(liste) > 1 else {}
        for pid in list(g.cocuklar):
            if pid not in istenen:
                g.removeChild(g.cocuklar.pop(pid))
        for pid, x in istenen.items():
            c = g.cocuklar.get(pid)
            if c is None:
                c = Oge(ISLEM)
                c.setIcon(0, g.ikon)
                for s in range(len(self.SUTUNLAR)):
                    c.setData(s, TUR, ISLEM)
                g.addChild(c)
                g.cocuklar[pid] = c
            c.pidler = [pid]
            c.setText(0, x.baslik if x.pencere and x.baslik else gorunen)
            c.setToolTip(0, x.komut or ad)
            c.setText(1, str(pid))
            c.setData(1, SAYI, pid)
            c.setText(2, "Askıya alındı" if x.durum == "T" else "")
            self._degerleri_yaz(c, x.cpu, x.bellek, x.disk)

    def _secili(self):
        ogeler = self.agac.selectedItems()
        if not ogeler or getattr(ogeler[0], "tur", BOLUM) == BOLUM:
            return None
        return ogeler[0]

    def _secim(self):
        self.sonlandir_dugme.setEnabled(self._secili() is not None)

    def sonlandir(self, zorla=False):
        o = self._secili()
        if o:
            sinyal_gonder(o.pidler, signal.SIGKILL if zorla else signal.SIGTERM, self)

    def _menu(self, konum):
        o = self.agac.itemAt(konum)
        if o is None or getattr(o, "tur", BOLUM) == BOLUM:
            return
        self.agac.setCurrentItem(o)
        m = QMenu(self)
        if o.tur == GRUP and o.childCount():
            m.addAction("Daralt" if o.isExpanded() else "Genişlet",
                        lambda: o.setExpanded(not o.isExpanded()))
            m.addSeparator()
        m.addAction("Görevi sonlandır", lambda: sinyal_gonder(o.pidler, signal.SIGTERM, self))
        m.addAction("Zorla sonlandır", lambda: sinyal_gonder(o.pidler, signal.SIGKILL, self))
        m.addAction("Askıya al", lambda: sinyal_gonder(o.pidler, signal.SIGSTOP, self))
        m.addAction("Sürdür", lambda: sinyal_gonder(o.pidler, signal.SIGCONT, self))
        m.addSeparator()
        exe = ""
        islemler = getattr(o, "islemler", None)
        if islemler:
            exe = islemler[0].exe
        else:
            ust = o.parent()
            for x in getattr(ust, "islemler", []):
                if x.pid == o.pidler[0]:
                    exe = x.exe
        a = m.addAction("Dosya konumunu aç", lambda: dosya_konumunu_ac(exe))
        a.setEnabled(bool(exe))
        m.addAction("Ayrıntılara git", lambda: self.ayrintiya_git.emit(o.pidler[0]))
        m.exec_(self.agac.viewport().mapToGlobal(konum))

    def tema_uygula(self):
        self.baslik.tema_uygula()


# ------------------------------------------------------------ Ayrıntılar sayfası

class AyrintilarSayfasi(QWidget):
    SUTUNLAR = ["Ad", "PID", "Durum", "Kullanıcı adı", "CPU", "Bellek (özel)",
                "İş parçacıkları", "Komut satırı"]
    SAYISAL = [4, 5, 6]

    def __init__(self):
        super().__init__()
        d = QVBoxLayout(self)
        d.setContentsMargins(0, 0, 0, 0)
        d.setSpacing(0)
        self.baslik = SayfaBasligi("Ayrıntılar")
        self.baslik.dugme("Görevi sonlandır", "sonlandir", self.sonlandir)
        d.addWidget(self.baslik)
        self.agac = agac_olustur(self.SUTUNLAR, self.SAYISAL,
                                 [0, 70, 110, 110, 70, 110, 110, 320])
        self.agac.setRootIsDecorated(False)
        self.agac.header().setSectionResizeMode(0, QHeaderView.Interactive)
        self.agac.header().resizeSection(0, 220)
        self.agac.header().setStretchLastSection(True)
        self.agac.sortByColumn(0, Qt.AscendingOrder)
        self.agac.customContextMenuRequested.connect(self._menu)
        d.addWidget(self.agac, 1)
        self.ogeler = {}
        self.filtre = ""
        self.toplam_bellek = 1

    def filtre_ayarla(self, metin):
        self.filtre = metin.strip().lower()
        for o in self.ogeler.values():
            o.setHidden(not self._eslesir(o))

    def _eslesir(self, o):
        f = self.filtre
        return not f or f in o.text(0).lower() or f == o.text(1) or f in o.text(3).lower() \
            or f in o.text(7).lower()

    def guncelle(self, islemler, toplam_bellek):
        self.toplam_bellek = toplam_bellek or 1
        self.agac.setUpdatesEnabled(False)
        for pid in list(self.ogeler):
            if pid not in islemler:
                o = self.ogeler.pop(pid)
                self.agac.takeTopLevelItem(self.agac.indexOfTopLevelItem(o))
        for pid, x in islemler.items():
            o = self.ogeler.get(pid)
            if o is None:
                o = Oge(ISLEM)
                o.pidler = [pid]
                o.setIcon(0, islem_simgesi(x.ad, x.exe))
                o.setText(0, x.ad)
                o.setText(1, str(pid))
                o.setData(1, SAYI, pid)
                o.setText(3, x.kullanici)
                o.setText(7, x.komut)
                o.setToolTip(7, x.komut)
                o.exe = x.exe
                self.agac.addTopLevelItem(o)
                self.ogeler[pid] = o
                o.setHidden(not self._eslesir(o))
            o.setText(2, veri.DURUM.get(x.durum, x.durum))
            o.setText(4, f"{int(round(x.cpu)):02d}")
            o.setData(4, SAYI, x.cpu)
            o.setData(4, ISI, min(1.0, x.cpu / 25))
            o.setText(5, f"{int(x.bellek / 1024):,} K".replace(",", "."))
            o.setData(5, SAYI, x.bellek)
            o.setData(5, ISI, min(1.0, x.bellek / self.toplam_bellek * 8))
            o.setText(6, str(x.parcacik))
            o.setData(6, SAYI, x.parcacik)
        self.agac.sortItems(self.agac.sortColumn(), self.agac.header().sortIndicatorOrder())
        self.agac.setUpdatesEnabled(True)

    def pid_sec(self, pid):
        o = self.ogeler.get(pid)
        if o:
            self.agac.setCurrentItem(o)
            self.agac.scrollToItem(o, QAbstractItemView.PositionAtCenter)

    def sonlandir(self, zorla=False):
        o = self.agac.currentItem()
        if o:
            sinyal_gonder(o.pidler, signal.SIGKILL if zorla else signal.SIGTERM, self)

    def _menu(self, konum):
        o = self.agac.itemAt(konum)
        if o is None:
            return
        m = QMenu(self)
        m.addAction("Görevi sonlandır", lambda: sinyal_gonder(o.pidler, signal.SIGTERM, self))
        m.addAction("Zorla sonlandır", lambda: sinyal_gonder(o.pidler, signal.SIGKILL, self))
        m.addAction("İşlem ağacını sonlandır", lambda: self._agaci_sonlandir(o.pidler[0]))
        m.addSeparator()
        m.addAction("Askıya al", lambda: sinyal_gonder(o.pidler, signal.SIGSTOP, self))
        m.addAction("Sürdür", lambda: sinyal_gonder(o.pidler, signal.SIGCONT, self))
        m.addSeparator()
        oncelik = m.addMenu("Önceliği ayarla")
        for ad, nice in (("Gerçek zamanlıya yakın (-15)", -15), ("Yüksek (-10)", -10),
                         ("Normalin üstünde (-5)", -5), ("Normal (0)", 0),
                         ("Normalin altında (5)", 5), ("Düşük (10)", 10), ("Boşta (19)", 19)):
            oncelik.addAction(ad, lambda n=nice: self._oncelik(o.pidler[0], n))
        a = m.addAction("Dosya konumunu aç", lambda: dosya_konumunu_ac(getattr(o, "exe", "")))
        a.setEnabled(bool(getattr(o, "exe", "")))
        m.exec_(self.agac.viewport().mapToGlobal(konum))

    def _agaci_sonlandir(self, kok_pid):
        cocuklar = {}
        for d in os.listdir("/proc"):
            if d.isdigit():
                stat = veri.oku(f"/proc/{d}/stat")
                try:
                    ppid = int(stat[stat.rfind(")") + 2:].split()[1])
                except (ValueError, IndexError):
                    continue
                cocuklar.setdefault(ppid, []).append(int(d))
        hepsi, yigin = [], [kok_pid]
        while yigin:
            p = yigin.pop()
            hepsi.append(p)
            yigin.extend(cocuklar.get(p, []))
        sinyal_gonder(list(reversed(hepsi)), signal.SIGTERM, self)

    def _oncelik(self, pid, nice):
        try:
            os.setpriority(os.PRIO_PROCESS, pid, nice)
        except PermissionError:
            subprocess.Popen(["pkexec", "renice", "-n", str(nice), "-p", str(pid)])
        except ProcessLookupError:
            pass

    def tema_uygula(self):
        self.baslik.tema_uygula()
