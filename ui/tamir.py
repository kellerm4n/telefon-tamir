from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox,
    QPushButton, QDoubleSpinBox, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QSpinBox
)
from core.tamir import TamirServisi
from core.musteri import MusteriServisi
from core.urun import UrunServisi
from ui.yardimcilar import hata_goster, bilgi_goster, form_penceresi, kart, alan_izgarasi


class TamirEkrani(QWidget):
    def __init__(self, db):
        super().__init__()
        self.servis = TamirServisi(db)
        self.musteri_servisi = MusteriServisi(db)
        self.urun_servisi = UrunServisi(db)
        self.kayitlar = []

        # --- Yeni kabul formu ---
        self.musteri_kutusu = QComboBox()
        self.cihaz_kutusu = QComboBox()
        self.imei_kutusu = QLineEdit()
        self.ariza_kutusu = QLineEdit()
        self.ariza_kutusu.setMaxLength(500)
        self.imei_kutusu.setMaxLength(15)
        self.renk_kutusu = QLineEdit()
        self.ucret_kutusu = QDoubleSpinBox(maximum=1_000_000)
        self.listeleri_yenile()

        kabul_et_butonu = QPushButton("Kabul Et")
        kabul_et_butonu.clicked.connect(self.kabul_et_tiklandi)

        kabul_karti, kabul_ic = kart("Yeni tamir kabulü")
        kabul_ic.addLayout(alan_izgarasi([
            ("Müşteri", self.musteri_kutusu), ("Cihaz", self.cihaz_kutusu),
            ("IMEI", self.imei_kutusu), ("Arıza", self.ariza_kutusu),
            ("Renk", self.renk_kutusu), ("İşçilik", self.ucret_kutusu)], 3))
        kabul_satiri = QHBoxLayout()
        kabul_satiri.addStretch()
        kabul_satiri.addWidget(kabul_et_butonu)
        kabul_ic.addLayout(kabul_satiri)

        # --- Tamir listesi tablosu ---
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(5)
        self.tablo.setHorizontalHeaderLabels(["Müşteri", "Cihaz", "IMEI", "Arıza", "Durum"])
        self.tablo.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

        self.durum_kutusu = QComboBox()
        self.durum_kutusu.addItems(self.servis.durum_listele())
        durum_guncelle_butonu = QPushButton("Seçili Kaydın Durumunu Güncelle")
        durum_guncelle_butonu.clicked.connect(self.durum_guncelle_tiklandi)

        alt_satir = QHBoxLayout()
        alt_satir.addWidget(QLabel("Yeni Durum:"))
        alt_satir.addWidget(self.durum_kutusu)
        alt_satir.addWidget(durum_guncelle_butonu)
        parca_butonu = QPushButton("Parça Ekle")
        parca_butonu.clicked.connect(self.parca_ekle_tiklandi)
        alt_satir.addWidget(parca_butonu)
        cikar_butonu = QPushButton("Parça Çıkar")
        cikar_butonu.clicked.connect(self.parca_cikar_tiklandi)
        alt_satir.addWidget(cikar_butonu)
        alt_satir.addStretch()

        ana_duzen = QVBoxLayout()
        ana_duzen.addWidget(kabul_karti)
        ana_duzen.addWidget(QLabel("Tamir listesi", objectName="bolum"))
        ana_duzen.addWidget(self.tablo)
        ana_duzen.addLayout(alt_satir)
        self.setLayout(ana_duzen)

        self.tabloyu_doldur()

    def tabloyu_doldur(self):
        self.kayitlar = self.servis.listele()
        self.tablo.setRowCount(len(self.kayitlar))
        for satir_no, k in enumerate(self.kayitlar):
            self.tablo.setItem(satir_no, 0, QTableWidgetItem(k["musteri"]))
            self.tablo.setItem(satir_no, 1, QTableWidgetItem(k["cihaz"]))
            self.tablo.setItem(satir_no, 2, QTableWidgetItem(k["imei"] or ""))
            self.tablo.setItem(satir_no, 3, QTableWidgetItem(k["ariza"]))
            self.tablo.setItem(satir_no, 4, QTableWidgetItem(k["durum"]))

    def listeleri_yenile(self):
        secili_musteri = self.musteri_kutusu.currentData()
        secili_cihaz = self.cihaz_kutusu.currentData()
        self.musteri_kutusu.clear()
        for m in self.musteri_servisi.listele():
            self.musteri_kutusu.addItem(m["ad_soyad"], m["musteri_id"])
        self.cihaz_kutusu.clear()
        for m in self.urun_servisi.model_listele():
            self.cihaz_kutusu.addItem(m["ad"], m["model_id"])
        for kutu, secili in ((self.musteri_kutusu, secili_musteri), (self.cihaz_kutusu, secili_cihaz)):
            kutu.setCurrentIndex(max(kutu.findData(secili), 0))

    def kabul_et_tiklandi(self):
        ariza = self.ariza_kutusu.text().strip()
        if self.musteri_kutusu.currentData() is None or not ariza:
            hata_goster(self, "Müşteri ve Arıza alanları boş bırakılamaz.")
            return
        try:
            self.servis.kayit_ekle(self.musteri_kutusu.currentData(), self.cihaz_kutusu.currentData(),
                                   self.imei_kutusu.text().strip() or None,
                                   self.renk_kutusu.text().strip() or None,
                                   ariza, self.ucret_kutusu.value())
        except Exception as e:
            hata_goster(self, str(e))
            return
        bilgi_goster(self, "Tamir kaydı oluşturuldu.")
        self.imei_kutusu.clear()
        self.renk_kutusu.clear()
        self.ariza_kutusu.clear()
        self.ucret_kutusu.setValue(0)
        self.tabloyu_doldur()

    def durum_guncelle_tiklandi(self):
        secili = self.tablo.selectionModel().selectedRows()
        if not secili:
            hata_goster(self, "Lütfen bir tamir kaydı seçin.")
            return
        kayit = self.kayitlar[secili[0].row()]
        try:
            if not self.servis.durum_guncelle(kayit["tamir_id"], self.durum_kutusu.currentText()):
                hata_goster(self, "Durum güncellenemedi (kayıt kapanmış veya aynı durum seçili).")
        except Exception as e:
            hata_goster(self, str(e))
        self.tabloyu_doldur()

    def parca_cikar_tiklandi(self):
        satir = self.tablo.currentRow()
        if satir < 0:
            hata_goster(self, "Lütfen bir tamir kaydı seçin.")
            return
        tamir_id = self.kayitlar[satir]["tamir_id"]
        parca = QComboBox()
        for p in self.servis.parca_listele(tamir_id):
            parca.addItem(f"{p['ad']} ({p['miktar']} adet)", p["urun_id"])
        if parca.count() == 0:
            hata_goster(self, "Bu kayıtta parça yok.")
            return
        if not form_penceresi(self, "Parça Çıkar", [("Parça", parca)]):
            return
        try:
            if not self.servis.parca_cikar(tamir_id, parca.currentData()):
                hata_goster(self, "Parça çıkarılamadı (kayıt kapanmış olabilir).")
        except Exception as e:
            hata_goster(self, str(e))

    def parca_ekle_tiklandi(self):
        satir = self.tablo.currentRow()
        if satir < 0:
            hata_goster(self, "Lütfen bir tamir kaydı seçin.")
            return
        kayit = self.kayitlar[satir]
        if kayit["durum"] in ("Teslim Edildi", "İptal"):
            hata_goster(self, "Kapanmış kayda parça eklenemez.")
            return
        parcalar = self.urun_servisi.listele(kategori="Parça")
        parca = QComboBox()
        for u in parcalar:
            parca.addItem(f"{u['ad']} (stok: {u['stok']})", u["urun_id"])
        miktar = QSpinBox(minimum=1, maximum=1000)
        fiyat = QDoubleSpinBox(maximum=1_000_000, suffix=" TL")
        def fiyat_getir(i):
            if i >= 0:
                fiyat.setValue(parcalar[i]["satis_fiyati"])
        parca.currentIndexChanged.connect(fiyat_getir)
        fiyat_getir(parca.currentIndex())
        if not form_penceresi(self, "Parça Ekle",
                              [("Parça", parca), ("Miktar", miktar), ("Birim Fiyat", fiyat)]):
            return
        if parca.currentData() is None:
            hata_goster(self, "Önce parça ürünü ekleyin.")
            return
        try:
            eklendi = self.servis.parca_ekle(
                kayit["tamir_id"], parca.currentData(), miktar.value(), fiyat.value())
        except Exception as e:
            hata_goster(self, str(e))
            return
        if not eklendi:
            hata_goster(self, "Parça eklenemedi (stok yetersiz olabilir).")
        else:
            bilgi_goster(self, "Parça eklendi.")
