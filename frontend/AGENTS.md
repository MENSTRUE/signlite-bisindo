# Frontend AGENTS.md

Aturan teknis khusus komponen `frontend/` (melengkapi [`../AGENTS.md`](../AGENTS.md)):
1. **Sentralisasi API & Tipe:** Semua panggilan `fetch` dan konstruksi URL WebSocket wajib berada di `frontend/src/services/apiClient.ts`, dan seluruh tipe respons di `frontend/src/types/api.ts`.
2. **Aturan Mirroring Kamera:** Jangan pernah membalik koordinat gambar pada `<canvas>` inferensi (`ctx.scale(-1, 1)` dilarang); mirroring hanya boleh menggunakan kelas CSS `.mirrored` pada tag `<video>`.
3. **Kepatuhan JSX Strict:** Escape simbol spesial pada teks JSX (`&rarr;`, `&amp;`, `&gt;`) untuk menghindari error kompilasi `TS1382`.
4. **Styling:** Tempatkan gaya global di `frontend/src/styles/main.css` (bukan `src/styles.css`).
5. **Validasi Wajib:** Jalankan `npm run build` (`tsc -b && vite build`) di direktori `frontend/` setelah setiap perubahan dan pastikan 0 error.
