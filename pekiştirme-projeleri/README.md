# Langflow ile Geliştirici Araçları

Entegrasyon planı, test senaryoları, sürüm notları ve veri kalitesi raporları hazırlayan beş Langflow uygulaması.

| Akış | Çıktı | Playground örneği |
| --- | --- | --- |
| [API Entegrasyon Planlayıcısı](flows/api-entegrasyon-planlayicisi.json) | Belgelenen endpoint ve parametreler, örnek istek, uygulama sırası ve açık sorular | [Sipariş listeleme API’si](examples/api-entegrasyon-planlayicisi.md) |
| [Gereksinimden Teste](flows/gereksinimden-teste.json) | Gereksinim kimliklerine bağlı kabul testleri, sınır vakaları ve karar bekleyen kurallar | [Ürün iade süreci](examples/gereksinimden-teste.md) |
| [Sürüm Notu Hazırlayıcı](flows/surum-notu-hazirlayici.json) | Commit kaynaklarıyla kullanıcıya dönük değişiklik özeti ve uyumluluk notları | [Sipariş ekranı değişiklikleri](examples/surum-notu-hazirlayici.md) |
| [CSV Veri Kalitesi Denetçisi](flows/csv-veri-kalitesi-denetcisi.json) | Boş hücreler, tekrarlar, bozuk satırlar ve yazım farkları için ölçüm ve temizlik planı | [Örnek CSV](examples/csv-veri-kalitesi-denetcisi.csv) |
| [Proje Pusulası](flows/proje-pusulasi.json) | Proje fikrine benzeyen GitHub depoları ve README kaynakları | [PDF soru-cevap fikri](examples/proje-pusulasi.md) |

## Çalıştırma

1. İlgili JSON dosyasını Langflow Desktop’ta **Upload a flow** ile içe aktar.
2. Dil modeli bileşenlerinde hesabında erişebildiğin bir model seç. Gerekirse model sağlayıcısını Langflow’da yapılandır.
3. **Playground**’u aç ve örnek metni gönder.

İlk model kuralları ve kaynak alıntılarını çıkarır. Prompt Template, incelemeyi özgün metinle birleştirir. İkinci model bu bilgilerden rapor hazırlar. Akışlar entegrasyon planı, test planı ve sürüm notu taslakları üretir. API isteklerini veya test senaryolarını çalıştırmaz.

API demosunda temel adres özellikle boş bırakılmıştır. Test demosunda 14. günün dahil olup olmadığı açık bir ürün kararıdır. Her iki durumda da çıktı, eksik bilgiyi görünür kılmalıdır.

## CSV veri kalitesi

Örnek CSV’nin metnini Playground’a yapıştır. Beklenen ölçüm 5 veri satırı, 4 geçerli satır, 1 bozuk satır ve 1 tekrar. [Özel Python bileşeni](components/csv_quality.py) ölçümleri yapar. Dil modeli ölçümlerden temizlik önerileri üretir.

## Proje Pusulası

Playground’a Türkçe proje fikrini yaz. Akış fikri arama sorgularına dönüştürür. [GitHub araştırma bileşeni](components/github_research.py) herkese açık depoları ve README dosyalarını getirir. Son model bulunan adayları karşılaştırır. Bu akış, GitHub API’sine internet erişimi gerektirir.
