from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.proje import Proje
from models.gorusme import Gorusme
from models.yarisma import Yarisma
from models.arsiv import ArsivKaydi

bp = Blueprint('arsiv', __name__, url_prefix='/arsiv')

def arsiv_log(kayit_turu, kayit_id, kayit_adi, islem, aciklama=''):
    log = ArsivKaydi(
        kayit_turu=kayit_turu,
        kayit_id=kayit_id,
        kayit_adi=kayit_adi,
        islem=islem,
        aciklama=aciklama,
        yapan_id=current_user.id
    )
    db.session.add(log)
    db.session.commit()

@bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        flash('Bu sayfaya erisim yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.index'))
    
    arsivlenen_projeler = Proje.query.filter_by(arsivlendi=True).order_by(Proje.arsiv_tarihi.desc()).all()
    arsivlenen_gorusmeler = Gorusme.query.filter_by(arsivlendi=True).order_by(Gorusme.arsiv_tarihi.desc()).all()
    arsivlenen_yarismalar = Yarisma.query.filter_by(arsivlendi=True).order_by(Yarisma.arsiv_tarihi.desc()).all()
    arsiv_loglari = ArsivKaydi.query.order_by(ArsivKaydi.tarih.desc()).limit(50).all()
    
    return render_template('arsiv/index.html', 
                         arsivlenen_projeler=arsivlenen_projeler, 
                         arsivlenen_gorusmeler=arsivlenen_gorusmeler, 
                         arsivlenen_yarismalar=arsivlenen_yarismalar, 
                         arsiv_loglari=arsiv_loglari)

@bp.route('/proje/<int:id>/arsivle', methods=['POST'])
@login_required
def proje_arsivle(id):
    proje = Proje.query.get_or_404(id)
    if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
        flash('Bu projeyi arsivleme yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.detay', id=id))
    if proje.arsivlendi:
        flash('Proje zaten arsivlenmis!', 'warning')
        return redirect(url_for('projeler.detay', id=id))
    
    proje.arsivlendi = True
    proje.arsiv_tarihi = datetime.now()
    proje.arsiv_notu = request.form.get('arsiv_notu', '')
    arsiv_log('proje', proje.id, proje.proje_kodu, 'arsivlendi', proje.arsiv_notu)
    db.session.commit()
    
    flash(f'"{proje.proje_kodu}" projesi basariyla arsivlendi!', 'success')
    return redirect(url_for('projeler.detay', id=id))

@bp.route('/proje/<int:id>/geri-getir', methods=['POST'])
@login_required
def proje_geri_getir(id):
    proje = Proje.query.get_or_404(id)
    if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
        flash('Bu projeyi geri getirme yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.detay', id=id))
    if not proje.arsivlendi:
        flash('Proje arsivlenmemis!', 'warning')
        return redirect(url_for('projeler.detay', id=id))
    
    proje.arsivlendi = False
    proje.arsiv_tarihi = None
    arsiv_log('proje', proje.id, proje.proje_kodu, 'geri_getirildi', 'Arsivden geri getirildi')
    db.session.commit()
    
    flash(f'"{proje.proje_kodu}" projesi arsivden geri getirildi!', 'success')
    return redirect(url_for('projeler.detay', id=id))

@bp.route('/gorusme/<int:id>/arsivle', methods=['POST'])
@login_required
def gorusme_arsivle(id):
    gorusme = Gorusme.query.get_or_404(id)
    if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
        flash('Bu görüsmeyi arsivleme yetkiniz yok!', 'danger')
        return redirect(url_for('gorusmeler.detay', id=id))
    if gorusme.arsivlendi:
        flash('Görüsme zaten arsivlenmis!', 'warning')
        return redirect(url_for('gorusmeler.detay', id=id))
    
    gorusme.arsivlendi = True
    gorusme.arsiv_tarihi = datetime.now()
    arsiv_log('gorusme', gorusme.id, gorusme.gorusme_kodu, 'arsivlendi', '')
    db.session.commit()
    
    flash(f'"{gorusme.gorusme_kodu}" görüsmesi arsivlendi!', 'success')
    return redirect(url_for('gorusmeler.detay', id=id))

