import os
from flask import Flask, render_template
from flask_login import LoginManager
from config import Config
from models import db

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Lütfen önce giriş yapın.'

@login_manager.user_loader
def load_user(user_id):
    from models.user import User
    return db.session.get(User, int(user_id))

@app.template_filter('tarih_formatla')
def tarih_formatla(tarih, format='%d.%m.%Y'):
    if tarih:
        return tarih.strftime(format)
    return '-'

@app.context_processor
def utility_processor():
    from datetime import datetime, timedelta
    from models.gorusme import Gorusme
    from flask_login import current_user
    
    simdi = datetime.now()
    aylar = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayis', 'Haziran',
             'Temmuz', 'Agustos', 'Eylül', 'Ekim', 'Kasim', 'Aralik']
    gunler = ['Pazartesi', 'Sali', 'Carsamba', 'Persembe', 'Cuma', 'Cumartesi', 'Pazar']
    turkce_tarih = f"{simdi.day} {aylar[simdi.month-1]} {simdi.year}, {gunler[simdi.weekday()]}"
    
    yaklasan_gorusmeler = []
    if current_user.is_authenticated:
        try:
            if current_user.is_admin():
                yaklasan_gorusmeler = Gorusme.query.filter(
                    Gorusme.tarih >= simdi,
                    Gorusme.arsivlendi == False
                ).order_by(Gorusme.tarih).limit(5).all()
            else:
                yaklasan_gorusmeler = Gorusme.query.filter(
                    Gorusme.tarih >= simdi,
                    Gorusme.kaydeden_id == current_user.id,
                    Gorusme.arsivlendi == False
                ).order_by(Gorusme.tarih).limit(5).all()
        except:
            yaklasan_gorusmeler = []
    
    return {
        'now': simdi,
        'tarih_str': turkce_tarih,
        'timedelta': timedelta,
        'yaklasan_gorusmeler': yaklasan_gorusmeler
    }

@app.route('/')
def ana_sayfa():
    return render_template('kurumsal/ana_sayfa.html')

@app.route('/otomasyon')
def otomasyon_ana_sayfa():
    from flask_login import current_user
    if current_user.is_authenticated:
        return render_template('index.html')
    return render_template('login.html')

from routes import auth_bp, projeler_bp, gorusmeler_bp, yarismalar_bp, raporlar_bp, admin_bp, arsiv_bp, egitim_yili_bp, kurum_bp

app.register_blueprint(auth_bp)
app.register_blueprint(projeler_bp)
app.register_blueprint(gorusmeler_bp)
app.register_blueprint(yarismalar_bp)
app.register_blueprint(raporlar_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(arsiv_bp)
app.register_blueprint(egitim_yili_bp)
app.register_blueprint(kurum_bp)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
for klasor in ['projeler', 'raporlar', 'sunumlar', 'ekler']:
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], klasor), exist_ok=True)

def init_db():
    with app.app_context():
        db.create_all()
        
        from models.user import User
        from models.proje import ProjeDurum, ProjeAlani
        from models.gorusme import GorusmeTuru
        from models.yarisma import YarismaAlani
        
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@fatherboardsoft.com',
                full_name='Sistem Yöneticisi',
                rol='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin kullanıcisi olusturuldu.")
        
        if not User.query.filter_by(username='koordinator').first():
            koordinator = User(
                username='koordinator',
                email='koordinator@fatherboardsoft.com',
                full_name='Koordinatör Kullanici',
                rol='koordinator'
            )
            koordinator.set_password('koordinator123')
            db.session.add(koordinator)
            print("Koordinatör kullanıcisi olusturuldu.")
        
        if ProjeDurum.query.count() == 0:
            durumlar = [
                ProjeDurum(ad='Basvuru Alindi', renk='info', sira=1),
                ProjeDurum(ad='Ön Degerlendirme', renk='primary', sira=2),
                ProjeDurum(ad='Degerlendirmede', renk='warning', sira=3),
                ProjeDurum(ad='Kabul Edildi', renk='success', sira=4),
                ProjeDurum(ad='Reddedildi', renk='danger', sira=5),
                ProjeDurum(ad='Tamamlandi', renk='secondary', sira=6)
            ]
            for d in durumlar:
                db.session.add(d)
            print("Proje durumlari olusturuldu.")
        
        if ProjeAlani.query.count() == 0:
            alanlar = ['Fizik', 'Kimya', 'Biyoloji', 'Matematik', 'Bilgisayar', 'Robotik', 'Sosyal Bilimler']
            for i, a in enumerate(alanlar):
                db.session.add(ProjeAlani(ad=a, aktif=True, sira=i+1))
            print("Proje alanlari olusturuldu.")
        
        if GorusmeTuru.query.count() == 0:
            turler = ['Proje Görüsmesi', 'Ön Degerlendirme', 'Teknik Görüsme', 'Final Degerlendirme', 'Danismanlik']
            for i, t in enumerate(turler):
                db.session.add(GorusmeTuru(ad=t, aktif=True, sira=i+1))
            print("Görüsme türleri olusturuldu.")
        
        if YarismaAlani.query.count() == 0:
            yarisma_alanlari = ['TÜBITAK', 'TEKNOFEST', 'MEB Projeleri', 'Yerel', 'Uluslararasi']
            for i, a in enumerate(yarisma_alanlari):
                db.session.add(YarismaAlani(ad=a, aktif=True, sira=i+1))
            print("Yarisma alanlari olusturuldu.")
        
        db.session.commit()
        
        print("="*60)
        print("FATHERBOARDSOFT PROJE TAKIP SISTEMI KURULDU")
        print("="*60)
        print("Kurumsal Site: http://localhost:5000/")
        print("Otomasyon Giris: http://localhost:5000/otomasyon")
        print("Admin giris: admin / admin123")
        print("Koordinatör giris: koordinator / koordinator123")
        print("="*60)

if __name__ == '__main__':
    init_db()
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)
