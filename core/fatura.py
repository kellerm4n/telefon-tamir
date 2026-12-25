class fatura_servisi:
    def fatura_no_uret(self, on_ek):
            # on_ek: "SAT", "ALS" ya da "TMR"; ornek sonuc: SAT-0004.
            # fatura_no LIKE on_ek + '-%' olan en buyuk numarayi bul, 1 artir, 4 haneye tamamla (kayit yoksa 0001).
            # Fatura INSERT ile ayni transaction icinde cagir; COMMIT yapma.