from ui.urunler import UrunlerEkrani
from ui.finans import FinansEkrani
from ui.tamir import TamirEkrani
from ui.alim import AlimEkrani
from ui.satis import SatisEkrani
from ui.musteriler import MusterilerEkrani
from PyQt6.QtWidgets import QMainWindow, QTabWidget
from ui.stok import StokEkrani
from ui.borclar import BorclarEkrani
from core.alim import AlimServisi
from core.urun import UrunServisi
from core.satis import SatisServisi
from core.musteri import MusteriServisi
from core.finans import FinansServisi
class AnaPencere(QMainWindow):
    def __init__(self,db):
        super().__init__()
        self.setWindowTitle("Telefon Dukkani Yonetim Sistemi")
        self.resize(1000, 650)
        self.sekmeler = QTabWidget()
        self.setCentralWidget(self.sekmeler)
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
        self.sekmeler.addTab(TamirEkrani(), "Tamir")
        self.sekmeler.addTab(MusterilerEkrani(db), "Musteriler")
        self.sekmeler.addTab(FinansEkrani(db), "Finans")
        self.sekmeler.addTab(BorclarEkrani(db), "Borclar")
        self.sekmeler.currentChanged.connect(self.sekme_degisti)

    def sekme_degisti(self, i):
        ekran = self.sekmeler.widget(i)
        for ad in ("listeleri_yenile", "tabloyu_doldur"):
            if hasattr(ekran, ad):
                getattr(ekran, ad)()
