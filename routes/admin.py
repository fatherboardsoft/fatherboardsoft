from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.user import User
from models.proje import ProjeAlani, ProjeDurum, EgitimYili, Kurum
from models.yarisma import YarismaAlani
from models.gorusme import GorusmeTuru

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.index'))
    
    proje_alanlari = ProjeAlani.query.order_by(ProjeAlani.sira).all()
    proje_durumlari = ProjeDurum.query.order_by(ProjeDurum.sira).all()
    yarisma_alanlari = YarismaAlani.query.order_by(YarismaAlani.sira).all()
    gorusme_turleri = GorusmeTuru.query.order_by(GorusmeTuru.sira).all()
    
    # Kullanıcı listeleri
    bekleyen_kullanicilar = User.query.filter_by(onaylandi=False, rol='koordinator').order_by(User.kayit_tarihi.desc()).all()
    aktif_kullanicilar = User.query.filter_by(onaylandi=True, aktif=True).order_by(User.username).all()
    pasif_kullanicilar = User.query.filter_by(aktif=False).all()
    
    egitim_yillari = EgitimYili.query.order_by(EgitimYili.yil.desc()).all()
    kurumlar = Kurum.query.order_by(Kurum.ad).all()
    
    return render_template('admin/index.html', 
                         proje_alanlari=proje_alanlari, 
                         proje_durumlari=proje_durumlari, 
                         yarisma_alanlari=yarisma_alanlari, 
                         gorusme_turleri=gorusme_turleri, 
                         bekleyen_kullanicilar=bekleyen_kullanicilar,
                         aktif_kullanicilar=aktif_kullanicilar,
                         pasif_kullanicilar=pasif_kullanicilar,
                         egitim_yillari=egitim_yillari,
                         kurumlar=kurumlar)

# ==================== KULLANICI ONAY MEKANİZMASI ====================

