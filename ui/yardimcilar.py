from PyQt6.QtWidgets import (QMessageBox, QWidget, QCheckBox, QDateEdit, QHBoxLayout,
                             QDialog, QFormLayout, QDialogButtonBox)
from PyQt6.QtCore import QDate


def para_formatla(deger):
    try:
        deger = float(deger)
    except (ValueError, TypeError):
        deger = 0.0
    return f"{deger:,.2f} TL".replace(",", "X").replace(".", ",").replace("X", ".")


def hata_goster(parent, mesaj):
    QMessageBox.critical(parent, "Hata", mesaj)


def bilgi_goster(parent, mesaj):
    QMessageBox.information(parent, "Bilgi", mesaj)

class VadeKutusu(QWidget):
    """Isaretlenirse vade tarihi (QDate), isaretlenmezse None."""
    def __init__(self):
        super().__init__()
        self.secim = QCheckBox("Vadeli")
        self.tarih = QDateEdit(QDate.currentDate().addDays(30))
        self.tarih.setCalendarPopup(True)
        self.tarih.setEnabled(False)
        self.secim.toggled.connect(self.tarih.setEnabled)
        duzen = QHBoxLayout(self)
        duzen.setContentsMargins(0, 0, 0, 0)
        duzen.addWidget(self.secim)
        duzen.addWidget(self.tarih)

    def deger(self):
        return self.tarih.date() if self.secim.isChecked() else None


def form_penceresi(parent, baslik, alanlar):
    """alanlar: [(etiket, widget)]. Tamam denirse True."""
    d = QDialog(parent)
    d.setWindowTitle(baslik)
    form = QFormLayout(d)
    for etiket, w in alanlar:
        form.addRow(etiket + ":", w)
    b = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    b.accepted.connect(d.accept)
    b.rejected.connect(d.reject)
    form.addRow(b)
    return bool(d.exec())
