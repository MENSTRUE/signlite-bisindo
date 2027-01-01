# Backend AGENTS.md

Aturan teknis khusus komponen `backend/` (melengkapi [`../AGENTS.md`](../AGENTS.md)):
1. **Entrypoint Tetap:** Aplikasi ASGI utama adalah `backend.app.main:app`. Dilarang menaruh route baru langsung di `backend/main.py` (struktur lama) atau di luar `backend/app/api/routes/`.
2. **Isolasi Inferensi:** Seluruh interaksi `onnxruntime.InferenceSession` dan *preprocessing* Pillow/NumPy wajib berada di `backend/app/inference/onnx_engine.py`.
3. **Kiralitas BISINDO:** Dilarang keras menambahkan *horizontal flip* pada `preprocess()`.
4. **Higienitas File Sementara:** Setiap pemrosesan file video/media wajib membungkus penghapusan berkas sementara di blok `try ... finally`.
5. **Kontrak Skema:** Setiap perubahan di `backend/app/schemas/prediction.py` wajib diperbarui pada `frontend/src/types/api.ts` dan diuji di `backend/tests/test_api.py`.
6. **Validasi Wajib:** Jalankan `python -m pytest -v` dari root proyek sebelum commit.
