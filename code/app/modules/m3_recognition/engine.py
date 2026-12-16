"""M3 Face recognition (US-3.1 to 3.3).

FaceEngine is the interface a real engine must implement. SimulatedEngine uses no
camera and no biometric data: a "capture" just says who is standing at the gate.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Capture:
    person_code: str | None = None          # None = a stranger
    kind: str = "live"                      # live|printed_photo|phone_photo|phone_video
    score: float = 0.96
    lookalike_code: str | None = None       # a second record that also resembles the face
    lookalike_score: float = 0.0


class FaceEngine(Protocol):
    def create_template(self, person_code: str) -> bytes: ...
    def is_live(self, capture: Capture) -> bool: ...
    def match(self, capture: Capture, gallery: dict[str, bytes]) -> list[tuple[str, float]]: ...


class SimulatedEngine:
    def create_template(self, person_code: str) -> bytes:
        return f"simulated:{person_code}".encode()

    def is_live(self, capture: Capture) -> bool:
        return capture.kind == "live"

    def match(self, capture, gallery):
        enrolled = {t.decode().removeprefix("simulated:"): key for key, t in gallery.items()}
        found = []
        for code, score in ((capture.person_code, capture.score),
                            (capture.lookalike_code, capture.lookalike_score)):
            if code in enrolled:
                found.append((enrolled[code], score))
        return sorted(found, key=lambda item: -item[1])


engine: FaceEngine = SimulatedEngine()
