# Frontend AGENTS.md

- Keep API calls centralized in `frontend/src/services/apiClient.ts` and shared types in `frontend/src/types/api.ts`.
- Never mirror the offscreen `<canvas>` sent to `/ws/live` or `/api/predict/frame`; mirror only the visible `<video>` preview element via CSS.
- Always escape JSX special characters (`&rarr;` instead of raw `->` in JSX text).
- Run `npm run build` (`tsc -b && vite build`) after every change under `frontend/`.
