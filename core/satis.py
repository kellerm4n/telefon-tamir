from core.veritabani import Veritabani


class SatisServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def satisi_tamamla(self, musteri_id, satirlar, odeme_yontemi, odenen, vade_tarihi=None):
        # Tek transaction:
        # 1) her urun icin stok yeterli mi kontrol et.
        # 2) faturalar INSERT (tur SATIS, fatura_no SAT-0001 sirasi, vade QDate.toPyDate() ya da NULL).
        # 3) her satir: fatura_satirlari INSERT, sonra stok_hareketleri (SATIS, satir_id).
        # 4) odenen > 0 ise odemeler INSERT (CHECK tutar > 0).
        raise NotImplementedError
