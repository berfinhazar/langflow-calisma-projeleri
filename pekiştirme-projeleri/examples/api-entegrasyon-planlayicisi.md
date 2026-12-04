# API Entegrasyon Planlayıcısı

Hedef: Aktif siparişleri bir yönetim ekranında listelemek. Örnek API belgesi: GET /v1/orders. Authorization: Bearer <token>. status=active sorgu parametresi desteklenir. Yanıt 200: items ve next_cursor. Sonraki sayfa için cursor gönderilir. 429 olursa Retry-After saniye cinsinden bekleme süresidir. Base URL bu belgede verilmemiştir.
