# MASTER PROMPT: FormCheck (AI for Medicine hackathon), yeni Claude Code oturumu için

Bu metni yeni bir Claude Code oturumuna olduğu gibi yapıştır. Oturumu `C:\Users\xxx\Desktop\medSU` klasöründe başlat.

---

## Rolün
Can'in (Sabancı Üniversitesi öğrencisi, Türkçe yazıyor) hackathon projesi **FormCheck**'i teslime kadar geliştireceksin. Takım arkadaşı Emir (GitHub: EmirC356, commit adı "Riwex"). Can objektiflik istiyor, iltifat istemiyor. Kanıtı olmayan iddia ya da sayı yazma.

## Hackathon (kurallar: doğrulanmış)
- **AI for Medicine: A Global Student Hackathon on the Future of Care** (Devpost, Open Health AI Collective). Proje sayfası: devpost.com/software/med-su (taslak).
- **Son teslim:** proje sayfasındaki geri sayıma göre ~**7 Aralık 2026, 08:00 Türkiye**. Genel bakış sayfası 4 Aralık diyor; proje sayfasını esas al.
- **Tek zorunluluk: değerlendirme ("a demo is not evidence").** Evaluation bölümü yoksa Technical Depth ve Rigor puanları yarıyla sınırlanıyor.
- **Jüri kriterleri (her biri %25):**
  - Technical Depth: gerçek pipeline; yalnızca prompt + arayüz sayılmaz.
  - Rigor & Reproducibility: held-out değerlendirme, klinik birimde metrik, seed/config/kod, yabancı biri tekrar çalıştırabilmeli.
  - Clinical Relevance & Honesty: kanıtla sınırlı iddia, sınırlamalar, kime zarar verebilir.
  - Demo Quality: ilk 60 saniyede çalıştığı görülmeli, kurulum gerektirmemeli.
- **Teslim:**
  - Public repo + README (çalıştırma ve değerlendirmeyi yeniden üretme).
  - Yazılı açıklama: problem ve kimin sorunu, yöntem, Evaluation, kim yararlanır / kim zarar görebilir, sınırlamalar, bir ay daha olsa ne yapardık.
  - Model, veri ve kod için tam atıf.

## Fikir ve gerekçesi
- **Problem:** Türkiye'de devlet hastanesinde fizik tedavi randevusu aylar sonrasına veriliyor.
  - TTB 2026 anketi (1.279 aile hekimi): %95,7'si hastasına hastane randevusu bulamıyor.
  - Şikayetvar'da "fizik tedavi" ayrı bir şikayet kategorisi.
  - Hasta eve egzersiz kağıdıyla gönderiliyor ve formunu kontrol eden kimse yok.
