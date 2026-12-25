import sys
from PyQt6.QtWidgets import QApplication
from ui.ana_pencere import AnaPencere
from core.veritabani import Veritabani
import os
from dotenv import load_dotenv

def main():
    load_dotenv()
    db=Veritabani(os.getenv("DB_BAGLANTI"))
    db.baglan()
    app = QApplication(sys.argv)
    pencere = AnaPencere(db)
    pencere.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

