from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db
from models.proje import Kurum

bp = Blueprint('kurum', __name__, url_prefix='/kurum')

@bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.index'))
    
    kurumlar = Kurum.query.order_by(Kurum.ad).all()
    return render_template('kurum/index.html', kurumlar=kurumlar)

@bp.route('/ekle', methods=['POST'])
@login_required
def ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('kurum.index'))
    
    try:
        # Varsayılan kurum seçilmişse diğerlerini pasif yap
        if request.form.get('aktif') == 'on':
            Kurum.query.update({Kurum.aktif: False})
        
        yeni = Kurum(
            ad=request.form.get('ad'),
            kisa_ad=request.form.get('kisa_ad'),
            adres=request.form.get('adres'),
            telefon=request.form.get('telefon'),
            email=request.form.get('email'),
            website=request.form.get('website'),
            vergi_no=request.form.get('vergi_no'),
            yetkili=request.form.get('yetkili'),
            aktif=request.form.get('aktif') == 'on'
        )
        db.session.add(yeni)
        db.session.commit()
        flash('Kurum eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('kurum.index'))

@bp.route('/<int:id>/duzenle', methods=['POST'])
@login_required
def duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('kurum.index'))
    
    try:
        kurum = Kurum.query.get_or_404(id)
        
        # Varsayılan kurum seçilmişse diğerlerini pasif yap
        if request.form.get('aktif') == 'on':
            Kurum.query.update({Kurum.aktif: False})
        
        kurum.ad = request.form.get('ad')
        kurum.kisa_ad = request.form.get('kisa_ad')
        kurum.adres = request.form.get('adres')
        kurum.telefon = request.form.get('telefon')
        kurum.email = request.form.get('email')
        kurum.website = request.form.get('website')
        kurum.vergi_no = request.form.get('vergi_no')
        kurum.yetkili = request.form.get('yetkili')
        kurum.aktif = request.form.get('aktif') == 'on'
        
        db.session.commit()
        flash('Kurum güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('kurum.index'))

# ==================== SİL ROUTE'U (EKLENDİ) ====================
@bp.route('/<int:id>/sil', methods=['POST'])
@login_required
def sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('kurum.index'))
    
    try:
        kurum = Kurum.query.get_or_404(id)
        
        # Projesi olan kurum silinemez
        if kurum.projeler:
            flash(f'Bu kuruma ait {kurum.projeler|length} proje var! Önce projeleri taşıyın veya silin.', 'danger')
            return redirect(url_for('kurum.index'))
        
        db.session.delete(kurum)
        db.session.commit()
        flash(f'{kurum.ad} kurumu silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('kurum.index'))

@bp.route('/default/<int:id>', methods=['POST'])
@login_required
def default_yap(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('kurum.index'))
    
    try:
        Kurum.query.update({Kurum.aktif: False})
        kurum = Kurum.query.get_or_404(id)
        kurum.aktif = True
        db.session.commit()
        flash(f'{kurum.ad} varsayılan kurum olarak ayarlandı!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('kurum.index'))

@bp.route('/<int:id>/get')
@login_required
def get(id):
    if not current_user.is_admin():
        return jsonify({'error': 'Yetkisiz'}), 403
    kurum = Kurum.query.get_or_404(id)
    return jsonify({
        'id': kurum.id,
        'ad': kurum.ad,
        'kisa_ad': kurum.kisa_ad,
        'adres': kurum.adres,
        'telefon': kurum.telefon,
        'email': kurum.email,
        'website': kurum.website,
        'vergi_no': kurum.vergi_no,
        'yetkili': kurum.yetkili,
        'aktif': kurum.aktif
    })