from ui.urunler import UrunlerEkrani
from ui.finans import FinansEkrani
from ui.tamir import TamirEkrani
from ui.alim import AlimEkrani
from ui.satis import SatisEkrani
from ui.musteriler import MusterilerEkrani
from PyQt6.QtCore import QDate, QLocale, QPointF, QSize
from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QFrame,
                             QListWidget, QPushButton)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from ui.tema import koyu_mu, logo_simgesi, menu_simgesi, tema_degistir, telefon_logosu
from ui.stok import StokEkrani
from ui.animasyon import durdur, sayfa_gecisi, tema_gecisi
from ui.borclar import BorclarEkrani
from ui.cerceve import Surukle, UstAlan, tutamaclar_kur, tutamaclari_yerlestir
from core.alim import AlimServisi
from core.urun import UrunServisi
from core.satis import SatisServisi
from core.musteri import MusteriServisi
from core.finans import FinansServisi


class AnaPencere(QMainWindow):
    def __init__(self,db):
        super().__init__()
        self.gecis = None  # suren animasyon
        self.setWindowTitle("Telefon Dükkanı")  # gorev cubugunda gorunur
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowMinMaxButtonsHint)
        self.setWindowIcon(logo_simgesi())
        self.resize(1240, 780)
        self.setMinimumSize(920, 560)
        self.sekmeler = QTabWidget()
        self.sekmeler.setDocumentMode(True)
        self.servis = AlimServisi(db)
        self.musteri_servisi=MusteriServisi(db)
        self.urun_servisi = UrunServisi(db)
        self.satis_servisi=SatisServisi(db)
        self.finans_servisi=FinansServisi(db)
        self.sekmeler.addTab(UrunlerEkrani(db), "Urunler")
        self.sekmeler.addTab(SatisEkrani(db), "Satis")
        self.sekmeler.addTab(AlimEkrani(db), "Alim")
        self.stok_ekrani = StokEkrani(db)
        self.sekmeler.addTab(self.stok_ekrani, "Stok")
        self.sekmeler.addTab(TamirEkrani(db), "Tamir")
        self.sekmeler.addTab(MusterilerEkrani(db), "Musteriler")
        self.sekmeler.addTab(FinansEkrani(db), "Finans")
        self.sekmeler.addTab(BorclarEkrani(db), "Borclar")
        for i in range(self.sekmeler.count()):
            duzen = self.sekmeler.widget(i).layout()
            if duzen:
                duzen.setContentsMargins(32, 0, 32, 24)
                duzen.setSpacing(14)
        self.basliklari_ekle()
        self.kenar_menu_kur()
        self.sekmeler.currentChanged.connect(self.sekme_degisti)

    def basliklari_ekle(self):
        """Kendi basligi olmayan ekranlara sayfa basligi koyar."""
        adlar = {1: "Satış", 2: "Alım", 3: "Stok", 4: "Tamir", 6: "Finans", 7: "Borçlar"}
        for i, ad in adlar.items():
            self.sekmeler.widget(i).layout().insertWidget(0, QLabel(ad, objectName="baslik"))

    def kenar_menu_kur(self):
        """Sekme cubugunu gizleyip ayni sekmeleri yan menuden yonetir."""
        adlar = ["Ürünler", "Satış", "Alım", "Stok", "Tamir", "Müşteriler", "Finans", "Borçlar"]
        self.menu = QListWidget(objectName="menu")
        self.menu.addItems(adlar)
        for i in range(self.menu.count()):
            self.menu.item(i).setSizeHint(QSize(0, 42))
            self.menu.item(i).setIcon(menu_simgesi(i))
        self.menu.setIconSize(QSize(20, 20))
        self.menu.setCurrentRow(0)
        self.menu.currentRowChanged.connect(self.sayfaya_gec)
        self.sekmeler.currentChanged.connect(self.menu.setCurrentRow)
        self.sekmeler.tabBar().hide()

        kenar = Surukle(objectName="kenar")
        kenar.setFixedWidth(232)
        duzen = QVBoxLayout(kenar)
        duzen.setContentsMargins(14, 22, 14, 14)
        duzen.setSpacing(2)
        logo = QLabel()
        logo.setPixmap(telefon_logosu(28))
        marka_satiri = QHBoxLayout()
        marka_satiri.setSpacing(8)
        marka_satiri.addWidget(logo)
        marka_satiri.addWidget(QLabel("Telefon Dükkanı", objectName="marka"))
        marka_satiri.addStretch()
        duzen.addLayout(marka_satiri)
        duzen.addWidget(QLabel("Stok ve teknik servis", objectName="soluk"))
        duzen.addSpacing(20)
        duzen.addWidget(self.menu)
        self.tema_dugmesi = QPushButton()
        self.tema_dugmesi.clicked.connect(self.tema_degistir_tiklandi)
        self.tema_dugmesi_yaz()
        duzen.addWidget(self.tema_dugmesi)
        QShortcut(QKeySequence("F11"), self, self.tam_ekran_degistir)
        duzen.addSpacing(8)
        tarih = QLocale(QLocale.Language.Turkish).toString(QDate.currentDate(), "d MMMM yyyy")
        duzen.addWidget(QLabel(tarih, objectName="soluk"))

        govde = QWidget()
        yatay = QHBoxLayout(govde)
        yatay.setContentsMargins(0, 0, 0, 0)
        yatay.setSpacing(0)
        yatay.addWidget(kenar)
        sag = QVBoxLayout()
        sag.setContentsMargins(0, 0, 0, 0)
        sag.setSpacing(0)
        sag.addWidget(UstAlan(self))
        sag.addWidget(self.sekmeler)
        yatay.addLayout(sag)
        self.setCentralWidget(govde)
        self.tutamaclar = tutamaclar_kur(self)

    def tam_ekran_degistir(self):
        self.showMaximized() if self.isFullScreen() else self.showFullScreen()

    def resizeEvent(self, olay):
        super().resizeEvent(olay)
        durdur(self.gecis)  # eski goruntuler yeni boyuta uymaz
        if hasattr(self, "tutamaclar"):
            tutamaclari_yerlestir(self, self.tutamaclar)

    def sayfaya_gec(self, i):
        onceki = self.sekmeler.currentIndex()
        if i == onceki:
            return
        durdur(self.gecis)
        if not self.isVisible():
            self.sekmeler.setCurrentIndex(i)
            return
        eski = self.sekmeler.grab()
        self.sekmeler.setCurrentIndex(i)  # veriler burada yenilenir
        yeni = self.sekmeler.grab()
        self.gecis = sayfa_gecisi(self.sekmeler, eski, yeni, 1 if i > onceki else -1)

    def tema_dugmesi_yaz(self):
        self.tema_dugmesi.setText("☀  Açık temaya geç" if koyu_mu() else "☾  Koyu temaya geç")

    def tema_degistir_tiklandi(self):
        durdur(self.gecis)
        govde = self.centralWidget()
        eski = govde.grab()
        merkez = QPointF(self.tema_dugmesi.mapTo(govde, self.tema_dugmesi.rect().center()))
        tema_degistir()
        self.tema_dugmesi_yaz()
        # elle renklendirilen hucreleri yeni temaya uydur (veri yeniden okunmaz)
        for i in range(self.sekmeler.count()):
            ekran = self.sekmeler.widget(i)
            if hasattr(ekran, "tema_yenile"):
                ekran.tema_yenile()
        if self.isVisible():
            self.gecis = tema_gecisi(govde, eski, merkez)

    def sekme_degisti(self, i):
        ekran = self.sekmeler.widget(i)
        for ad in ("listeleri_yenile", "tabloyu_doldur"):
            if hasattr(ekran, ad):
                getattr(ekran, ad)()
