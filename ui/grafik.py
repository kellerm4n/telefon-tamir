"""Toplam gelir, gider ve kar/zarar icin basit sutun grafigi."""
from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import QWidget

from ui.tema import renk
from ui.yardimcilar import para_formatla


class SutunGrafik(QWidget):
    def __init__(self):
        super().__init__()
        self.veriler = []  # (etiket, tutar, tema renk adi)
        self.setMinimumHeight(240)

    def veri_ver(self, veriler):
        self.veriler = veriler
        self.update()

    def paintEvent(self, _):
        if not self.veriler:
            return
        c = QPainter(self)
        c.setRenderHint(QPainter.RenderHint.Antialiasing)
        c.setPen(QColor(renk("CIZGI")))
        c.setBrush(QColor(renk("YUZEY")))
        c.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)

        taban, ust = self.height() - 40, 44
        en_buyuk = max(abs(t) for _, t, _ in self.veriler) or 1
        bolum = self.width() / len(self.veriler)
        c.drawLine(20, taban, self.width() - 20, taban)
        for i, (etiket, tutar, ad) in enumerate(self.veriler):
            boy = abs(tutar) / en_buyuk * (taban - ust)  # zarar da yukari cizilir
            en = min(110, bolum * 0.5)
            x = i * bolum + (bolum - en) / 2
            c.setPen(Qt.PenStyle.NoPen)
            c.setBrush(QColor(renk(ad)))
            c.drawRect(QRectF(x, taban - boy, en, boy))
            c.setPen(QColor(renk("YAZI")))
            c.drawText(QRectF(i * bolum, taban - boy - 26, bolum, 22),
                       Qt.AlignmentFlag.AlignCenter, para_formatla(tutar))
            c.drawText(QRectF(i * bolum, taban + 8, bolum, 22),
                       Qt.AlignmentFlag.AlignCenter, etiket)
