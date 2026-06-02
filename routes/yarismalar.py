from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.yarisma import Yarisma, YarismaAlani
from models.proje import Proje

bp = Blueprint('yarismalar', __name__, url_prefix='/yarismalar')

@bp.route('/')
@login_required
def index():
    try:
        arsiv_dahil = request.args.get('arsiv_dahil', 'false') == 'true'
        query = Yarisma.query
        if not arsiv_dahil:
            query = query.filter_by(arsivlendi=False)
        yarismalar = query.order_by(Yarisma.baslangic_tarihi.desc()).all()
        return render_template('yarismalar/listesi.html', yarismalar=yarismalar, arsiv_dahil=arsiv_dahil)
    except Exception as e:
        db.session.rollback()
        flash(f'Liste yüklenirken hata olustu: {str(e)}', 'danger')
        return redirect(url_for('projeler.index'))

@bp.route('/<int:id>')
@login_required
def detay(id):
    try:
        yarisma = Yarisma.query.get_or_404(id)
        return render_template('yarismalar/detay.html', yarisma=yarisma)
    except Exception as e:
        db.session.rollback()
        flash(f'Yarisma detayi yüklenirken hata olustu: {str(e)}', 'danger')
        return redirect(url_for('yarismalar.index'))

@bp.route('/ekle', methods=['GET', 'POST'])
@login_required
def ekle():
    if not current_user.is_admin():
        flash('Bu islem için yetkiniz yok!', 'danger')
        return redirect(url_for('yarismalar.index'))
    if request.method == 'POST':
        try:
            yeni_yarisma = Yarisma(ad=request.form.get('ad'), alan_id=request.form.get('alan_id'), tur=request.form.get('tur'), baslangic_tarihi=datetime.strptime(request.form.get('baslangic_tarihi'), '%Y-%m-%d'), son_basvuru_tarihi=datetime.strptime(request.form.get('son_basvuru_tarihi'), '%Y-%m-%d'), bitis_tarihi=datetime.strptime(request.form.get('bitis_tarihi'), '%Y-%m-%d'), aciklama=request.form.get('aciklama'), aktif=request.form.get('aktif') == 'on', arsivlendi=False)
            if request.form.get('degerlendirme_tarihi'):
                yeni_yarisma.degerlendirme_tarihi = datetime.strptime(request.form.get('degerlendirme_tarihi'), '%Y-%m-%d')
            if request.form.get('sonuc_tarihi'):
                yeni_yarisma.sonuc_tarihi = datetime.strptime(request.form.get('sonuc_tarihi'), '%Y-%m-%d')
            db.session.add(yeni_yarisma)
            db.session.commit()
            flash('Yarisma basariyla eklendi!', 'success')
            return redirect(url_for('yarismalar.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata olustu: {str(e)}', 'danger')
    alanlar = YarismaAlani.query.filter_by(aktif=True).all()
    return render_template('yarismalar/ekle.html', alanlar=alanlar)

@bp.route('/<int:id>/duzenle', methods=['GET', 'POST'])
@login_required
def duzenle(id):
    if not current_user.is_admin():
        flash('Bu islem için yetkiniz yok!', 'danger')
        return redirect(url_for('yarismalar.index'))
    yarisma = Yarisma.query.get_or_404(id)
    if request.method == 'POST':
        try:
            yarisma.ad = request.form.get('ad')
            yarisma.alan_id = request.form.get('alan_id')
            yarisma.tur = request.form.get('tur')
            yarisma.baslangic_tarihi = datetime.strptime(request.form.get('baslangic_tarihi'), '%Y-%m-%d')
            yarisma.son_basvuru_tarihi = datetime.strptime(request.form.get('son_basvuru_tarihi'), '%Y-%m-%d')
            yarisma.bitis_tarihi = datetime.strptime(request.form.get('bitis_tarihi'), '%Y-%m-%d')
            yarisma.aciklama = request.form.get('aciklama')
            yarisma.aktif = request.form.get('aktif') == 'on'
            if request.form.get('degerlendirme_tarihi'):
                yarisma.degerlendirme_tarihi = datetime.strptime(request.form.get('degerlendirme_tarihi'), '%Y-%m-%d')
            else:
                yarisma.degerlendirme_tarihi = None
            if request.form.get('sonuc_tarihi'):
                yarisma.sonuc_tarihi = datetime.strptime(request.form.get('sonuc_tarihi'), '%Y-%m-%d')
            else:
                yarisma.sonuc_tarihi = None
            db.session.commit()
            flash('Yarisma güncellendi!', 'success')
            return redirect(url_for('yarismalar.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata: {str(e)}', 'danger')
    alanlar = YarismaAlani.query.filter_by(aktif=True).all()
    return render_template('yarismalar/duzenle.html', yarisma=yarisma, alanlar=alanlar)

@bp.route('/<int:id>/sil', methods=['POST'])
@login_required
def sil(id):
    if not current_user.is_admin():
        flash('Bu islem için yetkiniz yok!', 'danger')
        return redirect(url_for('yarismalar.index'))
    try:
        yarisma = Yarisma.query.get_or_404(id)
        if yarisma.projeler:
            flash('Bu yarismaya ait projeler var, önce onlari silin veya tasiyin!', 'danger')
            return redirect(url_for('yarismalar.index'))
        db.session.delete(yarisma)
        db.session.commit()
        flash('Yarisma silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    return redirect(url_for('yarismalar.index'))
