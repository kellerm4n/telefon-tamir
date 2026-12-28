from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame
)
from core.tamir import TamirServisi
from core.urun import UrunServisi
from core.finans import FinansServisi
from ui.tema import Rozet, SEVIYE, renk
from ui.yardimcilar import para_formatla, kart


class GenelBakisEkrani(QWidget):
    """Dukkanin gunluk ozetini ve hizli aksiyonlarini gosteren acilis ekrani."""

    def __init__(self, db, sayfa_sec=None):
        super().__init__()
        self.db = db
        self.sayfa_sec = sayfa_sec
        self.tamir_servisi = TamirServisi(db)
        self.urun_servisi = UrunServisi(db)
        self.finans_servisi = FinansServisi(db)

        baslik_satiri = QHBoxLayout()
        baslik_kutu = QVBoxLayout()
        baslik_kutu.setSpacing(2)
        baslik_kutu.addWidget(QLabel("Genel Bakış", objectName="baslik"))
        self.alt_baslik = QLabel("Işık İletişim — anlık servis, stok ve tahsilat özeti", objectName="soluk")
        baslik_kutu.addWidget(self.alt_baslik)
        baslik_satiri.addLayout(baslik_kutu)
        baslik_satiri.addStretch()

        for yazi, sekme_indeks, tur in (
            ("+ Yeni Satış", 2, "ana"),
            ("+ Tamir Kabul", 5, None),
            ("Ürünler", 1, None),
            ("Tahsilat / Borç", 8, None),
        ):
            b = QPushButton(yazi)
            if tur:
                b.setProperty("tur", tur)
            b.clicked.connect(lambda _, i=sekme_indeks: self.git(i))
            baslik_satiri.addWidget(b)

        kart_satiri = QHBoxLayout()
        kart_satiri.setSpacing(12)
        self.metrikler = []
        for ad in ("Açık Tamirler", "Teslime Hazır", "Kritik / Tükendi", "Açık Alacak", "Açık Borç"):
            cerceve = QFrame(objectName="kart")
            ic = QVBoxLayout(cerceve)
            ic.setContentsMargins(16, 12, 16, 12)
            ic.setSpacing(4)
            ic.addWidget(QLabel(ad, objectName="kartAd"))
            deger = QLabel("0", objectName="kartDeger")
            ic.addWidget(deger)
            self.metrikler.append(deger)
            kart_satiri.addWidget(cerceve)

        # Sol: Acik tamirler + Kritik stok
        sol_sutun = QVBoxLayout()
        sol_sutun.setSpacing(12)

        tamir_kart, tamir_ic = kart("Servisteki Cihazlar")
        self.tamir_tablo = QTableWidget(0, 4)
        self.tamir_tablo.setHorizontalHeaderLabels(["Müşteri", "Cihaz", "Arıza", "Durum"])
        self.tamir_tablo.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tamir_tablo.setItemDelegateForColumn(3, Rozet(self.tamir_tablo))
        self.tamir_tablo.setColumnWidth(3, 130)
        self.tamir_tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tamir_tablo.cellDoubleClicked.connect(lambda *_: self.git(5))
        tamir_ic.addWidget(self.tamir_tablo)
        sol_sutun.addWidget(tamir_kart, 3)

        stok_kart, stok_ic = kart("Stok Uyarıları")
        self.stok_tablo = QTableWidget(0, 4)
        self.stok_tablo.setHorizontalHeaderLabels(["SKU", "Ürün", "Stok", "Durum"])
        self.stok_tablo.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.stok_tablo.setItemDelegateForColumn(3, Rozet(self.stok_tablo))
        self.stok_tablo.setColumnWidth(0, 115)
        self.stok_tablo.setColumnWidth(2, 70)
        self.stok_tablo.setColumnWidth(3, 110)
        self.stok_tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.stok_tablo.cellDoubleClicked.connect(lambda *_: self.git(1))
        stok_ic.addWidget(self.stok_tablo)
        sol_sutun.addWidget(stok_kart, 2)

        # Sag: Vade ve acik faturalar
        sag_kart, sag_ic = kart("Açık Faturalar ve Vade Takibi")
        self.fatura_tablo = QTableWidget(0, 4)
        self.fatura_tablo.setHorizontalHeaderLabels(["Fatura No", "Taraf", "Kalan", "Vade"])
        self.fatura_tablo.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.fatura_tablo.setColumnWidth(0, 92)
        self.fatura_tablo.setColumnWidth(2, 112)
        self.fatura_tablo.setColumnWidth(3, 115)
        self.fatura_tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.fatura_tablo.cellDoubleClicked.connect(lambda *_: self.git(8))
        sag_ic.addWidget(self.fatura_tablo)

        alt_alan = QHBoxLayout()
        alt_alan.setSpacing(14)
        alt_alan.addLayout(sol_sutun, 1)
        alt_alan.addWidget(sag_kart, 1)

        ana = QVBoxLayout(self)
        ana.addLayout(baslik_satiri)
        ana.addLayout(kart_satiri)
        ana.addLayout(alt_alan, 1)

        self.tabloyu_doldur()

    def git(self, indeks):
        if self.sayfa_sec:
            self.sayfa_sec(indeks)

    def tabloyu_doldur(self):
        tamirler = self.tamir_servisi.listele()
        acik_tamirler = [t for t in tamirler if t["durum"] not in ("Teslim Edildi", "İptal")]
        hazir_sayisi = sum(1 for t in acik_tamirler if t["durum"] == "Hazır")

        urunler = self.urun_servisi.listele()
        uyarilar = [u for u in urunler if u["stok"] <= 0 or u["stok"] < u["min_stok"]]

        faturalar = self.finans_servisi.acik_fatura_listele()
        alacak = sum(f["kalan"] for f in faturalar if f["tur"] == "Alacak")
        borc = sum(f["kalan"] for f in faturalar if f["tur"] == "Borç")

        self.metrikler[0].setText(str(len(acik_tamirler)))
        self.metrikler[1].setText(str(hazir_sayisi))
        self.metrikler[1].setStyleSheet(f"color: {renk('olumlu')};" if hazir_sayisi else "")
        self.metrikler[2].setText(str(len(uyarilar)))
        self.metrikler[2].setStyleSheet(f"color: {renk('uyari')};" if uyarilar else "")
        self.metrikler[3].setText(para_formatla(alacak))
        self.metrikler[3].setStyleSheet(f"color: {renk('olumlu')};" if alacak > 0 else "")
        self.metrikler[4].setText(para_formatla(borc))
        self.metrikler[4].setStyleSheet(f"color: {renk('olumsuz')};" if borc > 0 else "")

        seviyeler = {"Bekliyor": "bilgi", "Tamirde": "uyari", "Hazır": "olumlu"}
        self.tamir_tablo.setRowCount(len(acik_tamirler))
        for i, t in enumerate(acik_tamirler):
            self.tamir_tablo.setItem(i, 0, QTableWidgetItem(t["musteri"]))
            self.tamir_tablo.setItem(i, 1, QTableWidgetItem(t["cihaz"]))
            self.tamir_tablo.setItem(i, 2, QTableWidgetItem(t["ariza"]))
            h = QTableWidgetItem(t["durum"])
            h.setData(SEVIYE, seviyeler.get(t["durum"], "notr"))
            self.tamir_tablo.setItem(i, 3, h)

        self.stok_tablo.setRowCount(len(uyarilar))
        for i, u in enumerate(uyarilar):
            durum_metin = "Tükendi" if u["stok"] <= 0 else "Kritik"
            seviye = "olumsuz" if u["stok"] <= 0 else "uyari"
            self.stok_tablo.setItem(i, 0, QTableWidgetItem(u["sku"]))
            self.stok_tablo.setItem(i, 1, QTableWidgetItem(u["ad"]))
            self.stok_tablo.setItem(i, 2, QTableWidgetItem(str(u["stok"])))
            h = QTableWidgetItem(durum_metin)
            h.setData(SEVIYE, seviye)
            self.stok_tablo.setItem(i, 3, h)

        from PyQt6.QtGui import QColor
        bugun = QDate.currentDate()
        self.fatura_tablo.setRowCount(len(faturalar))
        for i, f in enumerate(faturalar):
            self.fatura_tablo.setItem(i, 0, QTableWidgetItem(f["fatura_no"]))
            self.fatura_tablo.setItem(i, 1, QTableWidgetItem(f["taraf"]))
            kalan_h = QTableWidgetItem(para_formatla(f["kalan"]))
            kalan_h.setForeground(QColor(renk("olumlu" if f["tur"] == "Alacak" else "olumsuz")))
            self.fatura_tablo.setItem(i, 2, kalan_h)
            vade_hucre = QTableWidgetItem("—")
            if f["vade_tarihi"]:
                gun = f["vade_tarihi"].daysTo(bugun)
                if gun > 0:
                    vade_hucre.setText(f"{gun} gün gecikti")
                    vade_hucre.setForeground(QColor(renk("olumsuz")))
                else:
                    vade_hucre.setText(f["vade_tarihi"].toString("dd.MM.yyyy"))
            self.fatura_tablo.setItem(i, 3, vade_hucre)

    def tema_yenile(self):
        self.tabloyu_doldur()
