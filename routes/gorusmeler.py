from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db
from models.gorusme import Gorusme, GorusmeTuru
from models.proje import Proje

bp = Blueprint('gorusmeler', __name__, url_prefix='/gorusmeler')

@bp.route('/')
@login_required
def index():
    try:
        # Filtre parametrelerini al
        arsiv_dahil = request.args.get('arsiv_dahil', 'false') == 'true'
        arama = request.args.get('arama', '')
        proje_id = request.args.get('proje', type=int)
        tur_id = request.args.get('tur', type=int)
        
        # Sorgu başlangıcı
        query = Gorusme.query
        
        # Arşiv filtresi
        if not arsiv_dahil:
            query = query.filter_by(arsivlendi=False)
        
        # Yetki filtresi
        if not current_user.is_admin():
            query = query.filter_by(kaydeden_id=current_user.id)
        
        # Proje filtresi
        if proje_id:
            query = query.filter_by(proje_id=proje_id)
        
        # Tür filtresi
        if tur_id:
            query = query.filter_by(tur_id=tur_id)
        
        # Arama filtresi
        if arama:
            query = query.filter(
                (Gorusme.konu.contains(arama)) | 
                (Gorusme.gorusulen_adi.contains(arama)) | 
                (Gorusme.gorusulen_soyadi.contains(arama)) | 
                (Gorusme.gorusme_kodu.contains(arama))
            )
        
        # Sıralama
        gorusmeler = query.order_by(Gorusme.tarih.desc()).all()
        
        # Proje listesi (filtre için)
        if current_user.is_admin():
            projeler = Proje.query.filter_by(arsivlendi=False).order_by(Proje.proje_adi).all()
        else:
            projeler = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).order_by(Proje.proje_adi).all()
        
        # Görüşme türleri
        gorusme_turleri = GorusmeTuru.query.filter_by(aktif=True).all()
        
        return render_template('gorusmeler/listesi.html',
                             gorusmeler=gorusmeler,
                             projeler=projeler,
                             gorusme_turleri=gorusme_turleri,
                             secili_proje=proje_id,
                             secili_tur=tur_id,
                             arsiv_dahil=arsiv_dahil,
                             arama=arama)
    except Exception as e:
        db.session.rollback()
        flash(f'Liste yüklenirken hata oluştu: {str(e)}', 'danger')
        return redirect(url_for('projeler.index'))

