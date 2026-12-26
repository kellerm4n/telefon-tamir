from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QComboBox, QLineEdit,
    QPushButton, QSpinBox, QDoubleSpinBox, QLabel
)

from ui.yardimcilar import hata_goster, bilgi_goster, VadeKutusu, form_penceresi
from core.alim import AlimServisi
from core.urun import UrunServisi

class AlimEkrani(QWidget):
    def __init__(self,db):
        super().__init__()

        self.tedarikci_kutusu = QComboBox()
        self.urun_kutusu = QComboBox()
        self.listeleri_yenile()
        self.adet_kutusu = QSpinBox()
        self.adet_kutusu.setMinimum(1)
        self.adet_kutusu.setMaximum(100000)
        self.servis = AlimServisi(db)     
        self.urun_servisi = UrunServisi(db)
        self.maliyet_kutusu = QDoubleSpinBox()
        self.maliyet_kutusu.setMaximum(1_000_000)
        self.maliyet_kutusu.setSuffix(" TL")

        self.odenen_kutusu = QDoubleSpinBox(maximum=100_000_000, suffix=" TL")
        self.odeme_kutusu = QComboBox()
        self.odeme_kutusu.addItems(["Nakit", "Kredi Kartı", "Havale/EFT"])
        self.vade_kutusu = VadeKutusu()
        tedarikci_butonu = QPushButton("Yeni Tedarikci")
        tedarikci_butonu.clicked.connect(self.tedarikci_ekle_tiklandi)

        kaydet_butonu = QPushButton("Kaydet")
        kaydet_butonu.clicked.connect(self.kaydet_tiklandi)

        form = QFormLayout()
        form.addRow("Tedarikci:", self.tedarikci_kutusu)
        form.addRow("Urun:", self.urun_kutusu)
        form.addRow("Adet:", self.adet_kutusu)
        form.addRow("Maliyet (birim):", self.maliyet_kutusu)

        form.addRow("Odenen:", self.odenen_kutusu)
        form.addRow("Odeme Yontemi:", self.odeme_kutusu)
        form.addRow("Vade:", self.vade_kutusu)
        form.addRow("", tedarikci_butonu)

        ana_duzen = QVBoxLayout()
        ana_duzen.addWidget(QLabel("Yeni Alim Kaydi"))
        ana_duzen.addLayout(form)
        ana_duzen.addWidget(kaydet_butonu)
        ana_duzen.addStretch()
        self.setLayout(ana_duzen)

    def listeleri_yenile(self):
        self.tedarikci_kutusu.clear()
        for t in self.servis.tedarikci_listele():
            self.tedarikci_kutusu.addItem(t["ad"], t["tedarikci_id"])
        self.urun_kutusu.clear()
        for u in self.urun_servisi.listele():
            self.urun_kutusu.addItem(u["ad"], u["urun_id"])

    def kaydet_tiklandi(self):
        if self.urun_kutusu.currentData() is None:
            hata_goster(self, "Once urun ekleyin.")
            return
        if self.maliyet_kutusu.value() <= 0:
            hata_goster(self, "Maliyet 0'dan buyuk olmalidir.")
            return
        if self.tedarikci_kutusu.currentData() is None:
            hata_goster(self, "Once tedarikci ekleyin.")
            return
        if self.odenen_kutusu.value() > self.adet_kutusu.value() * self.maliyet_kutusu.value():
            hata_goster(self, "Odenen tutar toplami asamaz.")
            return
        self.servis.alim_kaydet(self.tedarikci_kutusu.currentData(), self.urun_kutusu.currentData(),
                    self.adet_kutusu.value(), self.maliyet_kutusu.value(),
                    self.odenen_kutusu.value(), self.odeme_kutusu.currentText(), self.vade_kutusu.deger())
        self.odenen_kutusu.setValue(0)
        bilgi_goster(self, "Alim kaydedildi.")
        self.adet_kutusu.setValue(1)
        self.maliyet_kutusu.setValue(0)

    def tedarikci_ekle_tiklandi(self):
        ad, telefon, vergi_no = QLineEdit(), QLineEdit(), QLineEdit()
        ad.setMaxLength(100)
        telefon.setMaxLength(20)
        vergi_no.setMaxLength(20)
        if not form_penceresi(self, "Yeni Tedarikci",
                              [("Ad", ad), ("Telefon", telefon), ("Vergi No", vergi_no)]):
            return
        if not ad.text().strip():
            hata_goster(self, "Ad bos birakilamaz.")
            return
        self.servis.tedarikci_ekle(ad.text().strip(), telefon.text().strip() or None,
                       vergi_no.text().strip() or None)
        self.listeleri_yenile()