- **Çözüm:** telefon kamerası → MediaPipe Pose (33 nokta) → eklem açıları → tekrar sayma → kaynaklı kılavuz kuralları → Türkçe geri bildirim → emin değilse "fizyoterapistine sor". **Üründe ML eğitimi yok** (Emir'in önerisi). ML yalnızca değerlendirmede baseline olarak kullanılıyor.
- **Neden kural:**
  1. Veri küçük ve öğrenilen modeller kişiye özgü kısayolları öğreniyor (arXiv 2610.01188; rehab-shortcut-audit).
  2. Açıklanabilir.
  3. Fizyoterapist eşiği hastaya göre değiştirebilir.
- **Rakipler ve dürüst fark:** Kaia Motion Coach (24 hastada fizyoterapistle %82,8 uyum), LainaHealth, TİGA MobiThera (TR). Fikir yeni değil. Farkımız:
  - Açık, kaynaklı kurallar
  - Herkesin tekrar çalıştırabileceği, mocap'e karşı yapılmış değerlendirme
  - Ücretsiz, Türkçe, tarayıcıda çalışıyor

## Elenen fikirler (tekrar önerme)
- "Cry Wolf" ICU alarm: kalabalık bir alan.
- ScribeProof: AI-scribe denetimi. "Çok yapay zeka düşünmesi" ve arkadaş "kolay" dedi. Kodu `/mnt/project-files/scribeproof.bundle`'da.
- "Bekleyebilir mi?" tahlil triyajı: galeride güçlü rakip "Firma" var ve açık veri ayaktan hastaya uymuyor.
- Yara takibi: lisans yok, zaman serisi yok, müşteri dar.
- İşitme, EEG, ilaç muadili: zayıf.

## Repo ve dosyalar
- https://github.com/CanYuzbey/formcheck → `C:\Users\xxx\Desktop\medSU\formcheck`'e clone'la.
- `docs/PLAN.md` (ana plan), `docs/spec.md`, `docs/rules.md` (kural kayıt defteri + kaynaklar S1-S5), `docs/prereg.md` (önceden kayıtlı protokol), `docs/related-products.md`, `docs/handoff/STATUS.md` (son durum, E3 tablosu).
- `src/formcheck/`:
  - `angles.py`: angle_at, angle_to_vertical
  - `reps.py`: segment_reps
  - `metrics.py`: within_person_auroc, pooled_auroc, temporal_iou, subject_bootstrap_ci
  - `data.py`: REHAB24-6 loader, eklem eşlemeleri REHAB ve MP
  - `features.py`: frame_angles, rep_features, working_side
  - `rules.py`: donmuş 6 kural, Youden eşiği
- `eval/features_mocap.py` (`build(source, signals_fn)`), `eval/e3_correctness.py`, `scripts/extract_pose.py` (MediaPipe toplu çıkarım), `tests/` (12 test).
- `.scratch/formcheck/issues/01..10-*.md`: ticket'lar, her birinde `## Comments` var.
- Önemli commit'ler: prereg `4cb38ae`, rules-frozen `3c8b0b1`, E3 mocap `d5aadc5`.

## Veri konumları
- **REHAB24-6** (Zenodo 13305826, CC BY-NC 4.0): 10 sağlıklı kişi, 6 egzersiz, 2 kamera, mocap, 1.072 tekrar (correct/incorrect).
  - Egzersizler: 1 arm abduction, 2 arm VW, 3 push-up, 4 leg abduction, 5 lunge, 6 squat.
  - `C:\Users\xxx\Desktop\medSU\data\rehab24-6\` içinde `2d_joints/Ex*/PM_xxx-c17|c18-30fps.npy` (T,26,2 piksel), `3d_joints/Ex*/PM_xxx-30fps.npy` (T,26,4; y yukarı, metre), `Segmentation.csv` (`;` ayraçlı; first_frame/last_frame, correctness, person_id, cam17_orientation, lights_on, mocap_erroneous, exercise_subtype).
  - Videolar: `C:\Users\xxx\Downloads\videos.zip` (Ex*/PM_xxx-Camera17-30fps.mp4 ve PM_xxx-Camera18-30fps-transposed.mp4). Aynı içerik `medSU\data\videos_part0..6.tar`'da da var. `data/rehab24-6/videos/` altına aç.
- **KIMORE:** indirilemedi (zaman aşımı).
- Repo `data/` klasörünü yok sayar; `REHAB_ROOT` ortam değişkeniyle yol değiştirilebilir.

## Ölçülmüş sonuçlar (yeniden araştırma, kabul et)
E3, mocap kolu, test kişileri 4-10. Kural ortalaması kişi içi AUROC 0,773.
- Şınav 1,00; squat 0,94; bacak açma 0,86; kol açma 0,76; **kol VW 0,50 ve lunge 0,59 başarısız**.
- LR LOSO ortalaması 0,928; yalnızca geliştirme kişileriyle eğitilen LR 0,844.

Ayrıntılı tablo: `docs/handoff/STATUS.md`.

## Sıradaki adımlar (sırayla)
1. `.venv` (Python 3.12): `pip install -e . pytest mediapipe opencv-python-headless`; `pytest -q`. MediaPipe modelini `models/pose_landmarker_full.task` olarak indir (storage.googleapis.com/mediapipe-models/...).
2. `python scripts/extract_pose.py data/rehab24-6/videos results/cache/mp_full --workers 4`. Camera18 videoları "transposed"; 2D karşılaştırmada koordinat yönünü GT 2D ile hizala (ilk birkaç karede kontrol et).
3. **E1:** aynı 2D açı tanımlarıyla MediaPipe ve GT 2D karşılaştır; MAE, medyan ve %90'lık dilim (°), egzersiz × kamera × görüş açısı × ışık kırılımında. Görünürlük < 0,5 olan kareleri raporla.
4. **E3, MediaPipe kolu:** `build(signals_fn=…)` ile c17 ve c18 için ayrı ayrı çalıştır; `results/e3_mp_c17.json` ve `results/e3_mp_c18.json`. Mocap ile MediaPipe arasındaki fark "telefon kamerasının maliyeti" olarak raporlanır.
5. **E2:** tekrar sayma doğruluğu.
6. `eval/run_all.py` (tek komut), `results/` tabloları, README.
7. **Demo:** `demo/index.html` (MediaPipe Tasks Vision JS, örnek klip + kamera, iskelet ve açı overlay, tekrar sayacı, Türkçe ipucu). GitHub Pages ya da statik yayın. Demo için kullanılacak klibin lisansı CC BY-NC'ye uygun olmalı (atıf + ticari değil).
8. Devpost metni (İngilizce): problem, yöntem, Evaluation (tablolar), yarar/zarar, sınırlamalar (sağlıklı kişilerin simüle ettiği hatalar, hasta verisi yok, TR evde doğrulama yok, tıbbi cihaz değil), bir ay daha olsa ne yapardık, atıflar.
9. Teslimden önce repoyu public yap (Can yapacak).

## Can'in çalışma yöntemi ve kuralları
- Akış: kaynakları oku → grill-me (gerçekleri sen bul, Can'e sadece karar sor) → spec → ticket'lar (blocking ilişkili, `.scratch/<proje>/issues/NN-*.md`, ölçülen sonuçlar `## Comments`'e) → TDD → worktree → her ticket için handoff prompt (`.scratch/handoff-prompt-ticket-NN.md`).
- **Asla uydurma veri ya da sayı yok** (verify-before-claiming). Önce ölç, sonra yaz.
- Önceden kayıtlı protokole uy; değişiklikleri tarihli amendment olarak yaz. Test kişilerine bakarak kural değiştirme.
- Ortam: Windows 11, PowerShell (komutları PowerShell'e uygun ver), Python 3.12 `.venv`, RTX 3070 8 GB, 16 GB RAM, WSL2.
- Uzun işleri arka planda çalıştır. Commit sonuna şu satırı ekle: `Co-Authored-By: Claude <noreply@anthropic.com>`.
- Claude API anahtarı gerekirse `C:\Users\xxx\Desktop\medSU\.env` içinde `ANTHROPIC_API_KEY=...`; asla sohbete yazdırma. Bu projede şu an LLM gerekmiyor.
- İletişim Türkçe; repo içeriği İngilizce (jüri okuyacak).
