from core.veritabani import Veritabani


class MusteriServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def listele(self):
        # SELECT ..., dbo.fn_musteri_borc(musteri_id) AS kalan_borc FROM musteriler.
        raise NotImplementedError

    def ekle(self, ad_soyad, telefon=None, eposta=None, fiyat=0.0):
        # musteriler INSERT, onayla, True.
        raise NotImplementedError

    def guncelle(self, musteri_id, ad_soyad, telefon, eposta, fiyat):
        # UPDATE ... WHERE musteri_id = ?; etkilenen satir 1 ise True.
        raise NotImplementedError
