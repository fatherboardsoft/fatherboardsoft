import os
import re
import uuid
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.proje import Proje, ProjeAlani, ProjeDurum, Ogrenci, EgitimYili, Kurum
from models.yarisma import Yarisma
from models.gorusme import Gorusme

bp = Blueprint('projeler', __name__, url_prefix='/projeler')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def save_upload_file(file, alt_kategori):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}"
        save_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], alt_kategori)
        os.makedirs(save_dir, exist_ok=True)
        file.save(os.path.join(save_dir, unique_name))
        return unique_name
    return None

@bp.route('/')
@login_required
def index():
    try:
        # Filtre parametrelerini al
        arsiv_dahil = request.args.get('arsiv_dahil', 'false') == 'true'
        yarisma_id = request.args.get('yarisma', type=int)
        durum_id = request.args.get('durum', type=int)
        alan_id = request.args.get('alan', type=int)
        arama = request.args.get('arama', '')
        
        # Sorgu başlangıcı
        query = Proje.query
        
        # Arşiv filtresi
        if not arsiv_dahil:
            query = query.filter_by(arsivlendi=False)
        
        # Yetki filtresi
        if not current_user.is_admin():
            query = query.filter_by(kaydeden_id=current_user.id)
        
        # Yarışma filtresi
        if yarisma_id:
            query = query.filter_by(yarisma_id=yarisma_id)
        
        # Durum filtresi
        if durum_id:
            query = query.filter_by(durum_id=durum_id)
        
        # Alan filtresi
        if alan_id:
            query = query.filter_by(proje_alani=alan_id)
        
        # Arama filtresi
        if arama:
            query = query.filter(
                (Proje.proje_adi.contains(arama)) | 
                (Proje.danisman_ogretmen.contains(arama)) | 
                (Proje.proje_kodu.contains(arama))
            )
        
        # Sıralama
        projeler = query.order_by(Proje.basvuru_tarihi.desc()).all()
        
        # Filtreler için veriler
        yarismalar = Yarisma.query.filter_by(aktif=True, arsivlendi=False).all()
        durumlar = ProjeDurum.query.order_by(ProjeDurum.sira).all()
        alanlar = ProjeAlani.query.filter_by(aktif=True).all()
        
        return render_template('projeler/listesi.html', 
                             projeler=projeler,
                             yarismalar=yarismalar,
                             durumlar=durumlar,
                             alanlar=alanlar,
                             arsiv_dahil=arsiv_dahil,
                             secili_yarisma=yarisma_id,
                             secili_durum=durum_id,
                             secili_alan=alan_id,
                             arama=arama)
    except Exception as e:
        db.session.rollback()
        flash(f'Liste yüklenirken hata oluştu: {str(e)}', 'danger')
        return render_template('projeler/listesi.html', 
                             projeler=[], 
                             yarismalar=[], 
                             durumlar=[], 
                             alanlar=[],
                             arsiv_dahil=False,
                             secili_yarisma=None,
                             secili_durum=None,
                             secili_alan=None,
                             arama='')

