from core.veritabani import Veritabani


class AlimServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def tedarikci_listele(self):
        # tedarikciler: tedarikci_id, ad.
        raise NotImplementedError

    def tedarikci_ekle(self, ad, telefon=None, vergi_no=None):
        # tedarikciler INSERT, onayla, True.
        raise NotImplementedError

    def alim_kaydet(self, tedarikci_id, urun_id, miktar, birim_fiyat, odenen=0, odeme_yontemi=None, vade_tarihi=None):
        # Tek transaction: faturalar (ALIS, ALS-....) -> fatura_satirlari -> stok_hareketleri (ALIS).
        # odenen > 0 ise odemeler INSERT.
        # Karar ver: yeni maliyet icin urun_fiyatlari satiri eklenecek mi (kar_yuzdesi ayni kalir).
        raise NotImplementedError
