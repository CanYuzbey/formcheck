# FormCheck: durum raporu (6 Aralık 2026, ~16:30 TR)

## Tek cümlede
Telefon kamerasıyla evde yapılan fizik tedavi egzersizinin formunu kontrol eden sistem: hazır poz modeli (MediaPipe), eklem açıları, kılavuza dayalı kurallar; ürün tarafında ML eğitimi yok. REHAB24-6'nın mocap verisiyle ilk değerlendirme yapıldı. Videolar Can'in bilgisayarında hazır; MediaPipe kolu bu ilk bölümün yazıldığı sırada henüz çalıştırılmamıştı; sonradan çalıştırıldı (aşağıdaki güncellemeler).

## Nerede ne var
- **Repo:** https://github.com/CanYuzbey/formcheck (`main`). Şu an **public**; Can private istiyordu, ayarı Can değiştirecek. Emir (EmirC356) daveti de Can'de.
- **Yedek:** `/mnt/project-files/formcheck.bundle` (git bundle).
- **Veri (Can'in bilgisayarı):**
  - `C:\Users\xxx\Downloads\`: `videos.zip` (2,65 GB), `2d_joints.zip`, `3d_joints.zip`, `Segmentation.csv`, `joints_names.txt`
  - `C:\Users\xxx\Desktop\medSU\data\rehab24-6\`: 30 fps 2D/3D eklem `.npy` dosyaları + `Segmentation.csv` (açılmış hali)
  - `C:\Users\xxx\Desktop\medSU\data\videos_part0..6.tar`: videolar, ~440 MB'lık 7 parça (aynı içerik `videos.zip`'te de var)
- **KIMORE:** indirme zaman aşımına uğradı, yok.

## Yapılanlar (commit sırasıyla)
1. Spec, 10 ticket (`.scratch/formcheck/issues/`), açı / tekrar sayma / metrik modülleri; **12 birim testi geçiyor**.
2. `docs/PLAN.md`: problem, pipeline, neden kural (ML değil), açı tanımları, E1-E4 değerlendirme, lisanslar, yarar/zarar, sınırlamalar, 12 kaynak (2 yazar adı "(verify)").
3. `docs/related-products.md`: Kaia, LainaHealth, TİGA MobiThera, gonyometre uygulamaları ve bizim farkımız.
4. `docs/prereg.md`: önceden kayıtlı protokol. Commit `4cb38ae`. Geliştirme kişileri 1-3, test kişileri 4-10, mocap hatalı 15 tekrar dışarıda. Birincil metrik test kişilerinde kişi içi AUROC.
5. `src/formcheck/rules.py`: kurallar yalnızca geliştirme kişilerine bakılarak tasarlandı ve donduruldu. Commit `3c8b0b1`. Git tag push'u proxy'de takıldı; commit hash'leri kanıt olarak duruyor.
6. **E3, mocap kolu** (`results/e3_mocap3d.json`, commit `d5aadc5`): sonuçlar aşağıda.

## E3 sonuçları: mocap 3D açıları, test kişileri 4-10 (ölçülmüş)
| Egzersiz | n test | yanlış oranı | Kural | Kural kişi içi AUROC [95% GA] | Sens/Spec (eşik) | LR LOSO | GBM LOSO | LR (sadece dev) |
|---|---|---|---|---|---|---|---|---|
| Ex1 arm abduction | 114 | 0.509 | keep_body_still (calibrated) | 0.758 [0.638, 0.89] | 0.845/0.304 | 0.88 | 0.663 | 0.956 |
| Ex2 arm VW | 135 | 0.57 | full_arm_raise (calibrated) | 0.501 [0.28, 0.735] | 0.558/0.31 | 0.927 | 0.812 | 0.833 |
| Ex3 push-up | 59 | 0.576 | straight_body_line (literature) | 1.0 [1.0, 1.0] | 0.882/0.48 | 0.975 | 0.629 | 0.992 |
| Ex4 leg abduction | 132 | 0.371 | no_trunk_lean (calibrated) | 0.859 [0.784, 0.948] | 0.408/0.831 | 0.876 | 0.924 | 0.632 |
| Ex5 lunge | 133 | 0.489 | rear_knee_90 (literature) | 0.585 [0.33, 0.788] | 0.415/0.574 | 0.983 | 0.946 | 0.708 |
| Ex6 squat | 122 | 0.361 | knee_over_ankle (calibrated) | 0.938 [0.869, 0.996] | 0.841/0.808 | 0.924 | 0.901 | 0.94 |

{'mean_rule_within_auroc': 0.773, 'mean_ml_lr_loso_within_auroc': 0.928, 'mean_ml_gbm_loso_within_auroc': 0.812, 'mean_ml_lr_devtrained_within_auroc': 0.844, 'mean_ml_gbm_devtrained_within_auroc': 0.667}

**Yorum (dürüst):**
- Kurallar şınavda (1,00), squat'ta (0,94), bacak açmada (0,86) ve kol açmada (0,76) işe yarıyor. **Kol VW (0,50) ve lunge (0,585) kurallarında başarısız.**
  - Geliştirme kişileri azdı.
  - Lunge'da 3 numaralı kişi tekrarlarının hepsini yanlış ve kolları aşağıda yaptığı için ayrım yanıltıcıydı; omuz açısını bu yüzden kural yapmadım.
- Aynı veriyle eğitilen lojistik regresyon (LR) kurallardan daha iyi: ortalama 0,84; LOSO ile 0,93.
- Önceden kaydettiğimiz için kuralları bu sonuca bakarak değiştirmedik. Bir değişiklik yapılırsa `docs/prereg.md`'ye tarihli "amendment / exploratory" olarak yazılmalı.
- Sens/spec eşikleri bazı egzersizlerde dengesiz (kol açma: spec 0,30). Şınavın literatür eşiği 160° düzgün ayırıyor, ama geliştirme kişilerinden kalibre edilen eşik daha dengeli.

## Açık konular / sıradaki adımlar
1. **MediaPipe poz çıkarımı:** 130 video, kamera 17 ve 18 (18 "transposed"). `scripts/extract_pose.py` hazır.
2. **E1:** MediaPipe 2D açıları ile mocap 2D projeksiyon açıları karşılaştırması (°). Egzersiz, kamera, görüş açısı ve ışığa göre ayrı raporlanacak. Aynı 2D eklem tanımları kullanılacak.
3. **E3, MediaPipe kolu:** `eval/features_mocap.py`'deki `build(signals_fn=...)` ile MediaPipe sinyalleri verilir, ardından `eval/e3_correctness.py` çalıştırılır.
4. **E2:** tekrar sayma (`reps.py`) ile Segmentation.csv karşılaştırması (sayım hatası, temporal IoU).
5. **KIMORE yok.** Hasta verisi eksikliği sınırlama olarak yazılacak; alternatif olarak Keraal düşünülebilir.
6. **Demo:** statik sayfa, MediaPipe Tasks JS, kamera veya örnek klip, Türkçe geri bildirim, kurulum yok. **README** ve **Devpost metni** de yazılacak.
7. Repo görünürlüğü (Can) ve Emir daveti (Can).
8. Teslim: proje sayfasına göre ~7 Aralık 08:00 TR.

## Güncelleme (6 Aralık 2026 akşam): MediaPipe kolu tamamlandı
- 130 video MediaPipe full ile işlendi (`results/cache/mp_full`, git dışı). GT 2D ile kare farkı en fazla 1 (son kare); kamera 18 "transposed" videolar GT 2D ile aynı koordinat düzleminde.
- `python eval/run_all.py` tüm sonuçları üretiyor; özet `results/SUMMARY.md`, README "Results at a glance".
- E3 kural ortalaması: mocap 3D 0,773; mocap 2D 0,694/0,695; MediaPipe 2D 0,686 (c17) / 0,689 (c18). Kaybın çoğu 3D→2D'den geliyor, MediaPipe'ın ek maliyeti çok küçük.
- 4/6 kural MediaPipe ile test kişilerinde çalışıyor (CI > 0,5 en az bir kamerada): şınav, squat, bacak açma, kol açma. Kol VW ve lunge çalışmıyor.
- Sabit eşikte duyarlılık düşük (squat c18: 0,45 / 0,87). Kişiler arası taban farkı büyük.
- E1: genel medyan 4,8°, MAE 8,4°, p90 15,7°. Profil görüşte ve dirsek/omuzda hata büyük.
- E2: MediaPipe sayım hatası set başına 2,6 (c17) / 3,0 (c18); squat c18 0,33.
- Demo: tarayıcı skorları Python ile uyumlu; örnek klipte 11/11 tekrar sayılıyor, sabit eşik 6 yanlış tekrarın hiçbirini işaretlemiyor (README'de açıkça yazıyor).
- Prereg Amendment 1 (`docs/prereg.md`): mocap-2D kolu, MediaPipe-3D keşif kolu, E2 ayrıntıları, tekrar sınırı değişikliği (test IoU görüldükten sonra).

## Güncelleme (6 Aralık 2026 gece): denetim (audit) iş paketleri A-E
Kurallar, eşikler ve E3 sayıları değişmedi. Eklenenler `docs/prereg.md` Amendment 2'de; hepsi ilk tam sonuçlardan sonra.
- **Fisher (önceden kayıtlı kural testi, geç çalıştırıldı):** MediaPipe ile desteklenen kural sayısı kamera 17'de 2/6 (squat, bacak açma), kamera 18'de 4/6 (+şınav, kol açma); Holm sonrası 2/6 ve 3/6. Kişiye göre tabakalı CMH duyarlılık analizi: şınav c17'de Fisher p = 0,107 ama CMH p = 3,3e-05 (kişi içi AUROC 1,00); lunge'da tabakalı OR 0,34, yani kural ters yönde.
- **Eşleştirilmiş karşılaştırma (keşif):** MediaPipe − mocap 2D ortalama fark −0,009 [−0,073, +0,051] (c17), −0,006 [−0,043, +0,023] (c18): ortalamada ölçülebilir kayıp yok, egzersize göre iki yöne de gidiyor (c18 kol açma +0,136, bacak açma −0,076). 3D→2D: c18 −0,079 [−0,108, −0,057]; c17 CI 0'a dokunuyor.
- **Doğrulama ifadesi (CI alt sınırı > 0,5):** şınav, squat, bacak açma iki kamerada; kol açma yalnızca kamera 18'de. 7 kişiyle bootstrap CI'ları fazla dar olabilir.
- **Demo sayacı (keşif, test sayıları görüldükten sonra değişti):** ham sinyalle sayım hatası c18'de 8,68 (offline 2,99); 0,3 s nedensel yumuşatma + 1 s minimum periyot eklendi, yalnızca min_depth dev kişilerinde yeniden seçildi: 2,61 (tam video 2,71). Tekrar pencereleri anotasyonla daha az örtüşüyor (IoU 0,47 vs 0,57).
- **JS↔Python eşitliği:** sinyaller en fazla 8,8e-10, kural skorları 2,9e-10 fark, sayımlar aynı (`results/js_parity.json`). Tarayıcıda örnek klip kare kare işleniyor, 11/11; aynı sayfada ikinci çalıştırmada üç skor 0,01 farklı.
- **Demo:** çalışan taraf seçici, egzersize göre kamera yerleşimi (squat/lunge/şınav yandan; kol/bacak açma ve kol VW önden; kural tanımından, değerlendirilmedi), kalibrasyon notu (o tarihte eşikler laboratuvar kamerası 18'den; sonradan egzersize göre kamera, bkz. Amendment 3).
- **E2:** sayım penceresi anotasyondan türetildiği için iyimser; tam video sayıları da raporlanıyor (MediaPipe c17 2,85, c18 3,21).
- `eval/run_all.py` artık e2_stream, e3_fisher, e3_paired, export_demo_config ve (node varsa) JS parity adımlarını da çalıştırıyor; `results/SUMMARY.md` bu bölümleri içeriyor. `pytest -q`: 83 test geçiyor.
- Açık: telefon/ev videosu yok, KIMORE yok, kamera yerleşimi önerisi test edilmedi, kişi başı taban kalibrasyonu yalnızca hipotez.

## Güncelleme (6 Aralık 2026, ikinci denetim): demo kameraları, kaynaklar, tekrarlanabilirlik
Kurallar ve E1-E3 sayıları değişmedi. Ayrıntı: `docs/prereg.md` Amendment 3 (hepsi sonuçlar bilindikten sonra).
- **Demo eşikleri egzersize göre kameradan:** kamera 17 (kol açma, kol VW, bacak açma, şınav), kamera 18 (lunge, squat). Seçim kamera geometrisinden (omuz genişliği / gövde boyu), ama sonuçlar bilinirken yapıldı. Sonuç: kol açma artık doğrulanmış değil (c17 0,60 [0,46, 0,71]), demoda geri bildirim yok; şınav c17'de doğrulanmış, geri bildirim var.
- **Şınav c17 AUROC 1,00 [1,00, 1,00]:** yalnızca iki sınıfı da olan 5 test kişisine dayanıyor (kişi 5 hep yanlış, kişi 7'de şınav yok); CI dejenere. Literatür eşiğinde doğru tekrarların %48'i işaretleniyor.
- **Kaynaklar:** S3 (bacak açma, South Tees NHS) doğrulandı. S4 (kol açma, kol VW) doğrulanamadı; "yaygın fizyoterapi talimatı, kaynak ifadesi doğrulanamadı" yazıyoruz. S1, S2, S5 yeniden kontrol edilmedi. `docs/rules.md`'de doğrulama tablosu var.
- **Ön kayıt kanıtı:** git tag yok. Kanıt yalnızca commit sırası: `4cb38ae` 13:18:05, `3c8b0b1` 13:19:50, `d5aadc5` 13:21:03 UTC; test verisine daha önce bakılmadığını kanıtlamaz.
- **Klinik inceleme yok:** hiçbir fizyoterapist kuralları, eşikleri ya da Türkçe metinleri incelemedi. Görünürlük kapısı ("emin değilim") değerlendirilmedi.
- **Tekrarlanabilirlik:** MediaPipe landmark'ları GitHub release `landmarks-v1` (`mp_full_landmarks.zip`, 247 MB). Temiz klonda (commit `e04d893`) `run_all.py` tüm sonuç dosyalarını bayt bayt aynı üretti; ayrı temiz klonda pytest 82 geçti, 1 atlandı.
- README, Devpost, PLAN (eski plan notu, [not done]/[changed] işaretleri), spec, rules, related-products güncellendi. `eval/run_all.py` SUMMARY'ye demo yapılandırma tablosu ekliyor.

## Düzeltmeler (7 Aralık 2026, üçüncü denetim sonrası)
Eski bölümler tarihçe olarak bırakıldı; geçerli olan şudur. Ayrıntı: `docs/prereg.md` (Amendment 3 düzeltmesi ve Amendment 5).
- **Kamera görüşü:** bir kamera egzersizi önerilen açıdan yalnızca tekrarların yaklaşık yarısında görüyor (462/1057 tekrar yarı profil; şınav hariç). Örnek klibin 11 tekrarının hepsi yarı profil.
- **Kaynaklar:** squat "dizi parmak ucunun önüne taşıma" ipucu S1'de yok (S2 lunge için söylüyor); şınav 160° eşiği projenin kendi seçimi; omuz broşürü (S4) kol kurallarını içermiyor; lunge kaynağı iki dizi de ~90° diyor. `docs/rules.md`.
- **Demo "validated" bayrağı** artık hem CI alt sınırı > 0,5 hem de önceden kayıtlı Fisher kararını istiyor: şınav (kamera 17) geri bildirimini kaybetti.
- **Git etiketi:** ön kayıt etiketi yok; tek etiket `landmarks-v1` (landmark release).
