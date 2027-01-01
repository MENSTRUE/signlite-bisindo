# Troubleshooting Guide — SignLite BISINDO

## 1. Topbar Shows `API OFFLINE (:8000)`
- **Cause:** FastAPI server is not running, started with the legacy module path (`backend.main:app`), or port `8000` is occupied.
- **Check:**
  ```powershell
  Invoke-RestMethod http://127.0.0.1:8000/api/health
  ```
- **Fix:** Start the backend using the standardized entrypoint from the repository root:
  ```powershell
  Set-Location "D:\porto\100 day\day 81"
  .\.venv\Scripts\Activate.ps1
  uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
  ```

## 2. Vite / TypeScript Error `TS1382: The character ">" is not valid inside a JSX element`
- **Cause:** Raw `->` character placed directly inside JSX text.
- **Fix:** Replace with HTML entity `&rarr;` or `&gt;`, then verify with `npm run build` inside `frontend/`.

## 3. Windows PowerShell Blocks `.\scripts\run_local.ps1` or `Activate.ps1`
- **Cause:** Default Windows PowerShell execution policy (`Restricted`).
- **Fix:**
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  .\.venv\Scripts\Activate.ps1
  .\scripts\run_local.ps1
  ```

## 4. `ModuleNotFoundError: No module named 'backend'`
- **Cause:** Running `pytest` or `uvicorn` from inside `backend/` instead of the repository root.
- **Fix:** `Set-Location "D:\porto\100 day\day 81"` before running `python -m pytest -v`.

## 5. Camera Fails to Open (`NotAllowedError` / `NotReadableError`)
- **Cause:** Browser permission denied, another app (Zoom/OBS/Teams) locking the webcam, or accessing via a non-HTTPS LAN IP.
- **Fix:** Open via `http://localhost:5173/`, close conflicting camera apps, and grant camera permission in browser settings.

## 6. Unstable Live Webcam Predictions
- **Cause:** Domain shift between tight close-up training images and wide-angle laptop webcams.
- **Mitigation:**
  1. Enable **Center ROI Crop** and position both hands close to the camera inside the dashed emerald frame.
  2. Use a plain, evenly lit background.
  3. Raise **Confidence Floor** to `75%–85%` and hold each sign steady for ~1 second until **Temporal Stability Lock** reaches `4 / 4 votes`.

## 7. JSON/CSV Checksums Report `[MISMATCH]` After Cloning
- **Cause:** `core.autocrlf=true` converts LF to CRLF in 18 text files.
- **Fix:** `git clone -c core.autocrlf=false https://github.com/MENSTRUE/signlite-bisindo.git`, then check again.

## 8. Changes in `.env` Have No Effect
- **Cause:** The backend does not load `.env` by itself.
- **Fix:** `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --env-file .env`
- **Verify:** `python -c "import backend.app.core.config as c; print(c.CORS_ORIGINS)"` without environment values prints `['*']`; that is the default.

## 9. Transcript Repeats Letters (`AADDD`)
- **Cause:** A held letter locks again after the cooldown.
- **Workaround:** Lower your hands once a letter locks, or raise *Letter Lock Cooldown*.
