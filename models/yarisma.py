from . import db

class YarismaAlani(db.Model):
    __tablename__ = 'yarisma_alani'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(100), nullable=False)
    aktif = db.Column(db.Boolean, default=True)
    sira = db.Column(db.Integer, default=0)
    yarismalar = db.relationship('Yarisma', back_populates='alan_bilgisi', lazy=True)

class Yarisma(db.Model):
    __tablename__ = 'yarisma'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(200), nullable=False)
    alan_id = db.Column(db.Integer, db.ForeignKey('yarisma_alani.id'), nullable=False)
    tur = db.Column(db.String(50), nullable=False)
    baslangic_tarihi = db.Column(db.DateTime, nullable=False)
    bitis_tarihi = db.Column(db.DateTime, nullable=False)
    son_basvuru_tarihi = db.Column(db.DateTime, nullable=False)
    degerlendirme_tarihi = db.Column(db.DateTime)
    sonuc_tarihi = db.Column(db.DateTime)
    aciklama = db.Column(db.Text)
    aktif = db.Column(db.Boolean, default=True)
    arsivlendi = db.Column(db.Boolean, default=False)
    arsiv_tarihi = db.Column(db.DateTime)
    
    alan_bilgisi = db.relationship('YarismaAlani', back_populates='yarismalar')
    projeler = db.relationship('Proje', back_populates='yarisma_bilgisi', lazy=True, cascade='all, delete-orphan')