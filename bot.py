#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FatherBoardSoft - UI Düzeltme ve Silme Butonları Ekleme Botu
Bu betik:
1. Dashboard yazısını "Veri Ekranı" olarak değiştirir
2. Sağ paneldeki başlık rengini yeşil yapar
3. Proje ve görüşme listelerine silme butonu ekler
"""

import os
import re

PROJE_DIZINI = os.path.join(os.getcwd(), "fatherboardsoft")
if not os.path.exists(PROJE_DIZINI):
    PROJE_DIZINI = os.getcwd()

def update_index_html():
    """index.html dosyasını güncelle - Dashboard yazısını Veri Ekranı yap"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "index.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Dashboard yazısını Veri Ekranı yap
    content = content.replace("<h2><i class=\"bi bi-speedometer2\"></i> Dashboard</h2>", 
                              "<h2 style=\"color: var(--primary);\"><i class=\"bi bi-speedometer2\"></i> Veri Ekranı</h2>")
    content = content.replace("<h2><i class=\"bi bi-speedometer2\"></i> Dashboard</h2>",
                              "<h2 style=\"color: var(--primary);\"><i class=\"bi bi-speedometer2\"></i> Veri Ekranı</h2>")
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    print("✅ index.html güncellendi - 'Veri Ekranı'")

def update_proje_listesi():
    """projeler/listesi.html dosyasına silme butonu ekle"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "projeler", "listesi.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Silme butonunu ekle (eğer yoksa)
    silme_butonu = '''
                                <!-- SİL BUTONU -->
                                {% if current_user.is_admin() or proje.kaydeden_id == current_user.id %}
                                <button type="button" class="btn btn-sm btn-danger" title="Sil" data-bs-toggle="modal" data-bs-target="#silModal{{ proje.id }}">
                                    <i class="bi bi-trash"></i>
                                </button>
                                {% endif %}
'''
    
    # Düzenle butonundan sonra silme butonunu ekle
    if "silModal" not in content:
        # Düzenle butonundan sonra ekle
        content = content.replace('</div>\n                            </div>', silme_butonu + '\n                            </div>\n                            </div>')
        
        # Silme Modal'ını ekle
        sil_modal = '''
                            
                            <!-- Silme Modal -->
                            <div class="modal fade" id="silModal{{ proje.id }}" tabindex="-1">
                                <div class="modal-dialog">
                                    <div class="modal-content">
                                        <div class="modal-header">
                                            <h5 class="modal-title">Proje Sil</h5>
                                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                                        </div>
                                        <div class="modal-body">
                                            <p><strong>{{ proje.proje_kodu }}</strong> kodlu projeyi silmek istediğinize emin misiniz?</p>
                                            <p class="text-danger">Bu işlem geri alınamaz! Proje ile ilişkili tüm öğrenciler ve görüşmeler de silinecektir.</p>
                                        </div>
                                        <div class="modal-footer">
                                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">İptal</button>
                                            <form method="POST" action="{{ url_for('projeler.sil', id=proje.id) }}">
                                                <button type="submit" class="btn btn-danger">Sil</button>
                                            </form>
                                        </div>
                                    </div>
                                </div>
                            </div>
'''
        content = content.replace('{% endfor %}', sil_modal + '\n                    {% endfor %}')
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ projeler/listesi.html - Silme butonu eklendi")
    else:
        print("⚠️ projeler/listesi.html - Silme butonu zaten var")

def update_gorusme_listesi():
    """gorusmeler/listesi.html dosyasına silme butonu ekle"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "gorusmeler", "listesi.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    if "silModal" not in content:
        # Silme butonunu ekle
        silme_butonu = '''
                                {% if current_user.is_admin() or gorusme.kaydeden_id == current_user.id %}
                                <button type="button" class="btn btn-sm btn-danger" title="Sil" data-bs-toggle="modal" data-bs-target="#silModal{{ gorusme.id }}">
                                    <i class="bi bi-trash"></i>
                                </button>
                                {% endif %}
'''
        content = content.replace('</div>\n                        </div>', silme_butonu + '\n                        </div>\n                        </div>')
        
        # Silme Modal'ını ekle
        sil_modal = '''
                            
                            <!-- Silme Modal -->
                            <div class="modal fade" id="silModal{{ gorusme.id }}" tabindex="-1">
                                <div class="modal-dialog">
                                    <div class="modal-content">
                                        <div class="modal-header">
                                            <h5 class="modal-title">Görüşme Sil</h5>
                                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                                        </div>
                                        <div class="modal-body">
                                            <p><strong>{{ gorusme.gorusme_kodu }}</strong> kodlu görüşmeyi silmek istediğinize emin misiniz?</p>
                                            <p class="text-danger">Bu işlem geri alınamaz!</p>
                                        </div>
                                        <div class="modal-footer">
                                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">İptal</button>
                                            <form method="POST" action="{{ url_for('gorusmeler.sil', id=gorusme.id) }}">
                                                <button type="submit" class="btn btn-danger">Sil</button>
                                            </form>
                                        </div>
                                    </div>
                                </div>
                            </div>
'''
        content = content.replace('{% endfor %}', sil_modal + '\n                    {% endfor %}')
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ gorusmeler/listesi.html - Silme butonu eklendi")
    else:
        print("⚠️ gorusmeler/listesi.html - Silme butonu zaten var")

