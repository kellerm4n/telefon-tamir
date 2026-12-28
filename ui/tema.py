"""Sadece gorunum. Is mantigina dokunmaz."""
import os
import tempfile

from PyQt6 import sip
from PyQt6.QtCore import QDate, QLocale, QSize, QEvent, QObject, QPointF, QRectF, QSettings, Qt
from PyQt6.QtGui import QColor, QTextCharFormat, QGuiApplication, QIcon, QPainter, QPalette, QPen, QPixmap
from PyQt6.QtWidgets import (QAbstractItemView, QCalendarWidget, QComboBox, QDateEdit, QStyle, QStyleOptionViewItem, QLabel, QPushButton,
                             QStyledItemDelegate, QTableWidget)

TEMALAR = {
    "acik": dict(
        SEC="#EDF1F5", SEC_USTU="#E2E8F0", SEC_KENAR="#CBD5E1", SEC_AKTIF="#1E293B",
        VURGU="#163A5F", VURGU_USTU="#102B47", VURGU_YAZI="#FFFFFF",
        ZEMIN="#F4F6F9", YUZEY="#FFFFFF", YAZI="#0F172A", CIZGI="#E2E8F0",
        SOLUK="#526071", SEKME="#526071", SEKME_USTU="#E6ECF2", KENARLIK="#CBD5E1",
        DUGME_USTU="#F1F5F9", DUGME_BASILI="#E2E8F0", ALTERNATIF="#F8FAFC", IZGARA="#EBF0F5",
        BASLIK="#E6ECF2", BASLIK_YAZI="#243447", MENU_YAZI="#334155", MENU_USTU="#EDF1F5",
        SECILI="#EBF1F8", IPUCU="#7B8A9C", PASIF="#94A3B8",
        TEHLIKE="#B42318", TEHLIKE_KENAR="#E5B4B0", TEHLIKE_ZEMIN="#FDF1F0",
        olumlu="#0E6F4E", uyari="#9A5B06", olumsuz="#B42318",
        dusuk_zemin="#FDECEC", dusuk_yazi="#8A1C13", stok_zemin="#B42318",
        olumlu_zemin="#E6F4EE", uyari_zemin="#FBF0DE", olumsuz_zemin="#FDECEC"),
    "koyu": dict(
        SEC="#1C2430", SEC_USTU="#242E3D", SEC_KENAR="#334155", SEC_AKTIF="#5B9BD5",
        VURGU="#5B9BD5", VURGU_USTU="#7CB0E0", VURGU_YAZI="#08121E",
        ZEMIN="#0D1117", YUZEY="#151B23", YAZI="#E6ECF2", CIZGI="#242E3D",
        SOLUK="#8FA0B2", SEKME="#8FA0B2", SEKME_USTU="#1E2733", KENARLIK="#334155",
        DUGME_USTU="#1C2530", DUGME_BASILI="#263242", ALTERNATIF="#181F28", IZGARA="#212B38",
        BASLIK="#1D2633", BASLIK_YAZI="#C2CFDC", MENU_YAZI="#C2CFDC", MENU_USTU="#1D2633",
        SECILI="#1A2C42", IPUCU="#6B7C8F", PASIF="#4A5868",
        TEHLIKE="#F28B82", TEHLIKE_KENAR="#6B3532", TEHLIKE_ZEMIN="#361E1D",
        olumlu="#5BC496", uyari="#E8B05C", olumsuz="#F28B82",
        dusuk_zemin="#3B1E1D", dusuk_yazi="#F7BAB5", stok_zemin="#9E2A22",
        olumlu_zemin="#143125", uyari_zemin="#382A14", olumsuz_zemin="#3B1E1D"),
}
_aktif = "acik"


def renk(ad):
    """Aktif temadaki rengin kodu."""
    return TEMALAR[_aktif][ad]


def koyu_mu():
    return _aktif == "koyu"


# Yan menu iki temada da koyu kalir.
KENAR = dict(zemin="#0F2137", cizgi="#1E3654", yazi="#F1F5F9", soluk="#8DA2B9",
             menu="#C7D5E4", ustu="#17304E", secili="#1E4B7A", secili_yazi="#FFFFFF",
             vurgu="#68A4DF")


