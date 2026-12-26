from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit
)
from PyQt6.QtCore import QDate
from ui.yardimcilar import para_formatla
from core.finans import FinansServisi

class FinansEkrani(QWidget):
    def __init__(self,db):
        super().__init__()

        self.baslangic_kutusu = QDateEdit()
        self.baslangic_kutusu.setDate(QDate.currentDate().addMonths(-1))
        self.baslangic_kutusu.setCalendarPopup(True)

        self.bitis_kutusu = QDateEdit()
        self.bitis_kutusu.setDate(QDate.currentDate())
        self.bitis_kutusu.setCalendarPopup(True)

        goster_butonu = QPushButton("Goster")
        self.servis = FinansServisi(db)
        goster_butonu.clicked.connect(self.ozeti_yenile)

        ust_satir = QHBoxLayout()
        ust_satir.addWidget(QLabel("Baslangic:"))
        ust_satir.addWidget(self.baslangic_kutusu)
        ust_satir.addWidget(QLabel("Bitis:"))
        ust_satir.addWidget(self.bitis_kutusu)
        ust_satir.addWidget(goster_butonu)
        ust_satir.addStretch()

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(2)
        self.tablo.setHorizontalHeaderLabels(["Kalem", "Tutar"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        ana_duzen = QVBoxLayout()
        ana_duzen.addLayout(ust_satir)
        ana_duzen.addWidget(self.tablo)
        self.setLayout(ana_duzen)

        self.ozeti_yenile()

    def ozeti_yenile(self):
        ozet = self.servis.ozet(self.baslangic_kutusu.date(), self.bitis_kutusu.date())
        satirlar = [
            ("Gelir", ozet["gelir"]),
            ("Gider", ozet["gider"]),
            ("Net Kar", ozet["gelir"] - ozet["gider"]),
            ("Musteri Borclari", ozet["borc"]),
        ]
        self.tablo.setRowCount(len(satirlar))
        for satir_no, (etiket, tutar) in enumerate(satirlar):
            self.tablo.setItem(satir_no, 0, QTableWidgetItem(etiket))
            self.tablo.setItem(satir_no, 1, QTableWidgetItem(para_formatla(tutar)))