@bp.route('/gorusme/<int:id>/geri-getir', methods=['POST'])
@login_required
def gorusme_geri_getir(id):
    gorusme = Gorusme.query.get_or_404(id)
    if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
        flash('Bu görüsmeyi geri getirme yetkiniz yok!', 'danger')
        return redirect(url_for('gorusmeler.detay', id=id))
    if not gorusme.arsivlendi:
        flash('Görüsme arsivlenmemis!', 'warning')
        return redirect(url_for('gorusmeler.detay', id=id))
    
    gorusme.arsivlendi = False
    gorusme.arsiv_tarihi = None
    arsiv_log('gorusme', gorusme.id, gorusme.gorusme_kodu, 'geri_getirildi', '')
    db.session.commit()
    
    flash(f'"{gorusme.gorusme_kodu}" görüsmesi arsivden geri getirildi!', 'success')
    return redirect(url_for('gorusmeler.detay', id=id))

@bp.route('/yarisma/<int:id>/arsivle', methods=['POST'])
@login_required
def yarisma_arsivle(id):
    if not current_user.is_admin():
        flash('Yetkiniz yok!', 'danger')
        return redirect(url_for('yarismalar.detay', id=id))
    
    yarisma = Yarisma.query.get_or_404(id)
    if yarisma.arsivlendi:
        flash('Yarisma zaten arsivlenmis!', 'warning')
        return redirect(url_for('yarismalar.detay', id=id))
    
    yarisma.arsivlendi = True
    yarisma.arsiv_tarihi = datetime.now()
    yarisma.aktif = False
    arsiv_log('yarisma', yarisma.id, yarisma.ad, 'arsivlendi', '')
    db.session.commit()
    
    flash(f'"{yarisma.ad}" yarismasi arsivlendi!', 'success')
    return redirect(url_for('yarismalar.detay', id=id))

@bp.route('/yarisma/<int:id>/geri-getir', methods=['POST'])
@login_required
def yarisma_geri_getir(id):
    if not current_user.is_admin():
        flash('Yetkiniz yok!', 'danger')
        return redirect(url_for('yarismalar.detay', id=id))
    
    yarisma = Yarisma.query.get_or_404(id)
    if not yarisma.arsivlendi:
        flash('Yarisma arsivlenmemis!', 'warning')
        return redirect(url_for('yarismalar.detay', id=id))
    
    yarisma.arsivlendi = False
    yarisma.arsiv_tarihi = None
    arsiv_log('yarisma', yarisma.id, yarisma.ad, 'geri_getirildi', '')
    db.session.commit()
    
    flash(f'"{yarisma.ad}" yarismasi arsivden geri getirildi!', 'success')
    return redirect(url_for('yarismalar.detay', id=id))

@bp.route('/toplu-arsivle', methods=['POST'])
@login_required
def toplu_arsivle():
    if not current_user.is_admin():
        flash('Yetkiniz yok!', 'danger')
        return redirect(url_for('arsiv.index'))
    
    bir_yil_once = datetime.now() - timedelta(days=365)
    eski_projeler = Proje.query.filter(
        Proje.baslangic_tarihi < bir_yil_once, 
        Proje.arsivlendi == False
    ).all()
    
    arsivlenen_sayisi = 0
    for proje in eski_projeler:
        proje.arsivlendi = True
        proje.arsiv_tarihi = datetime.now()
        proje.arsiv_notu = 'Otomatik toplu arsivleme'
        arsiv_log('proje', proje.id, proje.proje_kodu, 'arsivlendi', 'Otomatik toplu arsivleme')
        arsivlenen_sayisi += 1
    
    db.session.commit()
    flash(f'{arsivlenen_sayisi} proje otomatik olarak arsivlendi!', 'success')
    return redirect(url_for('arsiv.index'))