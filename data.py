#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FatherBoardSoft - Test Verileri Ekleme Botu
Bu betik, sisteme rastgele test verileri ekler.
Çalıştırmak için: python seed_data.py
"""

import os
import sys
import random
import datetime
from datetime import timedelta

# Proje dizinini ekle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Flask uygulamasını başlat
from app import app, db
from models.user import User
from models.proje import ProjeAlani, ProjeDurum, EgitimYili, Kurum, Ogrenci, Proje
from models.yarisma import YarismaAlani, Yarisma
from models.gorusme import GorusmeTuru, Gorusme
from models.arsiv import ArsivKaydi

# Rastgele veri listeleri
KULLANICI_ADLARI = ['ahmet_yilmaz', 'mehmet_demir', 'ayse_kaya', 'fatma_celik', 'ali_ozturk',
                    'zeynep_aksoy', 'mustafa_korkmaz', 'elif_yildiz', 'burak_sahin', 'seda_arslan',
                    'emre_yilmaz', 'canan_demir', 'merve_kaya', 'yunus_celik', 'busra_ozturk']

AD_SOYADLAR = ['Ahmet Yılmaz', 'Mehmet Demir', 'Ayşe Kaya', 'Fatma Çelik', 'Ali Öztürk',
               'Zeynep Aksoy', 'Mustafa Korkmaz', 'Elif Yıldız', 'Burak Şahin', 'Seda Arslan',
               'Emre Yılmaz', 'Canan Demir', 'Merve Kaya', 'Yunus Çelik', 'Büşra Öztürk']

EMAIL_DOMAINLERI = ['gmail.com', 'hotmail.com', 'yahoo.com', 'okul.edu.tr', 'meb.k12.tr']

PROJE_ADLARI = [
    'Yapay Zeka ile Görüntü Tanıma', 'Nesnelerin İnterneti Uygulaması', 'Mobil Sağlık Takip Sistemi',
    'Akıllı Tarım Sistemi', 'E-Ticaret Otomasyonu', 'Okul Yönetim Sistemi', 'Kütüphane Otomasyonu',
    'Restoran Rezervasyon Sistemi', 'Spor Salonu Takip Sistemi', 'Online Sınav Platformu',
    'Dijital Pazarlama Analizi', 'Blok Zincir Tabanlı Oylama', 'Sesli Asistan Uygulaması',
    'Güneş Enerjisi Takip Sistemi', 'Akıllı Ev Otomasyonu', 'Siber Güvenlik Analizi',
    'Veri Madenciliği ile Tahmin', 'Robotik Kol Kontrolü', 'Drone Navigasyon Sistemi',
    'Sanal Gerçeklik Eğitimi', 'Artırılmış Gerçeklik Uygulaması', 'Yüz Tanıma Sistemi'
]

DANISMANLAR = [
    'Dr. Ali Yılmaz', 'Prof. Dr. Ayşe Demir', 'Doç. Dr. Mehmet Kaya', 'Dr. Zeynep Çelik',
    'Prof. Dr. Mustafa Öztürk', 'Dr. Elif Şahin', 'Doç. Dr. Burak Aksoy', 'Dr. Seda Yıldız'
]

SINIFLAR = ['9-A', '9-B', '9-C', '10-A', '10-B', '10-C', '11-A', '11-B', '11-C', '12-A', '12-B', '12-C']

# Yarışma alanları
YARISMA_ALANLARI = ['TÜBİTAK Lise', 'TÜBİTAK Ortaokul', 'TEKNOFEST', 'MEB Projeleri', 'Uluslararası Bilim Olimpiyatları']

YARISMA_TURLARI = ['Ulusal', 'Uluslararası', 'Bölgesel', 'Yerel']

GORUSME_KONULARI = [
    'Proje başvuru süreci', 'Teknik destek talebi', 'Proje ilerleme raporu', 'Danışman toplantısı',
    'Ön değerlendirme', 'Final değerlendirmesi', 'Mentorlük görüşmesi', 'Proje sunumu hazırlığı',
    'Raporlama süreci', 'Bütçe planlaması', 'Zaman yönetimi', 'Ekip çalışması'
]

def random_date(start_year=2022, end_year=2025):
    """Rastgele tarih oluştur"""
    start = datetime.date(start_year, 1, 1)
    end = datetime.date(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + datetime.timedelta(days=random_days)

def random_datetime():
    """Rastgele datetime oluştur"""
    date = random_date()
    hour = random.randint(9, 17)
    minute = random.choice([0, 15, 30, 45])
    return datetime.datetime(date.year, date.month, date.day, hour, minute)

def random_email(ad_soyad):
    """Rastgele email oluştur"""
    name_part = ad_soyad.lower().replace(' ', '.').replace('ö', 'o').replace('ü', 'u').replace('ı', 'i').replace('ş', 's').replace('ğ', 'g').replace('ç', 'c')
    if '.' in name_part:
        name_part = name_part.split('.')[0] + '.' + name_part.split('.')[-1]
    return f"{name_part}@{random.choice(EMAIL_DOMAINLERI)}"

def random_telefon():
    """Rastgele telefon numarası oluştur"""
    return f"05{random.randint(10, 99)} {random.randint(100, 999)} {random.randint(10, 99)} {random.randint(10, 99)}"

def clear_database():
    """Veritabanını temizle (sadece test verileri için)"""
    print("\n📁 Mevcut veriler temizleniyor...")
    
    try:
        # Önce ilişkili tabloları temizle
        Gorusme.query.delete()
        Ogrenci.query.delete()
        Proje.query.delete()
        Yarisma.query.delete()
        Kurum.query.delete()
        EgitimYili.query.delete()
        ArsivKaydi.query.delete()
        
        db.session.commit()
        print("✅ Veritabanı temizlendi.")
    except Exception as e:
        db.session.rollback()
        print(f"⚠️ Temizlik sırasında hata: {e}")

def create_base_data():
    """Temel verileri oluştur (sabit tablolar)"""
    print("\n📁 Temel veriler oluşturuluyor...")
    
    try:
        # Proje Alanları
        if ProjeAlani.query.count() == 0:
            alanlar = ['Fizik', 'Kimya', 'Biyoloji', 'Matematik', 'Bilgisayar', 'Robotik', 'Sosyal Bilimler', 'Edebiyat', 'Tarih', 'Coğrafya']
            for i, a in enumerate(alanlar):
                db.session.add(ProjeAlani(ad=a, aktif=True, sira=i+1))
            print(f"  ✅ {len(alanlar)} proje alanı eklendi")
        
        # Proje Durumları
        if ProjeDurum.query.count() == 0:
            durumlar = [
                ProjeDurum(ad='Başvuru Alındı', renk='info', sira=1),
                ProjeDurum(ad='Ön Değerlendirme', renk='primary', sira=2),
                ProjeDurum(ad='Değerlendirmede', renk='warning', sira=3),
                ProjeDurum(ad='Kabul Edildi', renk='success', sira=4),
                ProjeDurum(ad='Reddedildi', renk='danger', sira=5),
                ProjeDurum(ad='Tamamlandı', renk='secondary', sira=6)
            ]
            for d in durumlar:
                db.session.add(d)
            print(f"  ✅ {len(durumlar)} proje durumu eklendi")
        
        # Yarışma Alanları
        if YarismaAlani.query.count() == 0:
            for i, a in enumerate(YARISMA_ALANLARI):
                db.session.add(YarismaAlani(ad=a, aktif=True, sira=i+1))
            print(f"  ✅ {len(YARISMA_ALANLARI)} yarışma alanı eklendi")
        
        # Görüşme Türleri
        if GorusmeTuru.query.count() == 0:
            turler = ['Proje Görüşmesi', 'Ön Değerlendirme', 'Teknik Görüşme', 'Final Değerlendirme', 'Danışmanlık', 'Mentorlük']
            for i, t in enumerate(turler):
                db.session.add(GorusmeTuru(ad=t, aktif=True, sira=i+1))
            print(f"  ✅ {len(turler)} görüşme türü eklendi")
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_egitim_yillari():
    """Eğitim yılları oluştur"""
    print("\n📁 Eğitim yılları oluşturuluyor...")
    
    try:
        yillar = [
            {'yil': '2020-2021', 'baslangic': '2020-09-01', 'bitis': '2021-06-15', 'aktif': False},
            {'yil': '2021-2022', 'baslangic': '2021-09-01', 'bitis': '2022-06-15', 'aktif': False},
            {'yil': '2022-2023', 'baslangic': '2022-09-01', 'bitis': '2023-06-15', 'aktif': False},
            {'yil': '2023-2024', 'baslangic': '2023-09-01', 'bitis': '2024-06-15', 'aktif': True},
            {'yil': '2024-2025', 'baslangic': '2024-09-01', 'bitis': '2025-06-15', 'aktif': False},
        ]
        
        for y in yillar:
            if not EgitimYili.query.filter_by(yil=y['yil']).first():
                egitim = EgitimYili(
                    yil=y['yil'],
                    baslangic_tarihi=datetime.datetime.strptime(y['baslangic'], '%Y-%m-%d'),
                    bitis_tarihi=datetime.datetime.strptime(y['bitis'], '%Y-%m-%d'),
                    aciklama=f"{y['yil']} eğitim öğretim yılı",
                    aktif=y['aktif']
                )
                db.session.add(egitim)
        
        db.session.commit()
        print(f"  ✅ {len(yillar)} eğitim yılı eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_kurumlar():
    """Kurumlar oluştur"""
    print("\n📁 Kurumlar oluşturuluyor...")
    
    try:
        kurumlar = [
            {'ad': 'Ankara Fen Lisesi', 'kisa_ad': 'AFL', 'ilce': 'Çankaya', 'sehir': 'Ankara'},
            {'ad': 'İstanbul Atatürk Fen Lisesi', 'kisa_ad': 'İAFL', 'ilce': 'Kadıköy', 'sehir': 'İstanbul'},
            {'ad': 'İzmir Fen Lisesi', 'kisa_ad': 'İFL', 'ilce': 'Bornova', 'sehir': 'İzmir'},
            {'ad': 'Bursa Tofaş Fen Lisesi', 'kisa_ad': 'BTFL', 'ilce': 'Nilüfer', 'sehir': 'Bursa'},
            {'ad': 'Antalya Fen Lisesi', 'kisa_ad': 'AFL', 'ilce': 'Muratpaşa', 'sehir': 'Antalya'},
            {'ad': 'Konya Meram Fen Lisesi', 'kisa_ad': 'KMFL', 'ilce': 'Meram', 'sehir': 'Konya'},
            {'ad': 'Adana Fen Lisesi', 'kisa_ad': 'AFL', 'ilce': 'Seyhan', 'sehir': 'Adana'},
            {'ad': 'Gaziantep Fen Lisesi', 'kisa_ad': 'GFL', 'ilce': 'Şehitkamil', 'sehir': 'Gaziantep'},
        ]
        
        for k in kurumlar:
            if not Kurum.query.filter_by(ad=k['ad']).first():
                kurum = Kurum(
                    ad=k['ad'],
                    kisa_ad=k['kisa_ad'],
                    adres=f"{k['ilce']}, {k['sehir']}",
                    telefon=random_telefon(),
                    email=f"info@{k['kisa_ad'].lower()}.k12.tr",
                    website=f"www.{k['kisa_ad'].lower()}.k12.tr",
                    yetkili=random.choice(AD_SOYADLAR),
                    aktif=(k['ad'] == 'Ankara Fen Lisesi')
                )
                db.session.add(kurum)
        
        db.session.commit()
        print(f"  ✅ {len(kurumlar)} kurum eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_yarismalar():
    """Yarışmalar oluştur"""
    print("\n📁 Yarışmalar oluşturuluyor...")
    
    try:
        alanlar = YarismaAlani.query.all()
        yarismalar = []
        
        for i in range(15):
            alan = random.choice(alanlar) if alanlar else None
            if not alan:
                continue
            start_date = random_date(2023, 2024)
            end_date = start_date + timedelta(days=random.randint(30, 180))
            last_date = start_date + timedelta(days=random.randint(15, 60))
            
            yarisma = Yarisma(
                ad=f"{random.choice(YARISMA_ALANLARI)} {random.randint(1, 30)}. Proje Yarışması",
                alan_id=alan.id,
                tur=random.choice(YARISMA_TURLARI),
                baslangic_tarihi=start_date,
                bitis_tarihi=end_date,
                son_basvuru_tarihi=last_date,
                degerlendirme_tarihi=last_date + timedelta(days=random.randint(7, 30)),
                sonuc_tarihi=end_date - timedelta(days=random.randint(7, 14)),
                aciklama=f"Bu yarışma {alan.ad} alanında düzenlenmektedir. Tüm okullarımız davetlidir.",
                aktif=random.choice([True, True, False])
            )
            yarismalar.append(yarisma)
            db.session.add(yarisma)
        
        db.session.commit()
        print(f"  ✅ {len(yarismalar)} yarışma eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_projeler():
    """Projeler oluştur"""
    print("\n📁 Projeler oluşturuluyor...")
    
    try:
        yarismalar = Yarisma.query.filter_by(aktif=True).all()
        alanlar = ProjeAlani.query.filter_by(aktif=True).all()
        durumlar = ProjeDurum.query.all()
        egitim_yillari = EgitimYili.query.all()
        kurumlar = Kurum.query.all()
        kullanicilar = User.query.all()
        
        if not kullanicilar:
            print("  ⚠ Kullanıcı bulunamadı! Önce kullanıcıları oluşturun.")
            return []
        
        projeler = []
        
        for i in range(50):
            yarisma = random.choice(yarismalar) if yarismalar else None
            alan = random.choice(alanlar) if alanlar else None
            durum = random.choice(durumlar) if durumlar else None
            egitim_yili = random.choice(egitim_yillari) if egitim_yillari else None
            kurum = random.choice(kurumlar) if kurumlar else None
            kullanici = random.choice(kullanicilar)
            
            start_date = random_date(2023, 2024)
            
            proje = Proje(
                proje_kodu=f"PRJ{2024}{i+1:04d}",
                proje_adi=random.choice(PROJE_ADLARI),
                baslangic_tarihi=start_date,
                danisman_ogretmen=random.choice(DANISMANLAR),
                yarisma_id=yarisma.id if yarisma else None,
                proje_alani=alan.id if alan else None,
                durum_id=durum.id if durum else 1,
                ozet=f"Bu proje {random.choice(PROJE_ADLARI)} konusunda geliştirilmiştir. Amacı sektöre yenilik getirmektir.",
                notlar=f"Proje notları: Başarılı bir şekilde ilerlemektedir. {random.randint(1, 10)}. hafta raporu hazırlandı.",
                egitim_yili_id=egitim_yili.id if egitim_yili else None,
                kurum_id=kurum.id if kurum else None,
                kaydeden_id=kullanici.id,
                donem=random.choice(['Güz', 'Bahar', 'Yaz']),
                arsivlendi=random.choice([False, False, False, True])  # %25 arşivlendi
            )
            
            if random.choice([True, False]):
                proje.bitis_tarihi = start_date + timedelta(days=random.randint(60, 180))
            
            projeler.append(proje)
            db.session.add(proje)
        
        db.session.commit()
        print(f"  ✅ {len(projeler)} proje eklendi")
        return projelesatır
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")
        return []

def create_ogrenciler(projeler):
    """Öğrenciler oluştur"""
    print("\n📁 Öğrenciler oluşturuluyor...")
    
    try:
        ogrenci_sayisi = 0
        
        for proje in projeler:
            ogrenci_adet = random.randint(1, 4)
            
            for j in range(ogrenci_adet):
                ad_soyad = random.choice(AD_SOYADLAR)
                ad, soyad = ad_soyad.split() if ' ' in ad_soyad else (ad_soyad, 'Öğrenci')
                
                ogrenci = Ogrenci(
                    ad=ad,
                    soyad=soyad,
                    sinif=random.choice(SINIFLAR),
                    numara=f"{random.randint(100, 999)}",
                    email=random_email(ad_soyad),
                    telefon=random_telefon(),
                    proje_id=proje.id
                )
                db.session.add(ogrenci)
                ogrenci_sayisi += 1
        
        db.session.commit()
        print(f"  ✅ {ogrenci_sayisi} öğrenci eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_gorusmeler(projeler):
    """Görüşmeler oluştur"""
    print("\n📁 Görüşmeler oluşturuluyor...")
    
    try:
        gorusme_turleri = GorusmeTuru.query.all()
        kullanicilar = User.query.all()
        gorusme_sayisi = 0
        
        for proje in projeler:
            gorusme_adet = random.randint(0, 5)
            
            for _ in range(gorusme_adet):
                tur = random.choice(gorusme_turleri) if gorusme_turleri else None
                kullanici = random.choice(kullanicilar) if kullanicilar else None
                ad_soyad = random.choice(AD_SOYADLAR)
                ad, soyad = ad_soyad.split() if ' ' in ad_soyad else (ad_soyad, '')
                yil = random.randint(2023, 2024)
                
                gorusme = Gorusme(
                    gorusme_kodu=f"GOR{yil}{gorusme_sayisi+1:04d}",
                    tarih=random_datetime(),
                    konu=random.choice(GORUSME_KONULARI),
                    notlar=f"Görüşme notları: {random.choice(['Proje iyi ilerliyor', 'Sorunlar var', 'Destek gerekiyor', 'Başvuru tamamlandı', 'Değerlendirme aşamasında'])}",
                    sonraki_adimlar=f"Bir sonraki görüşme {random.randint(7, 30)} gün sonra yapılacak.",
                    katilimcilar=f"{ad_soyad}, {proje.danisman_ogretmen}",
                    gorusulen_adi=ad,
                    gorusulen_soyadi=soyad,
                    gorusulen_email=random_email(ad_soyad),
                    gorusulen_telefon=random_telefon(),
                    gorusulen_kurum=random.choice(['Ankara Fen Lisesi', 'İstanbul Atatürk Fen Lisesi', 'İzmir Fen Lisesi']),
                    gorusulen_unvan=random.choice(['Öğrenci', 'Öğretmen', 'Danışman', 'Müdür Yardımcısı']),
                    tur_id=tur.id if tur else None,
                    proje_id=proje.id,
                    kaydeden_id=kullanici.id if kullanici else None,
                    arsivlendi=random.choice([False, False, False, True])
                )
                db.session.add(gorusme)
                gorusme_sayisi += 1
        
        db.session.commit()
        print(f"  ✅ {gorusme_sayisi} görüşme eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def create_arsiv_loglari():
    """Arşiv logları oluştur"""
    print("\n📁 Arşiv logları oluşturuluyor...")
    
    try:
        arsivlenen_projeler = Proje.query.filter_by(arsivlendi=True).all()
        arsivlenen_gorusmeler = Gorusme.query.filter_by(arsivlendi=True).all()
        kullanicilar = User.query.all()
        
        log_sayisi = 0
        
        for proje in arsivlenen_projeler:
            log = ArsivKaydi(
                kayit_turu='proje',
                kayit_id=proje.id,
                kayit_adi=proje.proje_kodu,
                islem='arsivlendi',
                aciklama=random.choice(['Proje tamamlandı', 'Proje iptal edildi', 'Zaman aşımı', 'Öğrenci mezun oldu']),
                yapan_id=random.choice(kullanicilar).id if kullanicilar else None
            )
            db.session.add(log)
            log_sayisi += 1
        
        for gorusme in arsivlenen_gorusmeler:
            log = ArsivKaydi(
                kayit_turu='gorusme',
                kayit_id=gorusme.id,
                kayit_adi=gorusme.gorusme_kodu,
                islem='arsivlendi',
                aciklama='Görüşme tamamlandı',
                yapan_id=random.choice(kullanicilar).id if kullanicilar else None
            )
            db.session.add(log)
            log_sayisi += 1
        
        db.session.commit()
        print(f"  ✅ {log_sayisi} arşiv logu eklendi")
    except Exception as e:
        db.session.rollback()
        print(f"  ⚠️ Hata: {e}")

def print_stats():
    """İstatistikleri göster"""
    print("\n" + "=" * 60)
    print("📊 SİSTEM İSTATİSTİKLERİ")
    print("=" * 60)
    
    print(f"\n👥 Kullanıcılar: {User.query.count()}")
    print(f"📚 Eğitim Yılları: {EgitimYili.query.count()}")
    print(f"🏢 Kurumlar: {Kurum.query.count()}")
    print(f"🏆 Yarışmalar: {Yarisma.query.count()}")
    print(f"📁 Proje Alanları: {ProjeAlani.query.count()}")
    print(f"🏷️ Proje Durumları: {ProjeDurum.query.count()}")
    print(f"💬 Görüşme Türleri: {GorusmeTuru.query.count()}")
    
    aktif_proje = Proje.query.filter_by(arsivlendi=False).count()
    arsiv_proje = Proje.query.filter_by(arsivlendi=True).count()
    print(f"\n📋 Projeler (Toplam): {Proje.query.count()}")
    print(f"   ✅ Aktif: {aktif_proje}")
    print(f"   📦 Arşiv: {arsiv_proje}")
    
    aktif_gorusme = Gorusme.query.filter_by(arsivlendi=False).count()
    arsiv_gorusme = Gorusme.query.filter_by(arsivlendi=True).count()
    print(f"\n💬 Görüşmeler (Toplam): {Gorusme.query.count()}")
    print(f"   ✅ Aktif: {aktif_gorusme}")
    print(f"   📦 Arşiv: {arsiv_gorusme}")
    
    print(f"\n🎓 Öğrenciler: {Ogrenci.query.count()}")
    print(f"📝 Arşiv Logları: {ArsivKaydi.query.count()}")
    
    print("\n" + "=" * 60)

def run():
    """Ana fonksiyon"""
    print("=" * 60)
    print("🎲 FATHERBOARDSOFT - TEST VERİSİ EKLEME BOTU")
    print("=" * 60)
    
    with app.app_context():
        # Veritabanını temizle (opsiyonel)
        cevap = input("\nMevcut verileri temizlemek istiyor musunuz? (e/E için temizler, diğer tüm tuşlar ekleme yapar): ")
        if cevap.lower() == 'e':
            clear_database()
        else:
            print("\n📁 Mevcut veriler korunuyor, sadece yeni veriler eklenecek...")
        
        # Verileri oluştur
        create_base_data()
        create_egitim_yillari()
        create_kurumlar()
        create_yarismalar()
        projeler = create_projeler()
        if projeler:
            create_ogrenciler(projeler)
            create_gorusmeler(projeler)
        create_arsiv_loglari()
        
        # İstatistikleri göster
        print_stats()
        
        print("\n✅ Tüm test verileri başarıyla eklendi!")
        print("\n🔗 Şimdi sistemi test edebilirsiniz:")
        print("   http://localhost:5000/")
        print("   http://localhost:5000/otomasyon")
        print("\n   Giriş bilgileri:")
        print("   Kullanıcı: admin")
        print("   Şifre: admin123")
        print("\n" + "=" * 60)

if __name__ == "__main__":
    run()