def _oklar(renk_kodu):
    """QSS icin ok resimleri (ayri dosya tasimaya gerek kalmaz)."""
    yollar = {}
    for ad, n in (("asagi", (3, 5, 8, 11, 13, 5)), ("yukari", (3, 11, 8, 5, 13, 11)),
                  ("sol", (10, 3, 5, 8, 10, 13)), ("sag", (6, 3, 11, 8, 6, 13))):
        resim = QPixmap(32, 32)
        resim.fill(Qt.GlobalColor.transparent)
        c = QPainter(resim)
        c.setRenderHint(QPainter.RenderHint.Antialiasing)
        c.scale(2, 2)
        c.setPen(QPen(QColor(renk_kodu), 1.8))
        c.drawPolyline([QPointF(n[i], n[i + 1]) for i in (0, 2, 4)])
        c.end()
        yol = os.path.join(tempfile.gettempdir(), f"tt_{ad}_{renk_kodu[1:]}.png")
        resim.save(yol)
        yollar[ad] = yol.replace("\\", "/")
    return yollar


def qss_uret(r):
    k = KENAR
    ok = _oklar(r["SOLUK"])
    return f"""
QTabWidget::pane {{ border: none; }}

QPushButton {{ background: {r["YUZEY"]}; color: {r["YAZI"]}; border: 1px solid {r["KENARLIK"]};
    border-radius: 6px; padding: 7px 16px; min-height: 20px; font-weight: 600; }}
QPushButton:hover {{ border-color: {r["VURGU"]}; background: {r["DUGME_USTU"]}; }}
QPushButton:pressed {{ background: {r["DUGME_BASILI"]}; }}
QPushButton:focus {{ border: 2px solid {r["VURGU"]}; }}
QPushButton:default, QPushButton[tur="ana"] {{ background: {r["VURGU"]};
    color: {r["VURGU_YAZI"]}; border-color: {r["VURGU"]}; }}
QPushButton:default:hover, QPushButton[tur="ana"]:hover {{ background: {r["VURGU_USTU"]}; }}
QPushButton[tur="tehlike"] {{ color: {r["TEHLIKE"]}; border-color: {r["TEHLIKE_KENAR"]}; }}
QPushButton[tur="tehlike"]:hover {{ background: {r["TEHLIKE_ZEMIN"]}; border-color: {r["TEHLIKE"]}; }}

QLineEdit {{ background: {r["YUZEY"]}; border: 1px solid {r["KENARLIK"]};
    border-radius: 6px; padding: 6px 10px; }}
QLineEdit:focus {{ border: 2px solid {r["VURGU"]}; }}
QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {{ min-height: 34px; }}

QTableWidget {{ background: {r["YUZEY"]}; alternate-background-color: {r["ALTERNATIF"]};
    border: 1px solid {r["CIZGI"]}; border-radius: 8px; padding: 0;
    selection-background-color: {r["SECILI"]}; selection-color: {r["YAZI"]}; }}
QTableWidget::item {{ border-bottom: 1px solid {r["IZGARA"]}; padding: 0 6px; }}
QTableWidget::item:selected {{ background: {r["SECILI"]}; color: {r["YAZI"]}; }}
QHeaderView::section {{ background: {r["ALTERNATIF"]}; color: {r["SOLUK"]}; border: none;
    border-bottom: 1px solid {r["KENARLIK"]}; padding: 10px 10px; font-weight: 600;
    font-size: 9pt; }}
QTableWidget QSpinBox {{ min-height: 26px; border-radius: 4px; padding: 0 4px; font-weight: 700; }}
QTableWidget QPushButton {{ padding: 0; min-height: 26px; border-radius: 4px; }}

QFrame#kenar {{ background: {k["zemin"]}; border-right: 1px solid {k["cizgi"]}; }}
QFrame#kenar QLabel {{ color: {k["soluk"]}; background: transparent; }}
QFrame#kenar QLabel#marka {{ color: {k["yazi"]}; font-size: 13pt; font-weight: 700; letter-spacing: -0.2px; }}
QListWidget#menu {{ background: transparent; border: none; outline: 0; }}
QListWidget#menu::item {{ padding: 0 12px; margin: 2px 0; border-radius: 6px; color: {k["menu"]}; }}
QListWidget#menu::item:hover {{ background: {k["ustu"]}; color: {k["yazi"]}; }}
QListWidget#menu::item:selected {{ background: {k["secili"]}; color: {k["secili_yazi"]}; font-weight: 700; }}
QFrame#kenar QPushButton {{ background: transparent; color: {k["menu"]}; border: 1px solid {k["cizgi"]}; border-radius: 6px; }}
QFrame#kenar QPushButton:hover {{ background: {k["ustu"]}; color: {k["yazi"]}; }}
QFrame#kenar QPushButton:focus {{ border-color: {k["vurgu"]}; }}

QLabel#baslik {{ font-size: 19pt; font-weight: 700; letter-spacing: -0.3px; }}
QLabel#bolum {{ font-size: 11pt; font-weight: 700; }}
QLabel#soluk, QLabel#kartAd, QLabel#alanAd {{ color: {r["SOLUK"]}; font-size: 9.5pt; }}
QFrame#kart {{ background: {r["YUZEY"]}; border: 1px solid {r["CIZGI"]}; border-radius: 8px; }}
QFrame#kart QLabel {{ background: transparent; }}
QLabel#kartDeger {{ font-size: 19pt; font-weight: 700; }}
QLabel#bosMesaj {{ color: {r["SOLUK"]}; background: transparent; }}
QLabel#toplam {{ font-size: 15pt; font-weight: 700; }}
QPushButton#pencereDugme, QPushButton#kapatDugme {{ background: transparent; color: {r["SOLUK"]};
    border: none; border-radius: 0; padding: 0; min-height: 0; font-size: 12pt; font-weight: 400; }}
QPushButton#pencereDugme:hover {{ background: {r["SEKME_USTU"]}; color: {r["YAZI"]}; }}
QPushButton#kapatDugme:hover {{ background: #C42B1C; color: white; }}

QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {{ background: {r["YUZEY"]}; border: 1px solid {r["KENARLIK"]};
    border-radius: 12px; padding: 0 30px 0 10px; }}
QComboBox {{ combobox-popup: 0; }}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {{ border: 2px solid {r["VURGU"]}; }}
QComboBox:disabled, QDateEdit:disabled {{ color: {r["PASIF"]}; background: {r["ZEMIN"]}; }}
QComboBox::drop-down, QDateEdit::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
    width: 28px; border: none; }}
QComboBox::down-arrow, QDateEdit::down-arrow {{ image: url({ok["asagi"]}); width: 12px; height: 12px; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border; subcontrol-position: top right;
    width: 26px; border: none; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border; subcontrol-position: bottom right;
    width: 26px; border: none; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url({ok["yukari"]}); width: 10px; height: 10px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url({ok["asagi"]}); width: 10px; height: 10px; }}
QTableWidget QSpinBox {{ padding: 0 4px; font-weight: 700; border-radius: 4px; }}
QSpinBox[durum="uyari"] {{ color: {r["uyari"]}; }}
QSpinBox[durum="olumsuz"] {{ color: {r["olumsuz"]}; }}

QComboBox QAbstractItemView, QListWidget {{ background: {r["YUZEY"]}; border: 1px solid {r["KENARLIK"]};
    border-radius: 6px; padding: 4px; outline: 0;
    selection-background-color: {r["SECILI"]}; selection-color: {r["YAZI"]}; }}
QListWidget#uyumlu::item {{ min-height: 28px; }}
QComboBox:hover, QDateEdit:hover {{ border-color: {r["VURGU"]}; }}
QComboBox:on {{ border: 2px solid {r["VURGU"]}; }}
QComboBox QAbstractItemView {{ border: 2px solid {r["VURGU"]}; border-radius: 0; padding: 6px; }}
QComboBox QAbstractItemView::item {{ min-height: 38px; padding: 0 12px; border-radius: 6px;
    border-bottom: 1px solid {r["CIZGI"]}; color: {r["YAZI"]}; }}
QComboBox QAbstractItemView::item:hover, QComboBox QAbstractItemView::item:selected {{
    background: {r["VURGU"]}; color: {r["VURGU_YAZI"]}; }}
QCheckBox {{ spacing: 8px; }}
QScrollBar:vertical {{ background: transparent; width: 10px; }}
QScrollBar::handle:vertical {{ background: {r["KENARLIK"]}; border-radius: 4px; min-height: 32px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}

QFrame#pencere {{ background: {r["YUZEY"]}; border: 1px solid {r["KENARLIK"]}; border-radius: 8px; }}
QLabel#pencereBaslik {{ font-size: 14pt; font-weight: 700; }}

QCalendarWidget QWidget#qt_calendar_navigationbar {{ background: {r["YUZEY"]};
    border-bottom: 1px solid {r["CIZGI"]}; min-height: 44px; }}
QCalendarWidget QToolButton {{ background: transparent; color: {r["YAZI"]}; border: none;
    border-radius: 6px; padding: 6px 10px; font-weight: 700; }}
QCalendarWidget QToolButton:hover {{ background: {r["SECILI"]}; }}
QCalendarWidget QToolButton::menu-indicator {{ image: none; }}
QCalendarWidget QToolButton#qt_calendar_prevmonth {{ qproperty-icon: url({ok["sol"]}); }}
QCalendarWidget QToolButton#qt_calendar_nextmonth {{ qproperty-icon: url({ok["sag"]}); }}
QCalendarWidget QAbstractItemView {{ background: {r["YUZEY"]}; color: {r["YAZI"]}; border: none; outline: 0;
    selection-background-color: {r["VURGU"]}; selection-color: {r["VURGU_YAZI"]}; }}
QCalendarWidget QAbstractItemView:disabled {{ color: {r["PASIF"]}; }}
/* secim kutulari ve acilir listeler: sicak kagit tonlari */
QComboBox, QDateEdit {{ background: {r["SEC"]}; border: 1px solid {r["SEC_KENAR"]}; border-radius: 6px;
    padding: 0 30px 0 12px; font-weight: 600; }}
QComboBox:hover, QDateEdit:hover {{ background: {r["SEC_USTU"]}; border-color: {r["SOLUK"]}; }}
QComboBox:focus, QDateEdit:focus, QComboBox:on {{ border: 1px solid {r["VURGU"]}; }}
QComboBox QAbstractItemView {{ background: {r["YUZEY"]}; border: 1px solid {r["SEC_KENAR"]}; border-radius: 6px; padding: 4px; }}
QComboBoxPrivateContainer {{ background: transparent; border: none; }}
QComboBox QAbstractItemView::item {{ min-height: 34px; padding: 0 10px; border: none; border-radius: 4px;
    color: {r["YAZI"]}; }}
QComboBox QAbstractItemView::item:hover, QComboBox QAbstractItemView::item:selected {{
    background: {r["VURGU"]}; color: {r["VURGU_YAZI"]}; }}
QMenu {{ background: {r["YUZEY"]}; border: 1px solid {r["KENARLIK"]}; padding: 4px; }}
QMenu::item {{ padding: 6px 18px; }}
QMenu::item:selected {{ background: {r["SECILI"]}; }}
"""


