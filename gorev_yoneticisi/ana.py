# SPDX-License-Identifier: GPL-3.0-or-later
# Telif © 2026 Oktobus — ayrıntılar için LICENSE ve NOTICE dosyalarına bakın.
"""Ana pencere: gezinti çubuğu, arama kutusu ve sayfalar."""

import os
import shlex
import subprocess
import sys
import time

from PyQt5.QtCore import QEvent, QSettings, QSize, Qt, QTimer
from PyQt5.QtGui import (QColor, QFont, QGuiApplication, QIcon, QKeySequence, QPainter,
                         QPalette)
from PyQt5.QtNetwork import QLocalServer, QLocalSocket
from PyQt5.QtWidgets import (QApplication, QCheckBox, QDialog, QDialogButtonBox,
                             QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
                             QPushButton, QShortcut, QStackedWidget, QVBoxLayout,
                             QWidget)

from . import __version__, veri, x11
from .grafik import simge
from .islemler import AyrintilarSayfasi, IslemlerSayfasi
from .performans import PerformansSayfasi
from .sayfalar import AyarlarSayfasi, BaslangicSayfasi, HizmetlerSayfasi
from .tema import tema, tema_ayarla

SUNUCU_ADI = f"gorev-yoneticisi-{os.getuid()}"
SIMGE_YOLU = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "assets", "gorev-yoneticisi.svg")


