from ui.genel_bakis import GenelBakisEkrani
from ui.urunler import UrunlerEkrani
from ui.finans import FinansEkrani
from ui.tamir import TamirEkrani
from ui.alim import AlimEkrani
from ui.satis import SatisEkrani
from ui.musteriler import MusterilerEkrani
from PyQt6.QtCore import QDate, QLocale, QPointF, QSize
from PyQt6.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit,
                             QListWidget, QListWidgetItem, QPushButton)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from ui.tema import koyu_mu, logo_simgesi, menu_simgesi, tema_degistir, telefon_logosu
from ui.stok import StokEkrani
from ui.animasyon import durdur, sayfa_gecisi, tema_gecisi
from ui.borclar import BorclarEkrani
from ui.cerceve import Surukle, UstAlan, tutamaclar_kur, tutamaclari_yerlestir
from ui.yardimcilar import Pencere
from core.alim import AlimServisi
from core.urun import UrunServisi
from core.satis import SatisServisi
from core.musteri import MusteriServisi
from core.finans import FinansServisi


class AnaPencere(QMainWindow):
    def __init__(self,db):
        super().__init__()
        self.gecis = None  # suren animasyon
        self.setWindowTitle("Işık İletişim — Teknik Servis ve Stok Yönetimi")  # gorev cubugunda gorunur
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
        self.db = db
        self.sekmeler.addTab(GenelBakisEkrani(db, self.sayfaya_gec), "Genel Bakis")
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
        adlar = {2: "Satış", 3: "Alım", 4: "Stok", 5: "Tamir", 7: "Finans", 8: "Borçlar"}
        for i, ad in adlar.items():
            self.sekmeler.widget(i).layout().insertWidget(0, QLabel(ad, objectName="baslik"))

    def kenar_menu_kur(self):
        """Sekme cubugunu gizleyip ayni sekmeleri yan menuden yonetir."""
        adlar = ["Genel Bakış", "Ürünler", "Satış", "Alım", "Stok", "Tamir", "Müşteriler", "Finans", "Borçlar"]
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
        marka_satiri.addWidget(QLabel("Işık İletişim", objectName="marka"))
        marka_satiri.addStretch()
        duzen.addLayout(marka_satiri)
        duzen.addWidget(QLabel("Teknik Servis · Satış · Stok", objectName="soluk"))
        duzen.addSpacing(20)
        duzen.addWidget(self.menu)
        self.tema_dugmesi = QPushButton()
        self.tema_dugmesi.clicked.connect(self.tema_degistir_tiklandi)
        self.tema_dugmesi_yaz()
        duzen.addWidget(self.tema_dugmesi)
        QShortcut(QKeySequence("F11"), self, self.tam_ekran_degistir)
        QShortcut(QKeySequence("Ctrl+K"), self, self.hizli_arama_ac)
        duzen.addSpacing(8)
        duzen.addWidget(QLabel("Ctrl+K  Hızlı git", objectName="soluk"))
        durum_lbl = QLabel("● SQL Server bağlı", objectName="soluk")
        durum_lbl.setStyleSheet("color: #6CC49B; font-size: 8.5pt;")
        duzen.addWidget(durum_lbl)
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

    def hizli_arama_ac(self):
        """Ctrl+K ile ekranlar, urunler ve musteriler arasinda hizli gecis."""
        d = Pencere(self, "Hızlı Git (Ctrl+K)", onay="Git", genislik=460)
        arama = QLineEdit()
        arama.setPlaceholderText("Sayfa, ürün, SKU veya müşteri adı yazın...")
        liste = QListWidget()
        liste.setMinimumHeight(240)
        d.govde.addWidget(arama)
        d.govde.addWidget(liste)

        kayitlar = []
        sayfalar = ["Genel Bakış", "Ürünler", "Satış", "Alım", "Stok", "Tamir", "Müşteriler", "Finans", "Borçlar"]
        for i, ad in enumerate(sayfalar):
            kayitlar.append((f"Sayfa · {ad}", i))
        for u in self.urun_servisi.listele():
            kayitlar.append((f"Ürün · {u['ad']} ({u['sku']}) — {u['stok']} adet", 1))
        for m in self.musteri_servisi.listele():
            kayitlar.append((f"Müşteri · {m['ad_soyad']}", 6))

        def doldur(metin=""):
            liste.clear()
            q = metin.strip().casefold()
            for etiket, sekme in kayitlar:
                if not q or q in etiket.casefold():
                    oge = QListWidgetItem(etiket, liste)
                    oge.setData(Qt.ItemDataRole.UserRole, sekme)
            if liste.count() > 0:
                liste.setCurrentRow(0)

        arama.textChanged.connect(doldur)
        liste.itemDoubleClicked.connect(lambda *_: d.accept())
        doldur()
        arama.setFocus()
        if d.exec() and liste.currentItem():
            self.sayfaya_gec(liste.currentItem().data(Qt.ItemDataRole.UserRole))

    def sekme_degisti(self, i):
        ekran = self.sekmeler.widget(i)
        for ad in ("listeleri_yenile", "tabloyu_doldur"):
            if hasattr(ekran, ad):
                getattr(ekran, ad)()