# 24x24 izgarada cizgi simgeler: ("d", dikdortgen), ("e", elips), ("c", cizgi noktalari)
_SIMGELER = [
    [("d", 3, 3, 8, 8), ("d", 13, 3, 8, 8), ("d", 3, 13, 8, 8), ("d", 13, 13, 8, 8)],         # genel bakis
    [("d", 4, 7, 16, 13), ("c", 4, 7, 7, 3, 17, 3, 20, 7), ("c", 10, 11, 14, 11)],        # urunler
    [("c", 3, 4, 6, 4, 8, 15, 18, 15, 21, 7, 7, 7), ("e", 8, 18, 3, 3), ("e", 16, 18, 3, 3)],  # satis
    [("c", 12, 3, 12, 14), ("c", 7, 9, 12, 14, 17, 9), ("c", 4, 16, 4, 21, 20, 21, 20, 16)],   # alim
    [("c", 12, 3, 21, 8, 12, 13, 3, 8, 12, 3), ("c", 3, 12, 12, 17, 21, 12), ("c", 3, 16, 12, 21, 21, 16)],
    [("c", 15, 3, 11, 5, 11, 10, 3, 18, 6, 21, 14, 13, 19, 13, 21, 9, 18, 10, 14, 6, 15, 3)],  # tamir
    [("e", 8, 3, 8, 8), ("c", 4, 21, 4, 17, 8, 14, 16, 14, 20, 17, 20, 21)],               # musteriler
    [("c", 4, 3, 4, 21, 21, 21), ("c", 9, 17, 9, 12), ("c", 14, 17, 14, 7), ("c", 19, 17, 19, 10)],
    [("d", 3, 6, 18, 13), ("c", 3, 10, 21, 10), ("c", 7, 15, 11, 15)],                     # borclar
]


