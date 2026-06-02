from datetime import datetime
from . import db

class ProjeAlani(db.Model):
    __tablename__ = 'proje_alani'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(100), nullable=False)
    aktif = db.Column(db.Boolean, default=True)
    sira = db.Column(db.Integer, default=0)
    projeler = db.relationship('Proje', back_populates='proje_alani_bilgisi', lazy=True)

class ProjeDurum(db.Model):
    __tablename__ = 'proje_durum'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(50), nullable=False)
    renk = db.Column(db.String(20), default='secondary')
    sira = db.Column(db.Integer, default=0)
    projeler = db.relationship('Proje', back_populates='durum_bilgisi', lazy=True)

class EgitimYili(db.Model):
    __tablename__ = 'egitim_yili'
    id = db.Column(db.Integer, primary_key=True)
    yil = db.Column(db.String(20), nullable=False, unique=True)
    baslangic_tarihi = db.Column(db.DateTime)
    bitis_tarihi = db.Column(db.DateTime)
    aciklama = db.Column(db.String(200))
    aktif = db.Column(db.Boolean, default=False)
    projeler = db.relationship('Proje', back_populates='egitim_yili', lazy=True)

class Kurum(db.Model):
    __tablename__ = 'kurum'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(200), nullable=False)
    kisa_ad = db.Column(db.String(50))
    logo = db.Column(db.String(255))
    adres = db.Column(db.Text)
    telefon = db.Column(db.String(20))
    email = db.Column(db.String(100))
    website = db.Column(db.String(100))
    vergi_no = db.Column(db.String(50))
    yetkili = db.Column(db.String(100))
    aktif = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    projeler = db.relationship('Proje', back_populates='kurum', lazy=True)

class Ogrenci(db.Model):
    __tablename__ = 'ogrenci'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(50), nullable=False)
    soyad = db.Column(db.String(50), nullable=False)
    sinif = db.Column(db.String(20), nullable=False)
    numara = db.Column(db.String(20))
    email = db.Column(db.String(100))
    telefon = db.Column(db.String(20))
    proje_id = db.Column(db.Integer, db.ForeignKey('proje.id'), nullable=False)

class Proje(db.Model):
    __tablename__ = 'proje'
    id = db.Column(db.Integer, primary_key=True)
    proje_kodu = db.Column(db.String(50), unique=True)
    proje_adi = db.Column(db.String(200), nullable=False)
    baslangic_tarihi = db.Column(db.DateTime, nullable=False)
    bitis_tarihi = db.Column(db.DateTime)
    danisman_ogretmen = db.Column(db.String(100), nullable=False)
    yarisma_id = db.Column(db.Integer, db.ForeignKey('yarisma.id'), nullable=False)
    proje_alani = db.Column(db.Integer, db.ForeignKey('proje_alani.id'))
    basvuru_tarihi = db.Column(db.DateTime, default=datetime.utcnow)
    durum_id = db.Column(db.Integer, db.ForeignKey('proje_durum.id'), default=1)
    ozet = db.Column(db.Text)
    notlar = db.Column(db.Text)
    egitim_yili_id = db.Column(db.Integer, db.ForeignKey('egitim_yili.id'))
    kurum_id = db.Column(db.Integer, db.ForeignKey('kurum.id'))
    donem = db.Column(db.String(20))
    proje_dosyasi = db.Column(db.String(255))
    rapor_dosyasi = db.Column(db.String(255))
    sunum_dosyasi = db.Column(db.String(255))
    ek_dosyalar = db.Column(db.Text)
    arsivlendi = db.Column(db.Boolean, default=False)
    arsiv_tarihi = db.Column(db.DateTime)
    arsiv_notu = db.Column(db.String(200))
    kaydeden_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    
    # İlişkiler - TÜMÜ back_populates ile
    ogrenci_listesi = db.relationship('Ogrenci', backref='proje', lazy=True, cascade='all, delete-orphan')
    gorusmeler = db.relationship('Gorusme', back_populates='proje_bilgisi', lazy=True, cascade='all, delete-orphan')
    kaydeden = db.relationship('User', foreign_keys=[kaydeden_id], backref='kaydettigi_projeler')
    
    # Yeni ilişkiler
    egitim_yili = db.relationship('EgitimYili', back_populates='projeler')
    kurum = db.relationship('Kurum', back_populates='projeler')
    yarisma_bilgisi = db.relationship('Yarisma', back_populates='projeler')
    proje_alani_bilgisi = db.relationship('ProjeAlani', back_populates='projeler')
    durum_bilgisi = db.relationship('ProjeDurum', back_populates='projeler')