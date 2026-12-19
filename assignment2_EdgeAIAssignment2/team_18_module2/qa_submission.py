from pathlib import Path
import hashlib
import numpy as np
from pypdf import PdfReader

root = Path(__file__).resolve().parent.parent / "team_18_module2"
pdf = root / "team_18_module2_report.pdf"
reader = PdfReader(str(pdf))
text = "\n".join(page.extract_text() or "" for page in reader.pages)
print("pdf_pages", len(reader.pages), "pdf_bytes", pdf.stat().st_size)
print("title_present", "Assignment 2: The Doorbell's Ears" in text)
print("mission_headers", sum(("Mission " + str(i)) in text for i in range(1, 6)))
a = np.load(root / "mission4_com7_dataset.npz")
b = np.load(root / "mission4_com8_dataset.npz")
print("dataset_shapes", a["features"].shape, b["features"].shape)
payload = (root / "mission4_team18_all144_i8_s1_payload.bin").read_bytes()
print("payload", len(payload), hashlib.sha256(payload).hexdigest()[:16])
print("pdf_text_chars", len(text), "contains_user_path", "\\Users\\" in text or "/Users/" in text)
required = [
    "MISSION1_RESULTS.md", "MISSION2_RESULTS.md", "MISSION3_RESULTS.md",
    "MISSION4_RESULTS.md", "MISSION5_RESULTS.md", "data_card.md",
    "COMMITMENT_MEMO.md", "TEAM_REFLECTION_AND_LLM_LOG.md",
    "doorbell_board_starter/doorbell_board_starter.ino",
    "doorbell_board_starter/features.h",
]
print("required", all((root / x).exists() for x in required))