def _ciz(sekiller, renk_kodu):
    resim = QPixmap(40, 40)
    resim.setDevicePixelRatio(2)
    resim.fill(Qt.GlobalColor.transparent)
    c = QPainter(resim)
    c.setRenderHint(QPainter.RenderHint.Antialiasing)
    c.scale(20 / 24, 20 / 24)
    kalem = QPen(QColor(renk_kodu), 1.8)
    kalem.setCapStyle(Qt.PenCapStyle.RoundCap)
    kalem.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    c.setPen(kalem)
    for tur, *n in sekiller:
        if tur == "d":
            c.drawRoundedRect(QRectF(*n), 2, 2)
        elif tur == "e":
            c.drawEllipse(QRectF(*n))
        else:
            c.drawPolyline([QPointF(x, y) for x, y in zip(n[::2], n[1::2])])
    c.end()
    return resim


def menu_simgesi(sira):
    simge = QIcon(_ciz(_SIMGELER[sira], KENAR["menu"]))
    simge.addPixmap(_ciz(_SIMGELER[sira], KENAR["secili_yazi"]), QIcon.Mode.Selected)
    return simge


class YuvarlakListe(QObject):
    """Acilir listenin penceresini saydam yapar; boylece koseler yuvarlak gorunur."""
    def eventFilter(self, nesne, olay):
        if olay.type() == QEvent.Type.Polish and isinstance(nesne, QComboBox):
            kutu = nesne.view().window()
            kutu.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint
                                | Qt.WindowType.NoDropShadowWindowHint)
            kutu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        return False