@bp.route('/ekle', methods=['GET', 'POST'])
@login_required
def ekle():
    if request.method == 'POST':
        try:
            yil = datetime.now().strftime('%Y')
            son_proje = Proje.query.filter(Proje.proje_kodu.like(f'PRJ{yil}%')).order_by(Proje.proje_kodu.desc()).first()
            
            if son_proje and son_proje.proje_kodu:
                match = re.search(r'(\d+)$', son_proje.proje_kodu)
                son_sayi = int(match.group(1)) if match else 0
                yeni_sayi = son_sayi + 1
            else:
                yeni_sayi = 1
            
            proje_kodu = f'PRJ{yil}{yeni_sayi:04d}'
            
            # Dosya yüklemeleri
            proje_dosyasi = save_upload_file(request.files.get('proje_dosyasi'), 'projeler')
            rapor_dosyasi = save_upload_file(request.files.get('rapor_dosyasi'), 'raporlar')
            sunum_dosyasi = save_upload_file(request.files.get('sunum_dosyasi'), 'sunumlar')
            
            ek_dosyalar = []
            if 'ek_dosyalar' in request.files:
                for file in request.files.getlist('ek_dosyalar'):
                    if file and file.filename:
                        dosya_adi = save_upload_file(file, 'ekler')
                        if dosya_adi:
                            ek_dosyalar.append(dosya_adi)
            
            # Eğitim yılı ve kurum bilgilerini al
            egitim_yili_id = request.form.get('egitim_yili_id')
            kurum_id = request.form.get('kurum_id')
            
            yeni_proje = Proje(
                proje_kodu=proje_kodu,
                proje_adi=request.form.get('proje_adi'),
                baslangic_tarihi=datetime.strptime(request.form.get('baslangic_tarihi'), '%Y-%m-%d'),
                danisman_ogretmen=request.form.get('danisman_ogretmen'),
                yarisma_id=int(request.form.get('yarisma_id')),
                proje_alani=request.form.get('proje_alani') or None,
                durum_id=int(request.form.get('durum_id', 1)),
                ozet=request.form.get('ozet'),
                notlar=request.form.get('notlar'),
                kaydeden_id=current_user.id,
                proje_dosyasi=proje_dosyasi,
                rapor_dosyasi=rapor_dosyasi,
                sunum_dosyasi=sunum_dosyasi,
                ek_dosyalar=','.join(ek_dosyalar) if ek_dosyalar else None,
                egitim_yili_id=int(egitim_yili_id) if egitim_yili_id and egitim_yili_id.isdigit() else None,
                kurum_id=int(kurum_id) if kurum_id and kurum_id.isdigit() else None
            )
            
            db.session.add(yeni_proje)
            db.session.flush()
            
            ogrenci_sayisi = int(request.form.get('ogrenci_sayisi', 0))
            for i in range(1, ogrenci_sayisi + 1):
                ad = request.form.get(f'ogrenci_ad_{i}')
                soyad = request.form.get(f'ogrenci_soyad_{i}')
                if ad and soyad:
                    ogrenci = Ogrenci(
                        ad=ad, 
                        soyad=soyad,
                        sinif=request.form.get(f'ogrenci_sinif_{i}', ''),
                        numara=request.form.get(f'ogrenci_no_{i}', ''),
                        email=request.form.get(f'ogrenci_email_{i}', ''),
                        telefon=request.form.get(f'ogrenci_tel_{i}', ''),
                        proje_id=yeni_proje.id
                    )
                    db.session.add(ogrenci)
            
            db.session.commit()
            
            dosya_mesaji = []
            if proje_dosyasi: dosya_mesaji.append('Proje dosyası')
            if rapor_dosyasi: dosya_mesaji.append('Rapor')
            if sunum_dosyasi: dosya_mesaji.append('Sunum')
            if ek_dosyalar: dosya_mesaji.append(f"{len(ek_dosyalar)} ek dosya")
            
            mesaj = f'Proje başarıyla eklendi! Proje Kodu: {proje_kodu}'
            if dosya_mesaji:
                mesaj += f' | Yüklenen: {", ".join(dosya_mesaji)}'
            
            flash(mesaj, 'success')
            return redirect(url_for('projeler.detay', id=yeni_proje.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata oluştu: {str(e)}', 'danger')
    
    # GET isteği için form verilerini hazırla
    yarismalar = Yarisma.query.filter_by(aktif=True, arsivlendi=False).all()
    proje_alanlari = ProjeAlani.query.filter_by(aktif=True).all()
    durumlar = ProjeDurum.query.order_by(ProjeDurum.sira).all()
    egitim_yillari = EgitimYili.query.order_by(EgitimYili.yil.desc()).all()
    
    # KURUMLAR: Varsayılan (aktif) en üstte, sonra diğerleri alfabetik
    kurumlar = Kurum.query.order_by(Kurum.aktif.desc(), Kurum.ad.asc()).all()
    
    return render_template('projeler/ekle.html',
                         yarismalar=yarismalar,
                         proje_alanlari=proje_alanlari,
                         durumlar=durumlar,
                         egitim_yillari=egitim_yillari,
                         kurumlar=kurumlar)

@bp.route('/<int:id>')
@login_required
def detay(id):
    try:
        proje = Proje.query.get_or_404(id)
        if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
            flash('Bu projeyi görüntüleme yetkiniz yok!', 'danger')
            return redirect(url_for('projeler.index'))
        
        if current_user.is_admin():
            proje_gorusmeleri = Gorusme.query.filter_by(proje_id=id, arsivlendi=False).order_by(Gorusme.tarih.desc()).all()
        else:
            proje_gorusmeleri = Gorusme.query.filter_by(proje_id=id, kaydeden_id=current_user.id, arsivlendi=False).order_by(Gorusme.tarih.desc()).all()
        
        return render_template('projeler/detay.html', proje=proje, proje_gorusmeleri=proje_gorusmeleri)
    except Exception as e:
        db.session.rollback()
        flash(f'Proje detayı yüklenirken hata oluştu: {str(e)}', 'danger')
        return redirect(url_for('projeler.index'))

@bp.route('/<int:id>/duzenle', methods=['GET', 'POST'])
@login_required
def duzenle(id):
    proje = Proje.query.get_or_404(id)
    if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
        flash('Bu projeyi düzenleme yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.index'))
    
    if request.method == 'POST':
        try:
            proje.proje_adi = request.form.get('proje_adi')
            proje.baslangic_tarihi = datetime.strptime(request.form.get('baslangic_tarihi'), '%Y-%m-%d')
            proje.danisman_ogretmen = request.form.get('danisman_ogretmen')
            proje.yarisma_id = int(request.form.get('yarisma_id'))
            proje.proje_alani = request.form.get('proje_alani') or None
            proje.durum_id = int(request.form.get('durum_id'))
            proje.ozet = request.form.get('ozet')
            proje.notlar = request.form.get('notlar')
            
            # Eğitim yılı ve kurum güncelleme
            egitim_yili_id = request.form.get('egitim_yili_id')
            kurum_id = request.form.get('kurum_id')
            proje.egitim_yili_id = int(egitim_yili_id) if egitim_yili_id and egitim_yili_id.isdigit() else None
            proje.kurum_id = int(kurum_id) if kurum_id and kurum_id.isdigit() else None
            
            # Dosya güncellemeleri
            yeni_proje_dosyasi = save_upload_file(request.files.get('proje_dosyasi'), 'projeler')
            if yeni_proje_dosyasi:
                if proje.proje_dosyasi:
                    eski = os.path.join(current_app.config['UPLOAD_FOLDER'], 'projeler', proje.proje_dosyasi)
                    if os.path.exists(eski):
                        os.remove(eski)
                proje.proje_dosyasi = yeni_proje_dosyasi
            
            yeni_rapor = save_upload_file(request.files.get('rapor_dosyasi'), 'raporlar')
            if yeni_rapor:
                if proje.rapor_dosyasi:
                    eski = os.path.join(current_app.config['UPLOAD_FOLDER'], 'raporlar', proje.rapor_dosyasi)
                    if os.path.exists(eski):
                        os.remove(eski)
                proje.rapor_dosyasi = yeni_rapor
            
            yeni_sunum = save_upload_file(request.files.get('sunum_dosyasi'), 'sunumlar')
            if yeni_sunum:
                if proje.sunum_dosyasi:
                    eski = os.path.join(current_app.config['UPLOAD_FOLDER'], 'sunumlar', proje.sunum_dosyasi)
                    if os.path.exists(eski):
                        os.remove(eski)
                proje.sunum_dosyasi = yeni_sunum
            
            db.session.commit()
            flash('Proje başarıyla güncellendi!', 'success')
            return redirect(url_for('projeler.detay', id=proje.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Hata oluştu: {str(e)}', 'danger')
    
    # GET isteği için form verilerini hazırla
    yarismalar = Yarisma.query.filter_by(aktif=True, arsivlendi=False).all()
    proje_alanlari = ProjeAlani.query.filter_by(aktif=True).all()
    durumlar = ProjeDurum.query.order_by(ProjeDurum.sira).all()
    egitim_yillari = EgitimYili.query.order_by(EgitimYili.yil.desc()).all()
    
    # KURUMLAR: Varsayılan (aktif) en üstte, sonra diğerleri alfabetik
    kurumlar = Kurum.query.order_by(Kurum.aktif.desc(), Kurum.ad.asc()).all()
    
    return render_template('projeler/duzenle.html',
                         proje=proje,
                         yarismalar=yarismalar,
                         proje_alanlari=proje_alanlari,
                         durumlar=durumlar,
                         egitim_yillari=egitim_yillari,
                         kurumlar=kurumlar)

@bp.route('/<int:id>/sil', methods=['POST'])
@login_required
def sil(id):
    proje = Proje.query.get_or_404(id)
    if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
        flash('Bu projeyi silme yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.detay', id=id))
    
    try:
        # Dosyaları sil
        for dosya_turu, klasor in [('proje_dosyasi', 'projeler'), ('rapor_dosyasi', 'raporlar'), ('sunum_dosyasi', 'sunumlar')]:
            dosya = getattr(proje, dosya_turu)
            if dosya:
                dosya_yolu = os.path.join(current_app.config['UPLOAD_FOLDER'], klasor, dosya)
                if os.path.exists(dosya_yolu):
                    os.remove(dosya_yolu)
        
        if proje.ek_dosyalar:
            for dosya in proje.ek_dosyalar.split(','):
                dosya_yolu = os.path.join(current_app.config['UPLOAD_FOLDER'], 'ekler', dosya)
                if os.path.exists(dosya_yolu):
                    os.remove(dosya_yolu)
        
        db.session.delete(proje)
        db.session.commit()
        flash('Proje başarıyla silindi!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Silme işlemi başarısız: {str(e)}', 'danger')
    
    return redirect(url_for('projeler.index'))

@bp.route('/<int:id>/dosya-indir/<string:tip>')
@login_required
def dosya_indir(id, tip):
    proje = Proje.query.get_or_404(id)
    if not current_user.is_admin() and proje.kaydeden_id != current_user.id:
        flash('Bu dosyayı indirme yetkiniz yok!', 'danger')
        return redirect(url_for('projeler.detay', id=id))
    
    dosya_adi = None
    klasor = ''
    
    if tip == 'proje' and proje.proje_dosyasi:
        dosya_adi = proje.proje_dosyasi
        klasor = 'projeler'
    elif tip == 'rapor' and proje.rapor_dosyasi:
        dosya_adi = proje.rapor_dosyasi
        klasor = 'raporlar'
    elif tip == 'sunum' and proje.sunum_dosyasi:
        dosya_adi = proje.sunum_dosyasi
        klasor = 'sunumlar'
    elif tip == 'ek':
        dosya_adi = request.args.get('dosya')
        klasor = 'ekler'
    
    if dosya_adi and klasor:
        try:
            orijinal_adi = dosya_adi.split('_', 1)[-1] if '_' in dosya_adi else dosya_adi
            return send_from_directory(
                os.path.join(current_app.config['UPLOAD_FOLDER'], klasor),
                dosya_adi,
                as_attachment=True,
                download_name=orijinal_adi
            )
        except Exception as e:
            flash('Dosya bulunamadı!', 'danger')
    
    flash('Dosya bulunamadı!', 'danger')
    return redirect(url_for('projeler.detay', id=id))