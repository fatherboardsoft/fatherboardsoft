from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db

class User(UserMixin, db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    full_name = db.Column(db.String(100))
    rol = db.Column(db.String(20), nullable=False, default='koordinator')
    aktif = db.Column(db.Boolean, default=True)
    onaylandi = db.Column(db.Boolean, default=False)  # YENİ: Admin onayı
    kayit_tarihi = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.rol == 'admin'
    
    def is_active(self):
        return self.aktif and self.onaylandi  # Sadece onaylanmış ve aktif kullanıcılar giriş yapabilir