from datetime import datetime
from . import db

class ArsivKaydi(db.Model):
    __tablename__ = 'arsiv_kaydi'
    id = db.Column(db.Integer, primary_key=True)
    kayit_turu = db.Column(db.String(20))
    kayit_id = db.Column(db.Integer)
    kayit_adi = db.Column(db.String(200))
    islem = db.Column(db.String(20))
    aciklama = db.Column(db.Text)
    yapan_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    tarih = db.Column(db.DateTime, default=datetime.utcnow)
    yapan = db.relationship('User', foreign_keys=[yapan_id])
