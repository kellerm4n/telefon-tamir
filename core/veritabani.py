class Veritabani:
    def __init__(self, baglanti_metni):
        self.baglanti_metni = baglanti_metni
        self.baglanti = None

    def baglan(self):
        # 1) pyodbc.connect(self.baglanti_metni) sonucunu self.baglanti icine koy.
        # 2) autocommit kapali kalsin; metni .env dosyasindan oku.
        raise NotImplementedError

    def kapat(self):
        # Baglanti aciksa kapat, self.baglanti = None yap.
        raise NotImplementedError

    def sorgula(self, sql, parametreler=()):
        # 1) cursor ac, sql'i ? parametreleriyle calistir (string birlestirme yapma).
        # 2) cursor.description ile satirlari dict listesine cevir ve dondur.
        raise NotImplementedError

    def calistir(self, sql, parametreler=()):
        # INSERT/UPDATE calistir, rowcount dondur. COMMIT yapma; onayla() yapacak.
        raise NotImplementedError

    def onayla(self):
        # self.baglanti.commit()
        raise NotImplementedError

    def geri_al(self):
        # self.baglanti.rollback(). Her yazma metodunda: try -> onayla, except -> geri_al.
        raise NotImplementedError

    def fatura_no_uret(self, on_ek):
        # on_ek: "SAT", "ALS" ya da "TMR"; ornek sonuc: SAT-0004.
        # fatura_no LIKE on_ek + '-%' olan en buyuk numarayi bul, 1 artir, 4 haneye tamamla (kayit yoksa 0001).
        # Fatura INSERT ile ayni transaction icinde cagir; COMMIT yapma.
        raise NotImplementedError
