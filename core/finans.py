from core.veritabani import Veritabani


class FinansServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def ozet(self, baslangic_tarihi, bitis_tarihi):
        # QDate.toPyDate(); bitis gunu dahil (< bitis + 1 gun).
        # gelir: SATIS+TAMIR satir toplami, gider: ALIS toplami, borc: SUM(dbo.fn_musteri_borc(musteri_id)) FROM musteriler.
        raise NotImplementedError

    def acik_fatura_listele(self):
        # toplam: dbo.fn_fatura_toplam, kalan: dbo.fn_fatura_kalan. Kalani > 0 faturalar: fatura_id, fatura_no, taraf (COALESCE musteri/tedarikci adi),
        # toplam, odenen, kalan, vade_tarihi (UI QDate bekliyor, cevir).
        raise NotImplementedError

    def odeme_ekle(self, fatura_id, tutar, odeme_yontemi):
        # tutar > 0 ve <= kalan kontrolu; odeme_yontemleri'nden id bul; odemeler INSERT.
        raise NotImplementedError

    def odeme_yontemi_listele(self):
        # SELECT ad FROM odeme_yontemleri ORDER BY odeme_yontem_id
        # Doner: list[str]  ->  [s["ad"] for s in satirlar]
        raise NotImplementedError