def tema_uygula(app):
    """Kayitli secim varsa onu, yoksa isletim sisteminin temasini uygular."""
    app.setStyle("Fusion")
    app.installEventFilter(YuvarlakListe(app))
    font = app.font()  # isletim sisteminin fontu
    font.setPointSize(10)
    app.setFont(font)
    secim = _ayarlar().value("tema")
    if secim not in TEMALAR:
        sistem = getattr(app.styleHints(), "colorScheme", None)  # Qt 6.5+
        secim = "koyu" if sistem and sistem() == Qt.ColorScheme.Dark else "acik"
    _boya(app, secim)


def tema_degistir():
    """Acik/koyu arasinda gecer ve secimi hatirlar."""
    _boya(QGuiApplication.instance(), "acik" if koyu_mu() else "koyu")
    _ayarlar().setValue("tema", _aktif)


def _ayarlar():
    return QSettings("IsikIletisim", "Arayuz")


def _boya(app, ad):
    global _aktif
    _aktif = ad
    r = TEMALAR[ad]
    ipuclari = app.styleHints()
    if hasattr(ipuclari, "setColorScheme"):  # Qt 6.8+: pencere basligi da uyar
        ipuclari.setColorScheme(Qt.ColorScheme.Dark if koyu_mu() else Qt.ColorScheme.Light)
    p = QPalette()
    R = QPalette.ColorRole
    for rol, anahtar in ((R.Window, "ZEMIN"), (R.WindowText, "YAZI"), (R.Base, "YUZEY"),
                         (R.AlternateBase, "ALTERNATIF"), (R.Text, "YAZI"), (R.Button, "YUZEY"),
                         (R.ButtonText, "YAZI"), (R.Highlight, "VURGU"),
                         (R.HighlightedText, "VURGU_YAZI"), (R.PlaceholderText, "IPUCU"),
                         (R.ToolTipBase, "YUZEY"), (R.ToolTipText, "YAZI")):
        p.setColor(rol, QColor(r[anahtar]))
    for rol in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, rol, QColor(r["PASIF"]))
    app.setPalette(p)
    app.setStyleSheet(qss_uret(r))
    for w in app.allWidgets():
        if isinstance(w, QCalendarWidget):
            takvim_boya(w)


