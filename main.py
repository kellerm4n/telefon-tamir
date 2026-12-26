import sys
from PyQt6.QtWidgets import QApplication
from ui.ana_pencere import AnaPencere
from core.veritabani import Veritabani
from ui.tema import tema_uygula, pencereyi_susle
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    db=Veritabani(os.getenv("DB_BAGLANTI"))
    db.baglan()
    app = QApplication(sys.argv)
    tema_uygula(app)
    pencere = AnaPencere(db)
    pencereyi_susle(pencere)
    pencere.showMaximized()  # buyuk acilir; tasinip boyutlandirilabilir
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

