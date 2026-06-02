from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User
from .yarisma import YarismaAlani, Yarisma
from .proje import ProjeAlani, ProjeDurum, EgitimYili, Kurum, Ogrenci, Proje
from .gorusme import GorusmeTuru, Gorusme
from .arsiv import ArsivKaydi