from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.proje import EgitimYili

bp = Blueprint('egitim_yili', __name__, url_prefix='/egitim-yili')

@bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.index'))
    
    yillar = EgitimYili.query.order_by(EgitimYili.yil.desc()).all()
    aktif_yil = EgitimYili.query.filter_by(aktif=True).first()
    return render_template('egitim_yili/index.html', yillar=yillar, aktif_yil=aktif_yil)

@bp.route('/ekle', methods=['POST'])
@login_required
def ekle():
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('egitim_yili.index'))
    
    try:
        yil = request.form.get('yil')
        baslangic = request.form.get('baslangic_tarihi')
        bitis = request.form.get('bitis_tarihi')
        aciklama = request.form.get('aciklama')
        aktif = request.form.get('aktif') == 'on'
        
        if EgitimYili.query.filter_by(yil=yil).first():
            flash('Bu eğitim yılı zaten kayıtlı!', 'danger')
            return redirect(url_for('egitim_yili.index'))
        
        if aktif:
            EgitimYili.query.update({EgitimYili.aktif: False})
        
        yeni = EgitimYili(
            yil=yil,
            baslangic_tarihi=datetime.strptime(baslangic, '%Y-%m-%d') if baslangic else None,
            bitis_tarihi=datetime.strptime(bitis, '%Y-%m-%d') if bitis else None,
            aciklama=aciklama,
            aktif=aktif
        )
        db.session.add(yeni)
        db.session.commit()
        flash('Eğitim yılı eklendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('egitim_yili.index'))

@bp.route('/<int:id>/duzenle', methods=['POST'])
@login_required
def duzenle(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('egitim_yili.index'))
    
    try:
        yil = EgitimYili.query.get_or_404(id)
        yil.yil = request.form.get('yil')
        baslangic = request.form.get('baslangic_tarihi')
        bitis = request.form.get('bitis_tarihi')
        yil.baslangic_tarihi = datetime.strptime(baslangic, '%Y-%m-%d') if baslangic else None
        yil.bitis_tarihi = datetime.strptime(bitis, '%Y-%m-%d') if bitis else None
        yil.aciklama = request.form.get('aciklama')
        
        if request.form.get('aktif') == 'on':
            EgitimYili.query.update({EgitimYili.aktif: False})
            yil.aktif = True
        else:
            yil.aktif = False
        
        db.session.commit()
        flash('Eğitim yılı güncellendi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('egitim_yili.index'))

@bp.route('/<int:id>/sil', methods=['POST'])
@login_required
def sil(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('egitim_yili.index'))
    
    try:
        yil = EgitimYili.query.get_or_404(id)
        if yil.projeler:
            flash('Bu eğitim yılına ait projeler var, önce onları taşıyın!', 'danger')
        else:
            db.session.delete(yil)
            db.session.commit()
            flash('Eğitim yılı silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('egitim_yili.index'))

@bp.route('/aktif-yap/<int:id>', methods=['POST'])
@login_required
def aktif_yap(id):
    if not current_user.is_admin():
        flash('Yetkisiz erişim!', 'danger')
        return redirect(url_for('egitim_yili.index'))
    
    try:
        EgitimYili.query.update({EgitimYili.aktif: False})
        yil = EgitimYili.query.get_or_404(id)
        yil.aktif = True
        db.session.commit()
        flash(f'{yil.yil} aktif eğitim yılı olarak ayarlandı!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    
    return redirect(url_for('egitim_yili.index'))
