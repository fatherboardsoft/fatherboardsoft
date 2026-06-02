from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('projeler.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if not user.onaylandi:
                flash('Hesabınız henüz admin tarafından onaylanmamıştır. Lütfen bekleyin.', 'warning')
                return render_template('login.html')
            if not user.aktif:
                flash('Hesabınız pasif durumdadır. Yönetici ile iletişime geçin.', 'danger')
                return render_template('login.html')
            
            login_user(user)
            flash(f'Hoş geldiniz, {user.full_name or user.username}!', 'success')
            return redirect(url_for('projeler.index'))
        else:
            flash('Geçersiz kullanıcı adı veya şifre!', 'danger')
    
    return render_template('login.html')

# ==================== KAYIT OL ====================
@bp.route('/kayit', methods=['GET', 'POST'])
def kayit():
    if current_user.is_authenticated:
        return redirect(url_for('projeler.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        full_name = request.form.get('full_name')
        
        # Validasyonlar
        if not username or not email or not password:
            flash('Lütfen tüm zorunlu alanları doldurun!', 'danger')
            return render_template('kayit.html')
        
        if password != password_confirm:
            flash('Şifreler eşleşmiyor!', 'danger')
            return render_template('kayit.html')
        
        if len(password) < 6:
            flash('Şifre en az 6 karakter olmalıdır!', 'danger')
            return render_template('kayit.html')
        
        if User.query.filter_by(username=username).first():
            flash('Bu kullanıcı adı zaten kullanılıyor!', 'danger')
            return render_template('kayit.html')
        
        if User.query.filter_by(email=email).first():
            flash('Bu e-posta adresi zaten kullanılıyor!', 'danger')
            return render_template('kayit.html')
        
        # Yeni kullanıcı oluştur (onaylandi=False)
        yeni_kullanici = User(
            username=username,
            email=email,
            full_name=full_name,
            rol='koordinator',
            aktif=True,
            onaylandi=False  # Admin onayı bekliyor
        )
        yeni_kullanici.set_password(password)
        
        db.session.add(yeni_kullanici)
        db.session.commit()
        
        flash('Kaydınız başarıyla oluşturuldu! Hesabınız admin onayına gönderildi. Onaylandıktan sonra giriş yapabilirsiniz.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('kayit.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Başarıyla çıkış yaptınız.', 'success')
    return redirect(url_for('ana_sayfa'))

@bp.route('/profil')
@login_required
def profil():
    from models.gorusme import Gorusme
    kullanici_gorusmeleri = Gorusme.query.filter_by(
        kaydeden_id=current_user.id, arsivlendi=False
    ).order_by(Gorusme.tarih.desc()).limit(10).all()
    return render_template('profil.html', user=current_user, kullanici_gorusmeleri=kullanici_gorusmeleri)

@bp.route('/profil/duzenle', methods=['POST'])
@login_required
def profil_duzenle():
    try:
        current_user.full_name = request.form.get('full_name')
        current_user.email = request.form.get('email')
        
        yeni_sifre = request.form.get('yeni_sifre')
        if yeni_sifre:
            if len(yeni_sifre) >= 6:
                current_user.set_password(yeni_sifre)
            else:
                flash('Şifre en az 6 karakter olmalıdır!', 'danger')
                return redirect(url_for('auth.profil'))
        
        db.session.commit()
        flash('Profil bilgileriniz güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata oluştu: {str(e)}', 'danger')
    
    return redirect(url_for('auth.profil'))