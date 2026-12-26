from core.veritabani import Veritabani
class FaturaServisi:
    def __init__(self,db:Veritabani):
          self.db=db
    def fatura_no_uret(self, on_ek):
            sql="select  MAX(fatura_no) as fatura_no from faturalar WHERE fatura_no LIKE ?"
            fatura_no_max=self.db.sorgula(sql,(f"{on_ek}-%",))[0]['fatura_no']
            if not fatura_no_max:
                yeni_fatura_no=f"{on_ek}-0001"
                return yeni_fatura_no
            sayi=int(fatura_no_max.split("-")[1]) if fatura_no_max else 0
            yeni_fatura_no=(f"{on_ek}-{sayi+1:04d}")
            return yeni_fatura_no
            
            # on_ek: "SAT", "ALS" ya da "TMR"; ornek sonuc: SAT-0004.
            # fatura_no LIKE on_ek + '-%' olan en buyuk numarayi bul, 1 artir, 4 haneye tamamla (kayit yoksa 0001).
            # Fatura INSERT ile ayni transaction icinde cagir; COMMIT yapma