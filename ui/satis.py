from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QSpinBox, QDoubleSpinBox
)
from core.satis import SatisServisi
from core.musteri import MusteriServisi
from ui.yardimcilar import para_formatla, hata_goster, bilgi_goster, VadeKutusu


class SatisEkrani(QWidget):
    def __init__(self,db):
        super().__init__()
        self.satis_servisi=SatisServisi(db)
        self.satis_servisi.musteri_servisi=MusteriServisi(db)
        self.sepet = []  # sepete eklenen urunlerin listesi

        # --- Ust satir: urun + adet + sepete ekle ---
        self.urun_kutusu = QComboBox()
        self.musteri_kutusu = QComboBox()
        self.listeleri_yenile()
        self.adet_kutusu = QSpinBox()
        self.adet_kutusu.setMinimum(1)
        self.adet_kutusu.setMaximum(1000)

        sepete_ekle_butonu = QPushButton("Sepete Ekle")
        sepete_ekle_butonu.clicked.connect(self.sepete_ekle)

        ust_satir = QHBoxLayout()
        ust_satir.addWidget(QLabel("Musteri:"))
        ust_satir.addWidget(self.musteri_kutusu)
        ust_satir.addWidget(QLabel("Urun:"))
        ust_satir.addWidget(self.urun_kutusu)
        ust_satir.addWidget(QLabel("Adet:"))
        ust_satir.addWidget(self.adet_kutusu)
        ust_satir.addWidget(sepete_ekle_butonu)

        # --- Sepet tablosu ---
        self.sepet_tablosu = QTableWidget()
        self.sepet_tablosu.setColumnCount(4)
        self.sepet_tablosu.setHorizontalHeaderLabels(["Urun", "Adet", "Birim Fiyat", "Ara Toplam"])
        self.sepet_tablosu.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        # --- Alt satir: toplam + odeme + tamamla ---
        self.toplam_etiketi = QLabel("Toplam: " + para_formatla(0))
        self.toplam_etiketi.setStyleSheet("font-weight: bold;")

        self.odeme_kutusu = QComboBox()
        self.odeme_kutusu.addItems(["Nakit", "Kredi Kartı", "Havale/EFT"])

        self.odenen_kutusu = QDoubleSpinBox(maximum=100_000_000, suffix=" TL")
        self.vade_kutusu = VadeKutusu()

        satisi_tamamla_butonu = QPushButton("Satisi Tamamla")
        satisi_tamamla_butonu.clicked.connect(self.satisi_tamamla_tiklandi)

        alt_satir = QHBoxLayout()
        alt_satir.addWidget(self.toplam_etiketi)
        alt_satir.addStretch()
        alt_satir.addWidget(QLabel("Odeme Yontemi:"))
        alt_satir.addWidget(self.odeme_kutusu)
        alt_satir.addWidget(QLabel("Odenen:"))
        alt_satir.addWidget(self.odenen_kutusu)
        alt_satir.addWidget(self.vade_kutusu)
        alt_satir.addWidget(satisi_tamamla_butonu)

        ana_duzen = QVBoxLayout()
        ana_duzen.addLayout(ust_satir)
        ana_duzen.addWidget(self.sepet_tablosu)
        ana_duzen.addLayout(alt_satir)
        self.setLayout(ana_duzen)

    def listeleri_yenile(self):
        self.urun_kutusu.clear()
        for u in self.satis_servisi.urun_servisi.listele():
            self.urun_kutusu.addItem(f"{u['ad']} - {para_formatla(u['satis_fiyati'])}", u)
        self.musteri_kutusu.clear()
        for m in self.satis_servisi.musteri_servisi.listele():
            self.musteri_kutusu.addItem(m["ad_soyad"], m["musteri_id"])

    def sepete_ekle(self):
        urun = self.urun_kutusu.currentData()
        adet = self.adet_kutusu.value()

        if urun is None:
            return
        sepette = sum(s["miktar"] for s in self.sepet if s["urun_id"] == urun["urun_id"])
        if urun["stok"] < sepette + adet:
            hata_goster(self, f"Yetersiz stok! Mevcut stok: {urun['stok']}")
            return

        self.sepet.append({
            "urun_id": urun["urun_id"], "ad": urun["ad"],
            "miktar": adet, "birim_fiyat": urun["satis_fiyati"],
        })
        self.sepet_tablosunu_yenile()

    def sepet_tablosunu_yenile(self):
        self.sepet_tablosu.setRowCount(len(self.sepet))
        toplam = 0
        for satir_no, kalem in enumerate(self.sepet):
            ara_toplam = kalem["miktar"] * kalem["birim_fiyat"]
            toplam += ara_toplam
            self.sepet_tablosu.setItem(satir_no, 0, QTableWidgetItem(kalem["ad"]))
            self.sepet_tablosu.setItem(satir_no, 1, QTableWidgetItem(str(kalem["miktar"])))
            self.sepet_tablosu.setItem(satir_no, 2, QTableWidgetItem(para_formatla(kalem["birim_fiyat"])))
            self.sepet_tablosu.setItem(satir_no, 3, QTableWidgetItem(para_formatla(ara_toplam)))
        self.odenen_kutusu.setValue(toplam)
        self.toplam_etiketi.setText("Toplam: " + para_formatla(toplam))

    def satisi_tamamla_tiklandi(self):
        if not self.sepet:
            hata_goster(self, "Sepet bos, once urun ekleyin.")
            return

        odeme = self.odeme_kutusu.currentText()
        if self.musteri_kutusu.currentData() is None:
            hata_goster(self, "Musteri secin.")
            return
        toplam = sum(s["miktar"] * s["birim_fiyat"] for s in self.sepet)
        if self.odenen_kutusu.value() > toplam + 0.005:
            hata_goster(self, "Odenen tutar toplami asamaz.")
            return
        self.satis_servisi.satisi_tamamla(self.musteri_kutusu.currentData(), self.sepet, odeme,
                       self.odenen_kutusu.value(), self.vade_kutusu.deger())

        bilgi_goster(self, "Satis tamamlandi.")
        self.sepet = []
        self.listeleri_yenile()
        self.sepet_tablosunu_yenile()
        