class GezintiDugmesi(QPushButton):
    def __init__(self, metin, simge_adi):
        super().__init__()
        self.metin = metin
        self.simge_adi = simge_adi
        self.setCheckable(True)
        self.setFixedHeight(38)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(metin)
        self.dar = False
        self.uzerinde = False

    def enterEvent(self, _):
        self.uzerinde = True
        self.update()

    def leaveEvent(self, _):
        self.uzerinde = False
        self.update()

    def paintEvent(self, _):
        t = tema()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(4, 2, -4, -2)
        if self.isChecked() or self.uzerinde:
            c = QColor(t.secili.lighter(125) if t.koyu else t.secili) if self.isChecked() \
                else QColor(t.uzerinde.lighter(112) if t.koyu else t.uzerinde)
            p.setPen(Qt.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(r, 5, 5)
        if self.isChecked():
            p.setBrush(t.vurgu)
            p.drawRoundedRect(r.left(), r.center().y() - 8, 3, 16, 1.5, 1.5)
        ikon = simge(self.simge_adi, t.metin, 20)
        ikon.paint(p, r.left() + 12, r.center().y() - 10, 20, 20)
        if not self.dar:
            p.setPen(t.metin)
            p.drawText(r.adjusted(46, 0, 0, 0), Qt.AlignVCenter | Qt.AlignLeft, self.metin)
        p.end()


class YeniGorevPenceresi(QDialog):
    def __init__(self, ebeveyn):
        super().__init__(ebeveyn)
        self.setWindowTitle("Yeni görev oluştur")
        self.setMinimumWidth(440)
        d = QVBoxLayout(self)
        d.setContentsMargins(20, 18, 20, 16)
        d.setSpacing(10)
        bilgi = QLabel("Açmak istediğiniz programın, klasörün, belgenin veya İnternet "
                       "kaynağının adını yazın.")
        bilgi.setWordWrap(True)
        d.addWidget(bilgi)
        self.girdi = QLineEdit()
        self.girdi.setPlaceholderText("ör. firefox, dolphin, konsole")
        d.addWidget(self.girdi)
        self.yonetici = QCheckBox("Bu görevi yönetici ayrıcalıklarıyla oluştur (pkexec)")
        d.addWidget(self.yonetici)
        dugmeler = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        dugmeler.button(QDialogButtonBox.Ok).setText("Tamam")
        dugmeler.button(QDialogButtonBox.Ok).setObjectName("vurguDugme")
        dugmeler.button(QDialogButtonBox.Cancel).setText("İptal")
        dugmeler.accepted.connect(self.accept)
        dugmeler.rejected.connect(self.reject)
        d.addWidget(dugmeler)

    def calistir(self):
        metin = self.girdi.text().strip()
        if not metin:
            return False
        if "://" in metin or os.path.exists(os.path.expanduser(metin)):
            argv = ["xdg-open", os.path.expanduser(metin)]
        else:
            argv = shlex.split(metin)
        if self.yonetici.isChecked():
            argv = ["pkexec", *argv]
        try:
            subprocess.Popen(argv, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError as h:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Görev çalıştırılamadı", f"'{metin}' bulunamadı.\n{h}")
            return False


class AnaPencere(QMainWindow):
    SAYFA_ADLARI = [("İşlemler", "islemler"), ("Performans", "performans"),
                    ("Başlangıç uygulamaları", "baslangic"), ("Ayrıntılar", "ayrintilar"),
                    ("Hizmetler", "hizmetler")]

    def __init__(self):
        super().__init__()
        self.cikiliyor = False
        self._odak_kaybi = 0.0
        self.ayarlar = QSettings("Oktobus", "GorevYoneticisi")
        tema_ayarla(self.ayarlar.value("tema", "koyu") == "koyu")
        self.setWindowTitle("Görev Yöneticisi")
        ikon = QIcon(SIMGE_YOLU) if os.path.exists(SIMGE_YOLU) else QIcon()
        if ikon.isNull():
            ikon = QIcon.fromTheme("utilities-system-monitor",
                                   simge("performans", QColor("#2b9ae0"), 32))
        self.setWindowIcon(ikon)
        self.resize(QSize(1120, 740))
        self.setMinimumSize(760, 500)

        kok = QWidget()
        kok.setObjectName("kok")
        self.setCentralWidget(kok)
        dikey = QVBoxLayout(kok)
        dikey.setContentsMargins(0, 0, 0, 0)
        dikey.setSpacing(0)

        # Üst çubuk: uygulama adı ve arama
        ust = QWidget()
        ust.setObjectName("ustCubuk")
        ust.setFixedHeight(48)
        u = QHBoxLayout(ust)
        u.setContentsMargins(6, 6, 16, 6)
        self.menu_dugme = QPushButton()
        self.menu_dugme.setFixedSize(40, 34)
        self.menu_dugme.setToolTip("Gezinmeyi aç/kapat")
        self.menu_dugme.clicked.connect(self.gezinti_daralt)
        u.addWidget(self.menu_dugme)
        self.uygulama_adi = QLabel("Görev Yöneticisi")
        self.uygulama_adi.setStyleSheet("font-size: 9.5pt;")
        u.addSpacing(6)
        u.addWidget(self.uygulama_adi)
        u.addStretch(1)
        self.arama = QLineEdit()
        self.arama.setObjectName("arama")
        self.arama.setPlaceholderText("Aramak için bir ad, yayımcı veya PID yazın")
        self.arama.setClearButtonEnabled(True)
        self.arama.setMinimumWidth(300)
        self.arama.setMaximumWidth(520)
        self.arama.textChanged.connect(self.filtrele)
        self.arama_eylemi = self.arama.addAction(simge("arama", tema().soluk, 16),
                                                 QLineEdit.LeadingPosition)
        u.addWidget(self.arama, 2)
        u.addStretch(1)
        dikey.addWidget(ust)

        govde = QHBoxLayout()
        govde.setContentsMargins(0, 0, 0, 0)
        govde.setSpacing(0)
        dikey.addLayout(govde, 1)

        # Gezinti çubuğu
        self.gezinti = QWidget()
        self.gezinti.setFixedWidth(240)
        g = QVBoxLayout(self.gezinti)
        g.setContentsMargins(2, 4, 4, 8)
        g.setSpacing(2)
        self.dugmeler = []
        for i, (ad, sim) in enumerate(self.SAYFA_ADLARI):
            b = GezintiDugmesi(ad, sim)
            b.clicked.connect(lambda _=False, i=i: self.sayfa_sec(i))
            g.addWidget(b)
            self.dugmeler.append(b)
        g.addStretch()
        self.ayar_dugme = GezintiDugmesi("Ayarlar", "ayarlar")
        self.ayar_dugme.clicked.connect(lambda: self.sayfa_sec(5))
        g.addWidget(self.ayar_dugme)
        self.dugmeler.append(self.ayar_dugme)
        govde.addWidget(self.gezinti)

        # İçerik alanı
        self.icerik = QFrame()
        self.icerik.setObjectName("icerik")
        ic = QVBoxLayout(self.icerik)
        ic.setContentsMargins(0, 0, 0, 0)
        self.yigin = QStackedWidget()
        ic.addWidget(self.yigin)
        govde.addWidget(self.icerik, 1)

        self.islemler = IslemlerSayfasi()
        self.performans = PerformansSayfasi()
        self.baslangic = BaslangicSayfasi()
        self.ayrintilar = AyrintilarSayfasi()
        self.hizmetler = HizmetlerSayfasi()
        self.ayar_sayfasi = AyarlarSayfasi(self.ayarlar)
        self.sayfalar = [self.islemler, self.performans, self.baslangic, self.ayrintilar,
                         self.hizmetler, self.ayar_sayfasi]
        for s in self.sayfalar:
            self.yigin.addWidget(s)

        self.islemler.yeni_gorev.connect(self.yeni_gorev)
        self.islemler.ayrintiya_git.connect(self.ayrintiya_git)
        self.ayar_sayfasi.tema_degisti.connect(self.tema_degistir)
        self.ayar_sayfasi.hiz_degisti.connect(self.hiz_ayarla)
        self.ayar_sayfasi.ustte_degisti.connect(self.ustte_ayarla)

        self.islem_listesi = veri.IslemListesi(self.performans.cpu.cpu.mantiksal)

        self.zamanlayici = QTimer(self)
        self.zamanlayici.timeout.connect(self.tik)
        self.hiz_ayarla(int(self.ayarlar.value("hiz", 1000)))

        QShortcut(QKeySequence("Ctrl+F"), self, lambda: self.arama.setFocus())
        QShortcut(QKeySequence("F5"), self, self.tik)
        QShortcut(QKeySequence("Delete"), self, self._sil_kisayolu)
        QShortcut(QKeySequence("Escape"), self, self._kacis)
        QShortcut(QKeySequence("Ctrl+Q"), self, self.cik)
        for i in range(6):
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, lambda i=i: self.sayfa_sec(i))

        self.tema_uygula()
        if self.ayarlar.value("ustte", "false") == "true":
            self.ustte_ayarla(True)
        if self.ayarlar.value("gezinti_dar", "false") == "true":
            self.gezinti_daralt()
        geometri = self.ayarlar.value("geometri")
        if geometri:
            self.restoreGeometry(geometri)
        self.sayfa_sec(int(self.ayarlar.value("varsayilan_sayfa", 0)))
        self.tik()

    # ------------------------------------------------------------------ Eylemler

    def sayfa_sec(self, i):
        self.yigin.setCurrentIndex(i)
        for j, b in enumerate(self.dugmeler):
            b.setChecked(j == i)
        arama_var = i in (0, 2, 3, 4)
        self.arama.setEnabled(arama_var)
        self.arama.setPlaceholderText("Aramak için bir ad, yayımcı veya PID yazın"
                                      if arama_var else "Bu sayfada arama yapılamaz")
        if i == 4:
            self.hizmetler.yenile()
        if i == 2:
            self.baslangic.yenile()
        if i in (0, 3):
            self.tik()

    def gezinti_daralt(self):
        dar = self.gezinti.width() > 60
        self.gezinti.setFixedWidth(52 if dar else 240)
        for b in self.dugmeler:
            b.dar = dar
            b.update()
        self.ayarlar.setValue("gezinti_dar", "true" if dar else "false")

    def filtrele(self, metin):
        for s in (self.islemler, self.ayrintilar, self.baslangic, self.hizmetler):
            s.filtre_ayarla(metin)

    def yeni_gorev(self):
        p = YeniGorevPenceresi(self)
        if p.exec_() == QDialog.Accepted and p.calistir():
            if self.ayarlar.value("kucult", "false") == "true":
                self.showMinimized()

    def ayrintiya_git(self, pid):
        self.sayfa_sec(3)
        self.ayrintilar.pid_sec(pid)

    def _sil_kisayolu(self):
        if self.arama.hasFocus():
            return
        i = self.yigin.currentIndex()
        if i == 0:
            self.islemler.sonlandir()
        elif i == 3:
            self.ayrintilar.sonlandir()

    def _kacis(self):
        if self.arama.text():
            self.arama.clear()

    def hiz_ayarla(self, ms):
        if ms <= 0:
            self.zamanlayici.stop()
        else:
            self.zamanlayici.start(ms)

    def ustte_ayarla(self, acik):
        gorunur = self.isVisible()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, acik)
        if gorunur:
            self.show()

    def tema_degistir(self, ad):
        tema_ayarla(ad == "koyu")
        self.tema_uygula()

    def tema_uygula(self):
        t = tema()
        uyg = QApplication.instance()
        palet = QPalette()
        palet.setColor(QPalette.Window, t.pencere)
        palet.setColor(QPalette.Base, t.icerik)
        palet.setColor(QPalette.AlternateBase, t.icerik)
        palet.setColor(QPalette.Text, t.metin)
        palet.setColor(QPalette.WindowText, t.metin)
        palet.setColor(QPalette.ButtonText, t.metin)
        palet.setColor(QPalette.Button, t.kart)
        palet.setColor(QPalette.Highlight, t.vurgu)
        palet.setColor(QPalette.HighlightedText, t.vurgu_metin)
        palet.setColor(QPalette.ToolTipBase, t.kart)
        palet.setColor(QPalette.ToolTipText, t.metin)
        palet.setColor(QPalette.PlaceholderText, t.soluk)
        uyg.setPalette(palet)
        uyg.setStyleSheet(t.stil())
        self.menu_dugme.setIcon(simge("menu", t.metin, 18))
        self.arama_eylemi.setIcon(simge("arama", t.soluk, 16))
        for s in self.sayfalar:
            if hasattr(s, "tema_uygula"):
                s.tema_uygula()
        for w in self.findChildren(QWidget):
            w.update()

    # ------------------------------------------------------------------ Güncelleme

    def tik(self):
        i = self.yigin.currentIndex()
        gorunur = self.isVisible() and not self.isMinimized()
        self.performans.guncelle(gorunur and i == 1)
        if gorunur and i in (0, 3):
            islemler = self.islem_listesi.guncelle()
            bellek = self.performans.bellek.b
            if i == 0:
                disk = max((d.d.etkin for d in self.performans.diskler), default=0)
                self.islemler.guncelle(islemler, self.performans.cpu.cpu.kullanim,
                                       bellek.oran, disk, bellek.toplam)
            else:
                self.ayrintilar.guncelle(islemler, bellek.toplam)
        if gorunur and i == 4 and not hasattr(self, "_hizmet_sayac"):
            self._hizmet_sayac = 0
        if gorunur and i == 4:
            self._hizmet_sayac += 1
            if self._hizmet_sayac % 5 == 0:
                self.hizmetler.yenile()

    def goster(self):
        gizliydi = not self.isVisible()
        self.setWindowState((self.windowState() & ~Qt.WindowMinimized) | Qt.WindowActive)
        self.show()
        self.raise_()
        self.activateWindow()
        if gizliydi:
            self.tik()

    def gizle(self):
        self.ayarlar.setValue("geometri", self.saveGeometry())
        self.hide()

    def one_cikmis(self):
        """Pencere görünür ve odaktaysa True.

        Genel kısayol tuşu yakalarken pencere odağı kısa süreliğine kaybedebilir; bu yüzden
        son yarım saniye içinde odağı kaybetmiş olmak da öndeymiş sayılır."""
        if not self.isVisible() or self.isMinimized():
            return False
        if QGuiApplication.platformName() == "xcb":
            etkin = x11.etkin_pencere()
            if etkin is not None:
                return etkin == int(self.winId())
        return self.isActiveWindow() or time.monotonic() - self._odak_kaybi < 0.5

    def gecis(self):
        if self.one_cikmis():
            self.gizle()
        else:
            self.goster()

    def ileti(self, veri_):
        for komut in bytes(veri_).decode(errors="ignore").split():
            if komut == "gecis":
                self.gecis()
            elif komut == "goster":
                self.goster()

    def changeEvent(self, e):
        if e.type() == QEvent.ActivationChange and not self.isActiveWindow():
            self._odak_kaybi = time.monotonic()
        super().changeEvent(e)

    def cik(self):
        self.cikiliyor = True
        self.close()

    def closeEvent(self, e):
        self.ayarlar.setValue("geometri", self.saveGeometry())
        if not self.cikiliyor and self.ayarlar.value("arka_plan", "true") == "true":
            # Süreç arka planda kalır; bir sonraki açılış anında olur.
            e.ignore()
            self.hide()
            return
        super().closeEvent(e)
        QApplication.instance().quit()


