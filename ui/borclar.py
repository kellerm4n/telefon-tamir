from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QPushButton, QComboBox, QDoubleSpinBox, QLabel)
from core.finans import FinansServisi
from ui.grafik import SutunGrafik
from ui.yardimcilar import para_formatla, hata_goster, form_penceresi


class BorclarEkrani(QWidget):
    def __init__(self,db):
        super().__init__()
        self.faturalar = []
        self.servis_finans_servisi=FinansServisi(db)
        self.tablo=QTableWidget(0,7)
        self.tablo.setHorizontalHeaderLabels(["Fatura No","Taraf","Toplam","Ödenen","Kalan","Vade","Tür"])
        self.tablo.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        buton = QPushButton("Ödeme Ekle")
        buton.clicked.connect(self.odeme_tiklandi)
        duzen = QVBoxLayout(self)
        duzen.addWidget(self.tablo)
        duzen.addWidget(buton, alignment=Qt.AlignmentFlag.AlignRight)
        self.grafik = SutunGrafik()
        duzen.addWidget(QLabel("Alacak ve borç toplamı",objectName="bolum"))
        duzen.addWidget(self.grafik)
        self.tabloyu_doldur()

    def tabloyu_doldur(self):
        self.faturalar = self.servis_finans_servisi.acik_fatura_listele()
        self.tablo.setRowCount(len(self.faturalar))
        self.grafik.veri_ver([
            (etiket,sum(f['kalan'] for f in self.faturalar if f['tur']==tur),renk_adi)
            for etiket,tur,renk_adi in (("Alacağım","Alacak","olumlu"),("Borcum","Borç","uyari"))
        ])
        for i, f in enumerate(self.faturalar):
            vade = f["vade_tarihi"].toString("dd.MM.yyyy") if f["vade_tarihi"] else ""
            degerler = [f["fatura_no"], f["taraf"], para_formatla(f["toplam"]),
                        para_formatla(f['odenen']),para_formatla(f['kalan']),vade,f['tur']]
            for j, d in enumerate(degerler):
                self.tablo.setItem(i, j, QTableWidgetItem(d))

    def odeme_tiklandi(self):
        satir = self.tablo.currentRow()
        if satir < 0:
            hata_goster(self, "Önce bir fatura seçin.")
            return
        f = self.faturalar[satir]
        tutar = QDoubleSpinBox(minimum=0.01, maximum=f["kalan"], suffix=" TL")
        tutar.setValue(f["kalan"])
        yontem = QComboBox()
        yontem.addItems(self.servis_finans_servisi.odeme_yontemi_listele())
        if form_penceresi(self, "Ödeme Ekle", [("Tutar", tutar), ("Yöntem", yontem)]):
            try:
                if not self.servis_finans_servisi.odeme_ekle(f["fatura_id"], tutar.value(), yontem.currentText()):
                    hata_goster(self,"Ödeme kaydedilemedi.")
            except Exception as e:
                hata_goster(self,str(e))
            self.tabloyu_doldur()
