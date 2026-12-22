from core.veritabani import Veritabani


class TamirServisi:
    def __init__(self, db: Veritabani):
        self.db = db

    def listele(self):
        # tamir_kayitlari + musteri_cihazlari + musteriler + telefon_modelleri + tamir_durumlari.
        # Takma adlar: musteri, cihaz, durum. ORDER BY tamir_id (UI satir sirasina guveniyor).
        raise NotImplementedError

    def kayit_ekle(self, musteri_id, model_id, imei, renk, ariza, iscilik_ucreti):
        # Tek transaction: musteri_cihazlari (ayni imei varsa onu kullan) -> tamir_kayitlari (Bekliyor)
        # -> tamir_durum_gecmisi.
        raise NotImplementedError

    def parca_ekle(self, tamir_id, urun_id, miktar, birim_fiyat):
        # Stok yetersizse False. tamir_parcalari INSERT; ayni parca varsa miktari artir (PK).
        # stok_hareketleri INSERT (TAMIR_PARCA, tamir_id).
        raise NotImplementedError

    def durum_guncelle(self, tamir_id, yeni_durum):
        # tamir_durumlari'ndan id bul, kaydi guncelle, gecmise yaz.
        # Teslim Edildi: teslim_tarihi, TAMIR faturasi (iscilik aciklama satiri + parca satirlari), fatura_id.
        # TAMIR faturasi icin stok tekrar dusme. Toplam > 0 ise borc olarak acik kalir.
        # Iptal: kullanilan parcalari stoga nasil geri alacagina karar ver.
        raise NotImplementedError

    def durum_listele(self):
        # SELECT ad FROM tamir_durumlari ORDER BY tamir_durum_id
        # Doner: list[str]  ->  [s["ad"] for s in satirlar]
        raise NotImplementedError
