from __future__ import annotations

import time
from collections import Counter, deque
from typing import Any


class TemporalSmoother:
    def __init__(
        self,
        window_frames: int = 7,
        min_votes: int = 4,
        conf_floor: float = 0.65,
        cooldown_ms: int = 1200,
    ) -> None:
        self.window_frames = max(3, int(window_frames))
        self.min_votes = max(2, min(int(min_votes), self.window_frames))
        self.conf_floor = float(conf_floor)
        self.cooldown_ms = max(250, int(cooldown_ms))
        self.window: deque[str] = deque(maxlen=self.window_frames)
        self.last_emit_ts_ms: float = 0.0
        self.last_emitted_label: str = ""

    def update_config(
        self,
        window_frames: int | None = None,
        min_votes: int | None = None,
        conf_floor: float | None = None,
        cooldown_ms: int | None = None,
    ) -> None:
        if window_frames is not None and int(window_frames) != self.window_frames:
            self.window_frames = max(3, min(15, int(window_frames)))
            self.window = deque(list(self.window)[-self.window_frames :], maxlen=self.window_frames)
        if min_votes is not None:
            self.min_votes = max(2, min(int(min_votes), self.window_frames))
        if conf_floor is not None:
            self.conf_floor = max(0.2, min(0.98, float(conf_floor)))
        if cooldown_ms is not None:
            self.cooldown_ms = max(250, min(4000, int(cooldown_ms)))

    def reset(self) -> None:
        self.window.clear()
        self.last_emit_ts_ms = 0.0
        self.last_emitted_label = ""

    def push(self, label: str, confidence: float, now_ms: float | None = None) -> dict[str, Any]:
        now = time.time() * 1000.0 if now_ms is None else now_ms
        if confidence >= self.conf_floor:
            self.window.append(label)
        elif len(self.window) > 0:
            self.window.popleft()

        if not self.window:
            return {
                "stable_label": None,
                "votes": 0,
                "required_votes": self.min_votes,
                "window_size": self.window_frames,
                "stability_ratio": 0.0,
                "locked_letter": None,
                "cooldown_remaining_ms": 0,
            }

        best_label, best_votes = Counter(self.window).most_common(1)[0]
        elapsed = now - self.last_emit_ts_ms
        cooldown_rem = max(0.0, self.cooldown_ms - elapsed)
        locked = None
        if best_votes >= self.min_votes and cooldown_rem <= 0.0:
            locked = best_label
            self.last_emitted_label = best_label
            self.last_emit_ts_ms = now
            self.window.clear()
            cooldown_rem = float(self.cooldown_ms)

        return {
            "stable_label": best_label,
            "votes": int(best_votes),
            "required_votes": self.min_votes,
            "window_size": self.window_frames,
            "stability_ratio": round(min(1.0, best_votes / max(self.min_votes, 1)), 3),
            "locked_letter": locked,
            "cooldown_remaining_ms": int(round(cooldown_rem)),
        }