def telefon_logosu(boyut=64):
    """Isik Iletisim kurumsal amblemi: lacivert zemin uzerinde minimalist telefon ve isik isareti."""
    resim = QPixmap(boyut * 2, boyut * 2)  # yuksek cozunurluklu ekranlar icin
    resim.setDevicePixelRatio(2)
    resim.fill(Qt.GlobalColor.transparent)
    c = QPainter(resim)
    c.setRenderHint(QPainter.RenderHint.Antialiasing)
    c.scale(boyut / 32, boyut / 32)
    c.setPen(Qt.PenStyle.NoPen)
    c.setBrush(QColor("#1E4B7A"))
    c.drawRoundedRect(QRectF(0, 0, 32, 32), 6, 6)
    c.setPen(QPen(QColor("#FFFFFF"), 1.8))
    c.setBrush(Qt.BrushStyle.NoBrush)
    c.drawRoundedRect(QRectF(10, 5.5, 12, 21), 2.5, 2.5)
    c.drawLine(QPointF(14, 22.5), QPointF(18, 22.5))
    c.setPen(Qt.PenStyle.NoPen)
    c.setBrush(QColor("#8FC1F0"))
    c.drawEllipse(QRectF(14.3, 10.5, 3.4, 3.4))
    c.end()
    return resim


def logo_simgesi():
    return QIcon(telefon_logosu(64))


def takvim_boya(takvim):
    baslik, gun = QTextCharFormat(), QTextCharFormat()
    baslik.setForeground(QColor(renk("SOLUK")))
    baslik.setBackground(QColor(renk("YUZEY")))
    takvim.setHeaderTextFormat(baslik)
    gun.setForeground(QColor(renk("YAZI")))
    for g in Qt.DayOfWeek:
        hafta_sonu = g in (Qt.DayOfWeek.Saturday, Qt.DayOfWeek.Sunday)
        takvim.setWeekdayTextFormat(g, baslik if hafta_sonu else gun)


def takvim_hazirla(kutu):
    """Tarih kutusunun acilan takvimini Turkce ve sade yapar."""
    turkce = QLocale(QLocale.Language.Turkish)
    kutu.setLocale(turkce)
    kutu.setDisplayFormat("d MMMM yyyy")
    takvim = kutu.calendarWidget()
    takvim.setLocale(turkce)
    takvim.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
    takvim.setGridVisible(False)
    takvim.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
    takvim.setMinimumSize(320, 280)
    takvim_boya(takvim)


SEVIYE = Qt.ItemDataRole.UserRole + 1  # "olumlu" / "uyari" / "olumsuz" / "notr"


def stok_seviyesi(stok, min_stok):
    if stok <= 0:
        return "olumsuz"
    return "uyari" if stok < min_stok else "olumlu"


class Rozet(QStyledItemDelegate):
    """Hucre yazisini seviyesine gore sade muhasebe damgasi/etiketi olarak cizer."""
    def paint(self, c, secenek, indeks):
        s = QStyleOptionViewItem(secenek)
        self.initStyleOption(s, indeks)
        metin, s.text = s.text, ""
        s.widget.style().drawControl(QStyle.ControlElement.CE_ItemViewItem, s, c, s.widget)
        seviye = indeks.data(SEVIYE)
        if not seviye:
            return
        zemin_anahtar = {"olumlu": "olumlu_zemin", "uyari": "uyari_zemin",
                         "olumsuz": "olumsuz_zemin", "bilgi": "SECILI", "notr": "SEC"}
        yazi_anahtar = {"olumlu": "olumlu", "uyari": "uyari",
                        "olumsuz": "olumsuz", "bilgi": "VURGU", "notr": "SOLUK"}
        c.save()
        c.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = s.font
        font.setPointSize(9)
        font.setBold(True)
        c.setFont(font)
        en = max(68, c.fontMetrics().horizontalAdvance(metin) + 20)
        alan = QRectF(s.rect.x() + 8, s.rect.center().y() - 11, en, 22)
        c.setBrush(QColor(renk(zemin_anahtar.get(seviye, "SEC"))))
        c.setPen(QPen(QColor(renk(yazi_anahtar.get(seviye, "SOLUK"))), 0.8))
        c.drawRoundedRect(alan, 4, 4)
        c.setPen(QColor(renk(yazi_anahtar.get(seviye, "SOLUK"))))
        c.drawText(alan, Qt.AlignmentFlag.AlignCenter, metin)
        c.restore()


