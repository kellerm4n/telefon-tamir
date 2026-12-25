from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt
from core.urun import UrunServisi


class StokEkrani(QWidget):
    def __init__(self,db):
        super().__init__()
        
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(3)
        self.tablo.setHorizontalHeaderLabels(["Urun Adi", "Kategori", "Stok"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        duzen = QVBoxLayout()
        duzen.addWidget(self.tablo)
        self.setLayout(duzen)
        self.servis=UrunServisi(db)
        self.tabloyu_doldur()

    def tabloyu_doldur(self):
        urunler = self.servis.listele()
        self.tablo.setRowCount(len(urunler))

        for satir_no, urun in enumerate(urunler):
            self.tablo.setItem(satir_no, 0, QTableWidgetItem(urun["ad"]))
            self.tablo.setItem(satir_no, 1, QTableWidgetItem(urun["kategori"]))

            stok_hucresi = QTableWidgetItem(str(urun["stok"]))
            if urun["stok"] < urun["min_stok"]:
                stok_hucresi.setBackground(Qt.GlobalColor.red)
            self.tablo.setItem(satir_no, 2, stok_hucresi)

