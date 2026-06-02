from datetime import datetime
from . import db

class GorusmeTuru(db.Model):
    __tablename__ = 'gorusme_turu'
    id = db.Column(db.Integer, primary_key=True)
    ad = db.Column(db.String(50), nullable=False)
    aktif = db.Column(db.Boolean, default=True)
    sira = db.Column(db.Integer, default=0)
    gorusmeler = db.relationship('Gorusme', back_populates='tur', lazy=True)

class Gorusme(db.Model):
    __tablename__ = 'gorusme'
    id = db.Column(db.Integer, primary_key=True)
    gorusme_kodu = db.Column(db.String(50), unique=True)
    tarih = db.Column(db.DateTime, nullable=False)
    konu = db.Column(db.String(200), nullable=False)
    notlar = db.Column(db.Text, nullable=False)
    sonraki_adimlar = db.Column(db.Text)
    katilimcilar = db.Column(db.String(500))
    gorusulen_adi = db.Column(db.String(100))
    gorusulen_soyadi = db.Column(db.String(100))
    gorusulen_email = db.Column(db.String(100))
    gorusulen_telefon = db.Column(db.String(20))
    gorusulen_kurum = db.Column(db.String(200))
    gorusulen_unvan = db.Column(db.String(100))
    tur_id = db.Column(db.Integer, db.ForeignKey('gorusme_turu.id'))
    proje_id = db.Column(db.Integer, db.ForeignKey('proje.id'), nullable=True)
    kaydeden_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    kayit_tarihi = db.Column(db.DateTime, default=datetime.utcnow)
    arsivlendi = db.Column(db.Boolean, default=False)
    arsiv_tarihi = db.Column(db.DateTime)
    
    # İlişkiler - back_populates ile
    kaydeden = db.relationship('User', foreign_keys=[kaydeden_id], backref='kaydettigi_gorusmeler')
    tur = db.relationship('GorusmeTuru', back_populates='gorusmeler')
    proje_bilgisi = db.relationship('Proje', back_populates='gorusmeler')