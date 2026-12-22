from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QSpinBox,
    QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import Qt
from core.sahte_veri import (KATEGORILER, MARKALAR, URUN_DURUMLARI, model_listele,
                            urun_ekle, urun_listele, urun_pasif_yap, urun_stok_ayarla)
from ui.yardimcilar import hata_goster


class UrunlerEkrani(QWidget):
    def __init__(self):
        super().__init__()

        self.arama_kutusu = QLineEdit()
        self.arama_kutusu.setPlaceholderText("Urun adinda ara...")
        self.arama_kutusu.textChanged.connect(self.tabloyu_doldur)

        self.kategori_filtresi = QComboBox()
        self.kategori_filtresi.addItems(["Tumu"] + KATEGORILER)
        self.kategori_filtresi.currentTextChanged.connect(self.tabloyu_doldur)

        ekle_butonu = QPushButton("Ekle")
        sil_butonu = QPushButton("Sil")
        ekle_butonu.clicked.connect(self.ekle_tiklandi)
        sil_butonu.clicked.connect(self.sil_tiklandi)

        ust_satir = QHBoxLayout()
        ust_satir.addWidget(QLabel("Ara:"))
        ust_satir.addWidget(self.arama_kutusu)
        ust_satir.addWidget(QLabel("Kategori:"))
        ust_satir.addWidget(self.kategori_filtresi)
        ust_satir.addStretch()
        ust_satir.addWidget(ekle_butonu)
        ust_satir.addWidget(sil_butonu)

        self.tablo = QTableWidget()
        self.tablo.setColumnCount(3)
        self.tablo.setHorizontalHeaderLabels(["Urun Adi", "Kategori", "Stok"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tablo.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.tablo.setColumnWidth(2, 170)

        ana_duzen = QVBoxLayout()
        ana_duzen.addLayout(ust_satir)
        ana_duzen.addWidget(self.tablo)
        self.setLayout(ana_duzen)

        self.tabloyu_doldur()

    def tabloyu_doldur(self):
        arama = self.arama_kutusu.text()
        kategori = self.kategori_filtresi.currentText()
        urunler = urun_listele(arama_metni=arama, kategori=kategori)

        self.urunler = urunler
        self.tablo.setRowCount(len(urunler))
        for satir_no, urun in enumerate(urunler):
            self.tablo.setItem(satir_no, 0, QTableWidgetItem(urun["ad"]))
            self.tablo.setItem(satir_no, 1, QTableWidgetItem(urun["kategori"]))

            self.tablo.setCellWidget(satir_no, 2, self.stok_widget_olustur(urun))

    def sil_tiklandi(self):
        satir = self.tablo.currentRow()
        if not 0 <= satir < len(self.urunler):
            hata_goster(self, "Once bir urun secin.")
            return
        urun_pasif_yap(self.urunler[satir]["urun_id"])
        self.tabloyu_doldur()

    def ekle_tiklandi(self):
        d = QDialog(self)
        d.setWindowTitle("Yeni Urun")
        form = QFormLayout(d)
        sku, ad, imei = QLineEdit(), QLineEdit(), QLineEdit()
        imei.setMaxLength(15)
        kategori, marka, durum, model = QComboBox(), QComboBox(), QComboBox(), QComboBox()
        kategori.addItems(KATEGORILER)
        marka.addItems(MARKALAR)
        durum.addItems(URUN_DURUMLARI)
        model.addItem("(telefon degil)", None)
        for m in model_listele():
            model.addItem(m["ad"], m["model_id"])
        uyumlu = QListWidget()
        for m in model_listele():
            oge = QListWidgetItem(m["ad"], uyumlu)
            oge.setData(Qt.ItemDataRole.UserRole, m["model_id"])
            oge.setCheckState(Qt.CheckState.Unchecked)
        min_stok = QSpinBox(maximum=100000)
        maliyet = QDoubleSpinBox(maximum=1_000_000)
        kar = QDoubleSpinBox(maximum=9999)
        for etiket, w in [("SKU", sku), ("Ad", ad), ("Kategori", kategori), ("Marka", marka),
                          ("Durum", durum), ("Model", model), ("IMEI", imei), ("Uyumlu modeller", uyumlu),
                          ("Min. stok", min_stok), ("Maliyet", maliyet), ("Kar %", kar)]:
            form.addRow(etiket + ":", w)
        butonlar = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        butonlar.accepted.connect(d.accept)
        butonlar.rejected.connect(d.reject)
        form.addRow(butonlar)
        if not d.exec():
            return
        if not sku.text().strip() or not ad.text().strip():
            hata_goster(self, "SKU ve ad bos birakilamaz.")
        elif not urun_ekle(sku.text().strip(), ad.text().strip(), kategori.currentText(),
                           marka.currentText(), durum.currentText(), model.currentData(),
                           imei.text().strip() or None, min_stok.value(),
                           maliyet.value(), kar.value(),
                           [uyumlu.item(i).data(Qt.ItemDataRole.UserRole) for i in range(uyumlu.count())
                            if uyumlu.item(i).checkState() == Qt.CheckState.Checked]):
            hata_goster(self, "Bu SKU veya IMEI zaten kayitli.")
        self.tabloyu_doldur()

    def stok_widget_olustur(self, urun):
        azalt = QPushButton("-")
        artir = QPushButton("+")
        for buton in (azalt, artir):
            buton.setFixedWidth(28)

        kutu = QSpinBox()
        kutu.setRange(0, 1000000)
        kutu.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        kutu.setAlignment(Qt.AlignmentFlag.AlignCenter)
        kutu.setFixedWidth(56)
        kutu.setKeyboardTracking(False)  # yazarken degil, Enter/odak kaybinda kaydet
        kutu.setValue(urun["stok"])
        kutu.setProperty("min_stok", urun["min_stok"])
        self.stok_rengini_ayarla(kutu)

        azalt.clicked.connect(lambda: kutu.setValue(kutu.value() - 1))
        artir.clicked.connect(lambda: kutu.setValue(kutu.value() + 1))
        kutu.valueChanged.connect(lambda deger, u=urun, k=kutu: self.stok_degisti(u, k, deger))

        duzen = QHBoxLayout()
        duzen.setContentsMargins(2, 0, 2, 0)
        duzen.addWidget(kutu)
        duzen.addWidget(artir)
        duzen.addWidget(azalt)
        duzen.addStretch()

        kapsayici = QWidget()
        kapsayici.setLayout(duzen)
        return kapsayici

    def stok_degisti(self, urun, kutu, deger):
        urun_stok_ayarla(urun["urun_id"], deger)
        self.stok_rengini_ayarla(kutu)

    def stok_rengini_ayarla(self, kutu):
        kutu.setStyleSheet("background-color: red; color: white;" if kutu.value() < kutu.property('min_stok') else "")