@bp.route('/kullanici/onayla/<int:id>', methods=['POST'])
@login_required
def kullanici_onayla(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        kullanici = User.query.get_or_404(id)
        kullanici.onaylandi = True
        db.session.commit()
        flash(f'{kullanici.username} kullanıcısı onaylandı! Artık giriş yapabilir.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/kullanici/reddet/<int:id>', methods=['POST'])
@login_required
def kullanici_reddet(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        kullanici = User.query.get_or_404(id)
        db.session.delete(kullanici)
        db.session.commit()
        flash(f'{kullanici.username} kullanıcısı reddedildi ve silindi.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

# ==================== DİĞER ADMIN FONKSİYONLARI ====================

@bp.route('/proje-alani/ekle', methods=['POST'])
@login_required
def proje_alani_ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        ad = request.form.get('ad')
        if ad:
            sira = ProjeAlani.query.count() + 1
            yeni = ProjeAlani(ad=ad, aktif=True, sira=sira)
            db.session.add(yeni)
            db.session.commit()
            flash('Proje alanı eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/proje-alani/<int:id>/duzenle', methods=['POST'])
@login_required
def proje_alani_duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        alan = ProjeAlani.query.get_or_404(id)
        alan.ad = request.form.get('ad')
        alan.aktif = request.form.get('aktif') == 'on'
        db.session.commit()
        flash('Proje alanı güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/proje-alani/<int:id>/sil', methods=['POST'])
@login_required
def proje_alani_sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        alan = ProjeAlani.query.get_or_404(id)
        if alan.projeler:
            flash('Bu alana ait projeler var, önce onları taşıyın!', 'danger')
        else:
            db.session.delete(alan)
            db.session.commit()
            flash('Proje alanı silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/proje-durum/ekle', methods=['POST'])
@login_required
def proje_durum_ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        ad = request.form.get('ad')
        renk = request.form.get('renk', 'secondary')
        sira = int(request.form.get('sira', 0))
        if ad:
            yeni = ProjeDurum(ad=ad, renk=renk, sira=sira)
            db.session.add(yeni)
            db.session.commit()
            flash('Proje durumu eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/proje-durum/<int:id>/duzenle', methods=['POST'])
@login_required
def proje_durum_duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        durum = ProjeDurum.query.get_or_404(id)
        durum.ad = request.form.get('ad')
        durum.renk = request.form.get('renk')
        durum.sira = int(request.form.get('sira', 0))
        db.session.commit()
        flash('Proje durumu güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/proje-durum/<int:id>/sil', methods=['POST'])
@login_required
def proje_durum_sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        durum = ProjeDurum.query.get_or_404(id)
        if durum.projeler:
            flash('Bu duruma ait projeler var, önce onları taşıyın!', 'danger')
        else:
            db.session.delete(durum)
            db.session.commit()
            flash('Proje durumu silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/gorusme-turu/ekle', methods=['POST'])
@login_required
def gorusme_turu_ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        ad = request.form.get('ad')
        if ad:
            sira = GorusmeTuru.query.count() + 1
            yeni = GorusmeTuru(ad=ad, aktif=True, sira=sira)
            db.session.add(yeni)
            db.session.commit()
            flash('Görüşme türü eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/gorusme-turu/<int:id>/duzenle', methods=['POST'])
@login_required
def gorusme_turu_duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        tur = GorusmeTuru.query.get_or_404(id)
        tur.ad = request.form.get('ad')
        tur.aktif = request.form.get('aktif') == 'on'
        db.session.commit()
        flash('Görüşme türü güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/gorusme-turu/<int:id>/sil', methods=['POST'])
@login_required
def gorusme_turu_sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        tur = GorusmeTuru.query.get_or_404(id)
        if tur.gorusmeler:
            flash('Bu türe ait görüşmeler var, önce onları taşıyın!', 'danger')
        else:
            db.session.delete(tur)
            db.session.commit()
            flash('Görüşme türü silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/yarisma-alan/ekle', methods=['POST'])
@login_required
def yarisma_alan_ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        ad = request.form.get('ad')
        if ad:
            sira = YarismaAlani.query.count() + 1
            yeni = YarismaAlani(ad=ad, aktif=True, sira=sira)
            db.session.add(yeni)
            db.session.commit()
            flash('Yarışma alanı eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/yarisma-alan/<int:id>/duzenle', methods=['POST'])
@login_required
def yarisma_alan_duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        alan = YarismaAlani.query.get_or_404(id)
        alan.ad = request.form.get('ad')
        alan.aktif = request.form.get('aktif') == 'on'
        db.session.commit()
        flash('Yarışma alanı güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/yarisma-alan/<int:id>/sil', methods=['POST'])
@login_required
def yarisma_alan_sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        alan = YarismaAlani.query.get_or_404(id)
        if alan.yarismalar:
            flash('Bu alana ait yarışmalar var!', 'danger')
        else:
            db.session.delete(alan)
            db.session.commit()
            flash('Yarışma alanı silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

# ==================== KULLANICI YÖNETİMİ ====================

@bp.route('/kullanici/ekle', methods=['POST'])
@login_required
def kullanici_ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        is_admin = request.form.get('is_admin') == 'on'
        
        if User.query.filter_by(username=username).first():
            flash('Bu kullanıcı adı zaten kullanılıyor!', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Bu e-posta adresi zaten kullanılıyor!', 'danger')
        else:
            yeni = User(
                username=username,
                email=email,
                full_name=full_name,
                rol='admin' if is_admin else 'koordinator',
                aktif=True,
                onaylandi=True  # Admin tarafından eklendiği için direkt onaylı
            )
            yeni.set_password(password)
            db.session.add(yeni)
            db.session.commit()
            flash('Kullanıcı eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/kullanici/<int:id>/yetki', methods=['POST'])
@login_required
def kullanici_yetki_degistir(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        kullanici = User.query.get_or_404(id)
        if kullanici.id != current_user.id:
            kullanici.rol = 'koordinator' if kullanici.rol == 'admin' else 'admin'
            db.session.commit()
            flash(f'{kullanici.username} kullanıcısının yetkisi güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/kullanici/<int:id>/sifre-sifirla', methods=['POST'])
@login_required
def kullanici_sifre_sifirla(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        kullanici = User.query.get_or_404(id)
        yeni_sifre = request.form.get('yeni_sifre')
        if yeni_sifre:
            kullanici.set_password(yeni_sifre)
            db.session.commit()
            flash(f'{kullanici.username} kullanıcısının şifresi sıfırlandı!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))

@bp.route('/kullanici/<int:id>/pasiflestir', methods=['POST'])
@login_required
def kullanici_pasiflestir(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('admin.index'))
    
    try:
        kullanici = User.query.get_or_404(id)
        if kullanici.id != current_user.id:
            kullanici.aktif = not kullanici.aktif
            db.session.commit()
            durum = 'pasifleştirildi' if not kullanici.aktif else 'aktifleştirildi'
            flash(f'{kullanici.username} kullanıcısı {durum}!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('admin.index'))