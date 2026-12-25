from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QLineEdit, QLabel, QDialog, QFormLayout,
    QDialogButtonBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt
from core.sahte_veri import musteri_listele, musteri_ekle, musteri_guncelle
from ui.yardimcilar import para_formatla, hata_goster
from core.musteri import MusteriServisi


class MusteriFormuDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yeni Musteri")
        self.ad_kutusu = QLineEdit()
        self.telefon_kutusu = QLineEdit()
        self.eposta_kutusu = QLineEdit()

        self.fiyat_kutusu = QDoubleSpinBox(maximum=10_000_000, suffix=" TL")

        form = QFormLayout()
        form.addRow("Ad Soyad:", self.ad_kutusu)
        form.addRow("Telefon:", self.telefon_kutusu)
        form.addRow("E-posta:", self.eposta_kutusu)
        form.addRow("Fiyat:", self.fiyat_kutusu)

        butonlar = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        butonlar.accepted.connect(self.kontrol_et)
        butonlar.rejected.connect(self.reject)

        duzen = QVBoxLayout()
        duzen.addLayout(form)
        duzen.addWidget(butonlar)
        self.setLayout(duzen)

    def kontrol_et(self):
        if not self.ad_kutusu.text().strip():
            hata_goster(self, "Ad Soyad bos birakilamaz.")
            return
        self.accept()

    def veriyi_al(self):
        return (self.ad_kutusu.text().strip(), self.telefon_kutusu.text().strip(),
                self.eposta_kutusu.text().strip() or None,
                self.fiyat_kutusu.value())


class MusterilerEkrani(QWidget):
    def __init__(self,db):
        super().__init__()

        ekle_butonu = QPushButton("Ekle")
        ekle_butonu.clicked.connect(self.musteri_ekle_tiklandi)

        duzenle_butonu = QPushButton("Duzenle")
        duzenle_butonu.clicked.connect(self.duzenle_tiklandi)

        ust_satir = QHBoxLayout()
        ust_satir.addWidget(QLabel("Musteriler"))
        ust_satir.addStretch()
        ust_satir.addWidget(ekle_butonu)
        ust_satir.addWidget(duzenle_butonu)

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(4)
        self.tablo.setHorizontalHeaderLabels(["Ad Soyad", "Telefon", "Fiyat", "Kalan Borc"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tablo.setSortingEnabled(True)

        ana_duzen = QVBoxLayout()
        ana_duzen.addLayout(ust_satir)
        ana_duzen.addWidget(self.tablo)
        self.setLayout(ana_duzen)
        self.servis = MusteriServisi(db)
        self.tabloyu_doldur()

    def tabloyu_doldur(self):
        musteriler = self.servis.listele()
        self.tablo.setSortingEnabled(False)
        self.tablo.setRowCount(len(musteriler))
        for satir_no, m in enumerate(musteriler):
            self.tablo.setItem(satir_no, 0, self.ad_hucresi(m))
            self.tablo.setItem(satir_no, 1, QTableWidgetItem(m["telefon"] or ""))
            self.tablo.setItem(satir_no, 2, QTableWidgetItem(para_formatla(m["fiyat"])))
            self.tablo.setItem(satir_no, 3, QTableWidgetItem(para_formatla(m["kalan_borc"])))
        self.tablo.setSortingEnabled(True)

    def musteri_ekle_tiklandi(self):
        dialog = MusteriFormuDialog(self)
        if dialog.exec():
            try:
                ad,telefon,eposta,fiyat=dialog.veriyi_al()
                self.servis.ekle(ad,telefon or None,eposta,fiyat)
                self.tabloyu_doldur()
            except Exception as e:
                return hata_goster(self,f"müşteri eklenemedi{e}")

    def ad_hucresi(self, m):
        # ID hucrede saklanir, tablo siralansa da dogru musteri duzenlenir
        hucre = QTableWidgetItem(m["ad_soyad"])
        hucre.setData(Qt.ItemDataRole.UserRole, m["musteri_id"])
        return hucre

    def duzenle_tiklandi(self):
        satir = self.tablo.currentRow()
        if satir < 0:
            hata_goster(self, "Once bir musteri secin.")
            return
        musteri_id = self.tablo.item(satir, 0).data(Qt.ItemDataRole.UserRole)
        m = next(k for k in self.servis.listele() if k["musteri_id"] == musteri_id)
        dialog = MusteriFormuDialog(self)
        dialog.setWindowTitle("Musteriyi Duzenle")
        dialog.ad_kutusu.setText(m["ad_soyad"])
        dialog.telefon_kutusu.setText(m["telefon"] or "")
        dialog.eposta_kutusu.setText(m["eposta"] or "")
        dialog.fiyat_kutusu.setValue(float(m["fiyat"]))
        if dialog.exec():
            ad, telefon, eposta, fiyat = dialog.veriyi_al()
            self.servis.guncelle(musteri_id, ad, telefon or None, eposta, fiyat)
            self.tabloyu_doldur()