@bp.route('/ekle', methods=['GET', 'POST'])
@login_required
def ekle():
    if request.method == 'POST':
        try:
            yil = datetime.now().strftime('%Y')
            son_gorusme = Gorusme.query.filter(Gorusme.gorusme_kodu.like(f'GOR{yil}%')).count()
            gorusme_kodu = f'GOR{yil}{son_gorusme+1:04d}'
            
            proje_id = request.form.get('proje_id') or None
            tur_id = request.form.get('tur_id') or None
            
            yeni_gorusme = Gorusme(
                gorusme_kodu=gorusme_kodu,
                tarih=datetime.strptime(request.form.get('tarih'), '%Y-%m-%dT%H:%M'),
                konu=request.form.get('konu'),
                notlar=request.form.get('notlar'),
                sonraki_adimlar=request.form.get('sonraki_adimlar'),
                katilimcilar=request.form.get('katilimcilar'),
                gorusulen_adi=request.form.get('gorusulen_adi'),
                gorusulen_soyadi=request.form.get('gorusulen_soyadi'),
                gorusulen_email=request.form.get('gorusulen_email'),
                gorusulen_telefon=request.form.get('gorusulen_telefon'),
                gorusulen_kurum=request.form.get('gorusulen_kurum'),
                gorusulen_unvan=request.form.get('gorusulen_unvan'),
                proje_id=proje_id,
                tur_id=tur_id,
                kaydeden_id=current_user.id
            )
            db.session.add(yeni_gorusme)
            db.session.commit()
            
            flash(f'Görüşme başarıyla kaydedildi! Görüşme Kodu: {gorusme_kodu}', 'success')
            return redirect(url_for('gorusmeler.detay', id=yeni_gorusme.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata oluştu: {str(e)}', 'danger')
    
    # GET isteği için
    if current_user.is_admin():
        projeler = Proje.query.filter_by(arsivlendi=False).order_by(Proje.proje_adi).all()
    else:
        projeler = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).order_by(Proje.proje_adi).all()
    
    gorusme_turleri = GorusmeTuru.query.filter_by(aktif=True).all()
    
    return render_template('gorusmeler/ekle.html', projeler=projeler, gorusme_turleri=gorusme_turleri)

@bp.route('/<int:id>')
@login_required
def detay(id):
    try:
        gorusme = Gorusme.query.get_or_404(id)
        if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
            flash('Bu görüşmeyi görüntüleme yetkiniz yok!', 'danger')
            return redirect(url_for('gorusmeler.index'))
        return render_template('gorusmeler/detay.html', gorusme=gorusme)
    except Exception as e:
        db.session.rollback()
        flash(f'Görüşme detayı yüklenirken hata oluştu: {str(e)}', 'danger')
        return redirect(url_for('gorusmeler.index'))

@bp.route('/<int:id>/duzenle', methods=['GET', 'POST'])
@login_required
def duzenle(id):
    gorusme = Gorusme.query.get_or_404(id)
    if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
        flash('Bu görüşmeyi düzenleme yetkiniz yok!', 'danger')
        return redirect(url_for('gorusmeler.detay', id=id))
    
    if request.method == 'POST':
        try:
            proje_id = request.form.get('proje_id') or None
            tur_id = request.form.get('tur_id') or None
            
            gorusme.tarih = datetime.strptime(request.form.get('tarih'), '%Y-%m-%dT%H:%M')
            gorusme.konu = request.form.get('konu')
            gorusme.notlar = request.form.get('notlar')
            gorusme.sonraki_adimlar = request.form.get('sonraki_adimlar')
            gorusme.katilimcilar = request.form.get('katilimcilar')
            gorusme.gorusulen_adi = request.form.get('gorusulen_adi')
            gorusme.gorusulen_soyadi = request.form.get('gorusulen_soyadi')
            gorusme.gorusulen_email = request.form.get('gorusulen_email')
            gorusme.gorusulen_telefon = request.form.get('gorusulen_telefon')
            gorusme.gorusulen_kurum = request.form.get('gorusulen_kurum')
            gorusme.gorusulen_unvan = request.form.get('gorusulen_unvan')
            gorusme.proje_id = proje_id
            gorusme.tur_id = tur_id
            
            db.session.commit()
            flash('Görüşme başarıyla güncellendi!', 'success')
            return redirect(url_for('gorusmeler.detay', id=gorusme.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata oluştu: {str(e)}', 'danger')
    
    # GET isteği için
    if current_user.is_admin():
        projeler = Proje.query.filter_by(arsivlendi=False).order_by(Proje.proje_adi).all()
    else:
        projeler = Proje.query.filter_by(kaydeden_id=current_user.id, arsivlendi=False).order_by(Proje.proje_adi).all()
    
    gorusme_turleri = GorusmeTuru.query.filter_by(aktif=True).all()
    
    return render_template('gorusmeler/duzenle.html', 
                         gorusme=gorusme, 
                         projeler=projeler,
                         gorusme_turleri=gorusme_turleri)

@bp.route('/<int:id>/sil', methods=['POST'])
@login_required
def sil(id):
    gorusme = Gorusme.query.get_or_404(id)
    if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
        flash('Bu görüşmeyi silme yetkiniz yok!', 'danger')
        return redirect(url_for('gorusmeler.detay', id=id))
    try:
        db.session.delete(gorusme)
        db.session.commit()
        flash('Görüşme silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Hata: {str(e)}', 'danger')
    return redirect(url_for('gorusmeler.index'))

@bp.route('/<int:id>/projeye-donustur', methods=['GET', 'POST'])
@login_required
def projeye_donustur(id):
    from models.proje import Proje, Ogrenci, ProjeAlani, ProjeDurum
    from models.yarisma import Yarisma
    
    gorusme = Gorusme.query.get_or_404(id)
    if not current_user.is_admin() and gorusme.kaydeden_id != current_user.id:
        flash('Bu görüşmeyi dönüştürme yetkiniz yok!', 'danger')
        return redirect(url_for('gorusmeler.detay', id=id))
    
    if gorusme.proje_id:
        flash('Bu görüşme zaten bir projeye bağlı!', 'warning')
        return redirect(url_for('gorusmeler.detay', id=id))
    
    if request.method == 'POST':
        try:
            yil = datetime.now().strftime('%Y')
            son_proje = Proje.query.filter(Proje.proje_kodu.like(f'PRJ{yil}%')).count()
            proje_kodu = f'PRJ{yil}{son_proje+1:04d}'
            
            yeni_proje = Proje(
                proje_kodu=proje_kodu,
                proje_adi=request.form.get('proje_adi'),
                baslangic_tarihi=datetime.strptime(request.form.get('baslangic_tarihi'), '%Y-%m-%d'),
                danisman_ogretmen=request.form.get('danisman_ogretmen'),
                yarisma_id=int(request.form.get('yarisma_id')),
                proje_alani=request.form.get('proje_alani') or None,
                durum_id=int(request.form.get('durum_id', 1)),
                ozet=gorusme.notlar[:200] if gorusme.notlar else '',
                notlar=f"Görüşmeden dönüştürüldü. Görüşme Kodu: {gorusme.gorusme_kodu}",
                kaydeden_id=current_user.id
            )
            db.session.add(yeni_proje)
            db.session.flush()
            
            if gorusme.gorusulen_adi and gorusme.gorusulen_soyadi:
                ogrenci = Ogrenci(
                    ad=gorusme.gorusulen_adi,
                    soyad=gorusme.gorusulen_soyadi,
                    sinif='-',
                    email=gorusme.gorusulen_email,
                    telefon=gorusme.gorusulen_telefon,
                    proje_id=yeni_proje.id
                )
                db.session.add(ogrenci)
            
            gorusme.proje_id = yeni_proje.id
            db.session.commit()
            
            flash(f'Görüşme başarıyla projeye dönüştürüldü! Proje Kodu: {proje_kodu}', 'success')
            return redirect(url_for('projeler.detay', id=yeni_proje.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata: {str(e)}', 'danger')
            return redirect(url_for('gorusmeler.detay', id=id))
    
    yarismalar = Yarisma.query.filter_by(aktif=True, arsivlendi=False).all()
    proje_alanlari = ProjeAlani.query.filter_by(aktif=True).all()
    durumlar = ProjeDurum.query.order_by(ProjeDurum.sira).all()
    
    return render_template('gorusmeler/projeye_donustur.html',
                         gorusme=gorusme,
                         yarismalar=yarismalar,
                         proje_alanlari=proje_alanlari,
                         durumlar=durumlar)