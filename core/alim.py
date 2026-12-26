from core.veritabani import Veritabani
from core.fatura import FaturaServisi

class AlimServisi:
    def __init__(self, db: Veritabani,faturaservisi:FaturaServisi):
        self.db = db
        self.faturaservisi=faturaservisi
    def tedarikci_listele(self):
        try:
            tedarikci_liste=self.db.sorgula("SELECT tedarikci_id, ad FROM tedarikciler ORDER BY ad asc")
            return tedarikci_liste



        except:
            raise

    def tedarikci_ekle(self, ad, telefon=None, vergi_no=None):
        try:
            self.db.calistir("INSERT INTO tedarikciler(ad,telefon,vergi_no) VALUES(?,?,?)",(ad,telefon,vergi_no))
            self.db.onayla()
            return True
        except Exception as e:
            self.db.geri_al()
            raise RuntimeError(f"tedarikci eklenemedi hata : {e}")

    def alim_kaydet(self, tedarikci_id, urun_id, miktar, birim_fiyat, odenen=0, odeme_yontemi=None, vade_tarihi=None):
        # Tek transaction: faturalar (ALIS, ALS-....) -> fatura_satirlari -> stok_hareketleri (ALIS).
        # odenen > 0 ise odemeler INSERT.
        # Karar ver: yeni maliyet icin urun_fiyatlari satiri eklenecek mi (kar_yuzdesi ayni kalir).
        raise NotImplementedError