class KodHizala(QStyledItemDelegate):
    """SKU, IMEI, Fatura No gibi kod sutunlarinda sabit genislikli yazi kullanir."""
    def initStyleOption(self, secenek, indeks):
        super().initStyleOption(secenek, indeks)
        secenek.font.setFamily("Consolas")
        secenek.font.setPointSize(9)


class SagaHizala(QStyledItemDelegate):
    def initStyleOption(self, secenek, indeks):
        super().initStyleOption(secenek, indeks)
        secenek.displayAlignment = (Qt.AlignmentFlag.AlignRight
                                    | Qt.AlignmentFlag.AlignVCenter)


class BosTabloMesaji(QObject):
    """Tabloda satir yoksa ortada kisa bir mesaj gosterir."""
    def __init__(self, tablo):
        super().__init__(tablo)
        self.tablo = tablo
        self.etiket = QLabel("Gösterilecek kayıt yok", tablo.viewport())
        self.etiket.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.etiket.setObjectName("bosMesaj")
        self.etiket.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        tablo.viewport().installEventFilter(self)
        for sinyal in (tablo.model().rowsInserted, tablo.model().rowsRemoved,
                       tablo.model().modelReset):
            sinyal.connect(self.guncelle)
        self.guncelle()

    def guncelle(self, *_):
        if sip.isdeleted(self.tablo):  # program kapanirken
            return
        self.etiket.resize(self.tablo.viewport().size())
        self.etiket.setVisible(self.tablo.rowCount() == 0)

    def eventFilter(self, nesne, olay):
        if olay.type() == QEvent.Type.Resize:
            self.guncelle()
        return False


SAYI_BASLIKLARI = {"Fiyat", "Kalan Borç", "Toplam", "Ödenen", "Kalan",
                   "Tutar", "Adet", "Birim Fiyat", "Ara Toplam", "Kâr / Zarar", "Kâr %",
                   "Toplam Gelir", "Toplam Gider", "Toplam Kâr / Zarar", "Kâr / Zarar %",
                   "Kritik Eşik"}
KOD_BASLIKLARI = {"Fatura No", "IMEI", "SKU"}


def pencereyi_susle(pencere):
    """Tablolar ve buton vurgulari icin; pencere olustuktan sonra cagrilir."""
    for t in pencere.findChildren(QTableWidget):
        t.setAlternatingRowColors(True)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.verticalHeader().setVisible(False)
        t.verticalHeader().setDefaultSectionSize(40)
        t.setShowGrid(False)
        BosTabloMesaji(t)
        for sutun in range(t.columnCount()):
            baslik = t.horizontalHeaderItem(sutun)
            if not baslik:
                continue
            metin = baslik.text()
            sayi = metin in SAYI_BASLIKLARI
            yon = Qt.AlignmentFlag.AlignRight if sayi else Qt.AlignmentFlag.AlignLeft
            baslik.setTextAlignment(yon | Qt.AlignmentFlag.AlignVCenter)
            if sayi:
                t.setItemDelegateForColumn(sutun, SagaHizala(t))
            elif metin in KOD_BASLIKLARI:
                t.setItemDelegateForColumn(sutun, KodHizala(t))
    for kutu in pencere.findChildren(QDateEdit):
        if kutu.calendarPopup():
            takvim_hazirla(kutu)
    ana = {"Ekle", "Sepete Ekle", "Satışı Tamamla", "Kaydet", "Kabul Et", "Ödeme Ekle", "Göster"}
    for b in pencere.findChildren(QPushButton):
        tur = "ana" if b.text() in ana else "tehlike" if b.text() == "Sil" else None
        if tur:
            b.setProperty("tur", tur)
            b.style().unpolish(b)
            b.style().polish(b)