def calistir():
    if any(x in ("--surum", "--version", "-v") for x in sys.argv[1:]):
        print(f"Görev Yöneticisi {__version__}")
        return 0
    if any(x in ("--yardim", "--help", "-h") for x in sys.argv[1:]):
        print("Kullanım: gorev-yoneticisi [--surum] [--yardim]\n"
              "Windows 11 tarzı görev yöneticisi. Zaten açıksa pencereyi açar ya da gizler.\n"
              "  --arka-plan  pencereyi göstermeden arka planda başlat\n"
              "  --goster     pencereyi her durumda öne getir")
        return 0
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    # Oturum kapanırken kapatma olayı yok sayılırsa çıkış engellenmesin.
    QGuiApplication.setFallbackSessionManagementEnabled(False)
    uyg = QApplication(sys.argv)
    uyg.setQuitOnLastWindowClosed(False)
    uyg.setApplicationName("Görev Yöneticisi")
    uyg.setOrganizationName("Oktobus")
    uyg.setApplicationVersion(__version__)
    uyg.setDesktopFileName("gorev-yoneticisi")
    uyg.setStyle("Fusion")

    # Tek örnek: zaten açıksa var olan pencereyi öne getir
    arka_plan = "--arka-plan" in sys.argv[1:]
    soket = QLocalSocket()
    soket.connectToServer(SUNUCU_ADI)
    if soket.waitForConnected(300):
        if not arka_plan:
            soket.write(b"goster")
            soket.waitForBytesWritten(300)
        soket.disconnectFromServer()
        return 0

    pencere = AnaPencere()
    uyg.commitDataRequest.connect(lambda _: setattr(pencere, "cikiliyor", True))
    QLocalServer.removeServer(SUNUCU_ADI)
    sunucu = QLocalServer()
    sunucu.listen(SUNUCU_ADI)

    def baglanti():
        while sunucu.hasPendingConnections():
            s = sunucu.nextPendingConnection()
            # Başlatıcı iletisini yazıp hemen çıkar; iletiyi burada bekleyip okumak
            # sinyal sırasına bağlı kayıpları önler.
            if s.bytesAvailable() or s.waitForReadyRead(200):
                pencere.ileti(s.readAll())
            s.disconnectFromServer()
            s.deleteLater()
    sunucu.newConnection.connect(baglanti)

    if not arka_plan:
        pencere.show()
    return uyg.exec_()
