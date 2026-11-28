"""Generate SYNTHETIC teaching assets for 学生组模块三 (bank-card digit recognition).
All card numbers are fictional (虚构). No real card data is used. Run inside the notebook image:
  docker run --rm -v $PWD:/work -w /work ai-contest-notebook:stable python tools/build_opencv_m3_assets.py
"""
import os
import sys

import cv2
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else "curriculum/releases/sample-student-m3-v1/data"
os.makedirs(OUT, exist_ok=True)
FONT = cv2.FONT_HERSHEY_SIMPLEX

# 1) digit template: black digits 0-9 on white, one per 60px cell (template for matching)
cell_w, h = 60, 110
tem = np.full((h, cell_w * 10), 255, np.uint8)
for d in range(10):
    (tw, th), _ = cv2.getTextSize(str(d), FONT, 1.6, 3)
    x = d * cell_w + (cell_w - tw) // 2
    cv2.putText(tem, str(d), (x, (h + th) // 2), FONT, 1.6, 0, 3, cv2.LINE_AA)
cv2.imwrite(os.path.join(OUT, "digits_template.png"), cv2.cvtColor(tem, cv2.COLOR_GRAY2BGR))

# 2) synthetic bank card (fictional number 1234 5678 9012 3456), light digits on dark card
rng = np.random.default_rng(42)
card = np.zeros((340, 540, 3), np.uint8)
for y in range(340):  # blue gradient card body
    card[y, :] = (int(120 + 60 * y / 340), int(40 + 30 * y / 340), int(20 + 10 * y / 340))
cv2.rectangle(card, (25, 25), (515, 315), (90, 40, 20), 2)
cv2.rectangle(card, (40, 110), (110, 150), (60, 200, 230), -1)  # chip
cv2.putText(card, "DEMO BANK", (300, 60), FONT, 0.8, (230, 230, 230), 2, cv2.LINE_AA)
number = "1234 5678 9012 3456"
x = 36  # 16 digits at 26px pitch + 18px group gaps must fit in the 540px card
for ch in number:
    if ch == " ":
        x += 18
        continue
    cv2.putText(card, ch, (x, 250), FONT, 1.1, (255, 255, 255), 3, cv2.LINE_AA)
    x += 26
cv2.putText(card, "VALID DEMO ONLY", (45, 300), FONT, 0.5, (200, 200, 200), 1, cv2.LINE_AA)
noise = rng.normal(0, 6, card.shape)
card = np.clip(card.astype(np.float32) + noise, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(OUT, "card_demo_01.png"), card)
print("assets written to", OUT, "card number (fictional):", number)
