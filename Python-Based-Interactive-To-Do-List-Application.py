#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Görev Yönetim Uygulaması (To-Do List)

Özellikler:
 1) Görev İşlemleri: Ekle, Düzenle, Sil, Durum Değiştir
 2) Görev Ayarları: Öncelik, Son Tarih
 3) Görev Görüntüleme: Tüm, Tamamlanan, Bekleyen, Bugün, Gecikmiş, Ara
 4) Sıralama: Öncelik, Son Tarih, Durum, Etiket, Açıklama
 5) Tamamlananları Temizle

"""
import json
import os
from datetime import datetime, date

# 1. JSON dosyası adını tanımlıyoruz
GOREV_DOSYA = 'gorevler.json'

# 2. Görevleri dosyadan yükler; dosya yoksa veya okuma hatası varsa boş liste döner
def gorevleri_yukle():
    if not os.path.exists(GOREV_DOSYA):
        return []
    try:
        with open(GOREV_DOSYA, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Görevleri yüklerken hata oluştu!: {e}")
        return []

# 3. Görevleri JSON formatında dosyaya kaydeder
def gorevleri_kaydet(gorevler):
    try:
        with open(GOREV_DOSYA, 'w', encoding='utf-8') as f:
            json.dump(gorevler, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Görevleri kaydederken hata oluştu: {e}")

# 4. Görev listesini ekrana basar; opsiyonel filtrelenmiş liste argümanı alabilir
def listele(tasks=None):
    lst = gorevler if tasks is None else tasks
    if not lst:
        print("Görev bulunmuyor.")
        return
    print("\n--- GÖREV LİSTESİ ---")
    for i, g in enumerate(lst, 1):
        durum = "✅" if g.get('tamamlandi', False) else "❌"  # Tamamlanma durumu
        tarih = g.get('son_tarih', '') or '-'                  # Tarih yoksa '-' göster
        tags = ','.join(g.get('etiketler', [])) or '-'        # Etiketler yoksa '-'
        print(f"{i}. [{durum}] {g.get('aciklama','')} (Öncelik:{g.get('oncelik',0)}, Son:{tarih}, Etiketler:{tags})")
    print("---------------------")

# 5. Yeni görev ekleme işlemi
def gorev_ekle():
    aciklama = input("Yeni görev: ").strip()
    if not aciklama:
        print("Görev boş olamaz!")
        return
    oncelik = _al_oncelik()   # Öncelik değerini kullanıcıdan al
    son_tarih = _al_tarih()   # Tarih bilgisini kullanıcıdan al
    etiketler = _al_etiketler()# Etiket listesini al
    gorev = {"aciklama": aciklama, "tamamlandi": False,
             "oncelik": oncelik, "son_tarih": son_tarih,
             "etiketler": etiketler}
    gorevler.append(gorev)
    gorevleri_kaydet(gorevler)
    print(f"'{aciklama}' eklendi.")

# 6. Varolan bir görevi düzenleme fonksiyonu
def gorev_duzenle():
    listele()
    if not gorevler:
        return
    idx = _al_index(len(gorevler), "düzenlemek")
    if idx is None:
        return
    g = gorevler[idx]
    # 6.1. Kullanıcı girdi varsa açıklamayı güncelle
    yeni = input(f"Yeni açıklama ({g['aciklama']}): ").strip()
    if yeni:
        g['aciklama'] = yeni
    # 6.2. Kullanıcı yeni öncelik girerse güncelle
    o = input(f"Öncelik ({g['oncelik']}): ").strip()
    if o.isdigit() and 1 <= int(o) <= 5:
        g['oncelik'] = int(o)
    # 6.3. Tarih girildiyse doğrula ve kaydet
    t = input(f"Son tarih ({g['son_tarih'] or 'yok'}): ").strip()
    if t:
        try:
            datetime.strptime(t, "%Y-%m-%d")
            g['son_tarih'] = t
        except:
            print("Tarih formatı yanlış.")
    # 6.4. Etiketler güncelleme
    tags = input(f"Etiketler ({','.join(g.get('etiketler',[])) or 'yok'}): ").strip()
    if tags:
        g['etiketler'] = [tag.strip() for tag in tags.split(',')]
    gorevleri_kaydet(gorevler)
    print("Görev güncellendi.")

# 7. Görev silme işlemi
def gorev_sil():
    listele()
    if not gorevler:
        return
    idx = _al_index(len(gorevler), "silmek")
    if idx is None:
        return
    g = gorevler.pop(idx)
    gorevleri_kaydet(gorevler)
    print(f"'{g['aciklama']}' silindi.")

# 8. Görevin tamamlanma durumunu tersine çevirme
def gorev_durum_degistir():
    listele()
    if not gorevler:
        return
    idx = _al_index(len(gorevler), "durumu değiştirmek")
    if idx is None:
        return
    g = gorevler[idx]
    g['tamamlandi'] = not g['tamamlandi']
    gorevleri_kaydet(gorevler)
    durum = "tamamlandı" if g['tamamlandi'] else "beklemeye alındı"
    print(f"'{g['aciklama']}' {durum}.")

# 9. Sadece önceliği güncellemek için yardımcı fonksiyon
def gorev_oncelik_degistir():
    listele()
    if not gorevler:
        return
    idx = _al_index(len(gorevler), "öncelik atamak")
    if idx is None:
        return
    gorevler[idx]['oncelik'] = _al_oncelik()
    gorevleri_kaydet(gorevler)
    print("Öncelik güncellendi.")

# 10. Sadece tarihi güncellemek için yardımcı fonksiyon
def gorev_tarih_degistir():
    listele()
    if not gorevler:
        return
    idx = _al_index(len(gorevler), "tarih atamak")
    if idx is None:
        return
    gorevler[idx]['son_tarih'] = _al_tarih()
    gorevleri_kaydet(gorevler)
    print("Tarih güncellendi.")

#-------------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------GÖRÜNTÜLEME-------------------------------------------------------------
# 11. Farklı filtreleme fonksiyonları

def filtrele_tum(): listele()
def filtrele_tamamlanan(): listele([g for g in gorevler if g.get('tamamlandi')])
def filtrele_bekleyen(): listele([g for g in gorevler if not g.get('tamamlandi')])

def filtrele_bugun():
    # Bugünün tarihine eşit tarihe sahip görevleri listeler
    today_str = date.today().isoformat()
    listele([g for g in gorevler if g.get('son_tarih') == today_str])

def filtrele_gecikmis():
    # Bugünden önceki tarihe sahip görevleri "gecikmiş" olarak listeler
    today = date.today()
    overdue = []
    for g in gorevler:
        t = g.get('son_tarih')
        if t:
            try:
                if datetime.strptime(t, "%Y-%m-%d").date() < today:
                    overdue.append(g)
            except:
                pass
    listele(overdue)

# 12. Açıklama veya etiket bazlı arama
def ara():
    key = input("Aranacak kelime: ").strip().lower()
    matched = [g for g in gorevler if key in g['aciklama'].lower() or key in ' '.join(g.get('etiketler', [])).lower()]
    listele(matched)

#------------------------------------------------------------------------------------------------------------------------------
#------------------------------------------------SIRALAMA--------------------------------------------------------------------
# 13. Sıralama fonksiyonları

def sirala_oncelik(): listele(sorted(gorevler, key=lambda g: g.get('oncelik',0)))

def sirala_tarih():
    # Eksik tarihler için varsayılan büyük tarih kullanılır
    listele(sorted(gorevler, key=lambda g: datetime.strptime(g.get('son_tarih') or '9999-12-31', "%Y-%m-%d").date()))

def sirala_durum(): listele(sorted(gorevler, key=lambda g: not g.get('tamamlandi')))

def sirala_etiket(): listele(sorted(gorevler, key=lambda g: g.get('etiketler',[''])[0]))

def sirala_aciklama(): listele(sorted(gorevler, key=lambda g: g.get('aciklama','').lower()))

# 14. Tamamlanan görevleri listeden temizler
def tamamlananlari_temizle():
    global gorevler
    gorevler = [g for g in gorevler if not g.get('tamamlandi')]
    gorevleri_kaydet(gorevler)
    print("Tamamlananlar temizlendi.")

# 15. Kullanıcıdan 1-5 arası öncelik değeri alır
def _al_oncelik():
    while True:
        o = input("Öncelik (1-5): ").strip()
        if o.isdigit() and 1 <= int(o) <= 5:
            return int(o)
        print("1-5 arası sayı.")

# 16. Kullanıcıdan tarih girişi alır; format YYYY-AA-GG veya boş girişi destekler
def _al_tarih():
    while True:
        t = input("Son tarih (YYYY-AA-GG veya boş): ").strip()
        if not t:
            return ''
        try:
            datetime.strptime(t, "%Y-%m-%d")
            return t
        except:
            print("YYYY-AA-GG formatı.")

# 17. Etiketleri virgülle ayrılmış şekilde alır ve listeye çevirir
def _al_etiketler():
    tags = input("Etiketler (lütfen birden fazla etiketi virgülle ayırınız): ").strip()
    return [tag.strip() for tag in tags.split(',')] if tags else []

# 18. Geçerli bir index (görev numarası) seçimi alır
def _al_index(n, action):
    try:
        idx = int(input(f"Görev numarası ({action}): ").strip()) - 1
        if 0 <= idx < n:
            return idx
    except:
        pass
    print("Geçersiz seçim! Lütfen tekrar girin.")
    return None

# 19. Menü fonksiyonları: üst seviye seçimleri yönetir

def gorev_islemleri_menu():
    while True:
        print("\n-- Görev İşlemleri --")
        print("1. Ekle  2. Düzenle  3. Sil  4. Durum Değiştir  5. Geri")
        sec = input("Seçim: ").strip()
        if sec == '1': gorev_ekle()
        elif sec == '2': gorev_duzenle()
        elif sec == '3': gorev_sil()
        elif sec == '4': gorev_durum_degistir()
        elif sec == '5': break
        else: print("Geçersiz seçim! Lütfen tekrar girin.")

def gorev_ayar_menu():
    while True:
        print("\n-- Görev Ayarları --")
        print("1. Öncelik  2. Son Tarih  3. Geri")
        sec = input("Seçim: ").strip()
        if sec == '1': gorev_oncelik_degistir()
        elif sec == '2': gorev_tarih_degistir()
        elif sec == '3': break
        else: print("Geçersiz seçim! Lütfen tekrar girin.")

def gorev_goruntuleme_menu():
    while True:
        print("\n-- Görev Görüntüleme --")
        print("1. Tüm  2. Tamamlanan  3. Bekleyen  4. Bugün  5. Gecikmiş  6. Ara  7. Geri")
        funcs = {'1': filtrele_tum, '2': filtrele_tamamlanan, '3': filtrele_bekleyen,
                 '4': filtrele_bugun, '5': filtrele_gecikmis, '6': ara}
        sec = input("Seçim: ").strip()
        if sec in funcs:
            funcs[sec]()
        elif sec == '7':
            break
        else:
            print("Geçersiz seçim! Lütfen tekrar girin.")

def siralama_menu():
    while True:
        print("\n-- Sıralama --")
        print("1. Öncelik  2. Son Tarih  3. Durum  4. Etiket  5. Açıklama  6. Geri")
        funcs = {'1': sirala_oncelik, '2': sirala_tarih, '3': sirala_durum,
                 '4': sirala_etiket, '5': sirala_aciklama}
        sec = input("Seçim: ").strip()
        if sec in funcs:
            funcs[sec]()
        elif sec == '6':
            break
        else:
            print("Geçersiz seçim! Lütfen tekrar girin.")

#-----------------------------------------------------------------------------------------------------------------------------------
# 20. Program başlangıcı: görevleri yükler ve ana menüyü gösterir
if __name__ == "__main__":
    gorevler = gorevleri_yukle()
    print(f"{len(gorevler)} görev yüklendi.")
    while True:
        print("\n=== TO-DO UYGULAMA ===")
        print("1. Görev İşlemleri  2. Görev Ayarları  3. Görüntüleme  4. Sıralama  5. Temizle  6. Çıkış")
        sec = input("Seçiminiz: ").strip()
        if sec == '1':
            gorev_islemleri_menu()
        elif sec == '2':
            gorev_ayar_menu()
        elif sec == '3':
            gorev_goruntuleme_menu()
        elif sec == '4':
            siralama_menu()
        elif sec == '5':
            tamamlananlari_temizle()
        elif sec == '6':
            print("Çıkılıyor.")
            break
        else:
            print("Geçersiz seçim! Lütfen tekrar girin.")