def update_proje_detay():
    """projeler/detay.html dosyasına silme butonu ekle"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "projeler", "detay.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    if "silModal" not in content and "proje_sil" not in content:
        # Silme butonunu düzenle butonunun yanına ekle
        silme_bolumu = '''
        <!-- Sil Butonu -->
        {% if current_user.is_admin() or proje.kaydeden_id == current_user.id %}
        <button type="button" class="btn btn-danger" data-bs-toggle="modal" data-bs-target="#silModal">
            <i class="bi bi-trash"></i> Sil
        </button>
        {% endif %}
'''
        content = content.replace('{% endif %}', '{% endif %}\n        ' + silme_bolumu)
        
        # Silme Modal'ını ekle
        sil_modal = '''
<!-- Silme Modal -->
<div class="modal fade" id="silModal" tabindex="-1">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">Proje Sil</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <p><strong>{{ proje.proje_kodu }}</strong> kodlu projeyi silmek istediğinize emin misiniz?</p>
                <p class="text-danger">Bu işlem geri alınamaz! Proje ile ilişkili tüm öğrenciler, görüşmeler ve dosyalar silinecektir.</p>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">İptal</button>
                <form method="POST" action="{{ url_for('projeler.sil', id=proje.id) }}">
                    <button type="submit" class="btn btn-danger">Sil</button>
                </form>
            </div>
        </div>
    </div>
</div>
'''
        content = content.replace('{% endblock %}', sil_modal + '\n{% endblock %}')
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ projeler/detay.html - Silme butonu eklendi")
    else:
        print("⚠️ projeler/detay.html - Silme butonu zaten var")

def update_gorusme_detay():
    """gorusmeler/detay.html dosyasına silme butonu ekle"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "gorusmeler", "detay.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    if "silModal" not in content:
        # Silme butonunu ekle
        silme_butonu = '''
        <!-- Sil Butonu -->
        {% if current_user.is_admin() or gorusme.kaydeden_id == current_user.id %}
        <button type="button" class="btn btn-danger" data-bs-toggle="modal" data-bs-target="#silModal">
            <i class="bi bi-trash"></i> Sil
        </button>
        {% endif %}
'''
        content = content.replace('{% endif %}', '{% endif %}\n        ' + silme_butonu)
        
        # Silme Modal'ını ekle
        sil_modal = '''
<!-- Silme Modal -->
<div class="modal fade" id="silModal" tabindex="-1">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">Görüşme Sil</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <p><strong>{{ gorusme.gorusme_kodu }}</strong> kodlu görüşmeyi silmek istediğinize emin misiniz?</p>
                <p class="text-danger">Bu işlem geri alınamaz!</p>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">İptal</button>
                <form method="POST" action="{{ url_for('gorusmeler.sil', id=gorusme.id) }}">
                    <button type="submit" class="btn btn-danger">Sil</button>
                </form>
            </div>
        </div>
    </div>
</div>
'''
        content = content.replace('{% endblock %}', sil_modal + '\n{% endblock %}')
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ gorusmeler/detay.html - Silme butonu eklendi")
    else:
        print("⚠️ gorusmeler/detay.html - Silme butonu zaten var")

def update_base_css():
    """base.html'de başlık rengini yeşil yap"""
    file_path = os.path.join(PROJE_DIZINI, "templates", "base.html")
    
    if not os.path.exists(file_path):
        print(f"❌ Dosya bulunamadı: {file_path}")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Sayfa başlıkları için yeşil renk
    if "page-title-green" not in content:
        # CSS'e ekle
        css_ekle = """
        /* Sayfa başlıkları için yeşil renk */
        .page-title {
            color: var(--primary);
        }
        h2, h3 {
            color: var(--dark);
        }
        .content h2, .content h3 {
            color: var(--dark);
        }
"""
        content = content.replace("</style>", css_ekle + "\n    </style>")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print("✅ base.html - CSS güncellendi")
    else:
        print("⚠️ base.html - CSS zaten güncel")

def run():
    print("=" * 60)
    print("FatherBoardSoft - UI Düzeltme ve Silme Butonları Ekleme Botu")
    print("=" * 60)
    
    update_index_html()
    update_proje_listesi()
    update_gorusme_listesi()
    update_proje_detay()
    update_gorusme_detay()
    update_base_css()
    
    print("\n" + "=" * 60)
    print("İŞLEM TAMAMLANDI!")
    print("=" * 60)
    print("\nYapılan değişiklikler:")
    print("1. 'Dashboard' yazısı → 'Veri Ekranı' olarak değiştirildi")
    print("2. Proje listesine silme butonu eklendi")
    print("3. Görüşme listesine silme butonu eklendi")
    print("4. Proje detay sayfasına silme butonu eklendi")
    print("5. Görüşme detay sayfasına silme butonu eklendi")
    print("\nUygulamayı yeniden başlatın: python app.py")
    print("=" * 60)

if __name__ == "__main__":
    run()