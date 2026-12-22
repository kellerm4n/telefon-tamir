from core.veritabani import Veritabani


class UrunServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def listele(self, arama_metni="", kategori="Tumu"):
        # aktif=1 urunler + kategoriler JOIN; ad LIKE filtresi; kategori "Tumu" degilse filtrele.
        # stok: SELECT icinde dbo.fn_stok(u.urun_id) AS stok.
        # satis_fiyati: dbo.fn_satis_fiyati(u.urun_id) AS satis_fiyati. float'a cevir.
        raise NotImplementedError

    def ekle(self, sku, ad, kategori, marka, urun_durumu, model_id, imei, min_stok, maliyet_fiyati, kar_yuzdesi, uyumlu_modeller=()):
        # 1) kategori, marka, durum adlarindan id bul (_id_bul).
        # 2) urunler INSERT (OUTPUT INSERTED.urun_id).
        # 3) urun_fiyatlari INSERT.
        # 4) her uyumlu model icin urun_uyumluluk INSERT.
        # Tekrar eden sku/imei: geri_al, False dondur.
        raise NotImplementedError

    def model_listele(self):
        # telefon_modelleri: model_id, ad (ORDER BY ad).
        raise NotImplementedError

    def pasif_yap(self, urun_id):
        # UPDATE urunler SET aktif = 0. Silme yapma.
        raise NotImplementedError

    def stok_ayarla(self, urun_id, yeni_stok):
        # fark = yeni_stok - _stok_getir(urun_id). fark 0 ise True.
        # stok_hareketleri INSERT: DUZELTME_ARTI ya da DUZELTME_EKSI, miktar = abs(fark).
        raise NotImplementedError

    def _stok_getir(self, urun_id):
        # SELECT dbo.fn_stok(?) AS stok
        raise NotImplementedError

    def _id_bul(self, tablo, ad):
        # Sadece kategoriler/markalar/urun_durumlari: WHERE ad = ?, id dondur.
        raise NotImplementedError

    def kategori_listele(self):
        # SELECT ad FROM kategoriler ORDER BY kategori_id
        # Doner: list[str]  ->  [s["ad"] for s in satirlar]
        raise NotImplementedError

    def marka_listele(self):
        # SELECT ad FROM markalar ORDER BY marka_id
        # Doner: list[str]  ->  [s["ad"] for s in satirlar]
        raise NotImplementedError

    def urun_durumu_listele(self):
        # SELECT ad FROM urun_durumlari ORDER BY urun_durum_id
        # Doner: list[str]  ->  [s["ad"] for s in satirlar]
        raise NotImplementedError
