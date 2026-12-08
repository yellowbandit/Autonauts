"""Draw projected objects onto a capture to verify the world->screen map."""

import cv2
import numpy as np

from bot.bridge import Bridge
from bot.io import Game

g = Game()
rgb = g.grab()
b = Bridge()
rows = [r for r in b.lines("QueryP", ("i64", b._cstr("Stick")), 742.0, -340.0, 60.0) if "|" in r and not r.startswith("N ")]

img = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
for r in rows:
    p = r.split("|")
    sx, sy = [float(v) for v in p[3].split(",")]
    if 0 <= sx < 1920 and 0 <= sy < 1080:
        cv2.circle(img, (int(sx), int(sy)), 16, (0, 0, 255), 3)
        cv2.putText(img, p[1], (int(sx) + 18, int(sy)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

print("marked", len(rows))
cv2.imwrite("shots/66_markers.jpg", img)
b.close()
