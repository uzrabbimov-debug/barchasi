# -*- coding: utf-8 -*-
"""PPTX ni tekshiradi: matn, eslatma, LaTeX qoldig'i."""
import re
import sys
from pathlib import Path

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika_ppt import CHIQISH        # noqa: E402

QOLDIQ = re.compile(r"\\[a-zA-Z]|dfrac|sqrt\{|cdot|\$")

prs = Presentation(CHIQISH)
muammo = 0
for i, sl in enumerate(prs.slides, 1):
    matnlar = [sh.text_frame.text for sh in sl.shapes
               if sh.has_text_frame and sh.text_frame.text.strip()]
    hammasi = " | ".join(matnlar)
    if QOLDIQ.search(hammasi):
        print("  [%02d] LaTeX qoldig'i: %s" % (i, QOLDIQ.search(hammasi).group()))
        print("       ", hammasi[:150])
        muammo += 1
    izoh = (sl.notes_slide.notes_text_frame.text
            if sl.has_notes_slide else "")
    if not izoh.strip():
        print("  [%02d] eslatma yo'q" % i)
        muammo += 1

print("slayd: %d | muammo: %d" % (len(prs.slides._sldIdLst), muammo))
print()
korish = [int(x) for x in sys.argv[1:]] or [6, 7, 14, 15, 22, 23]
for n in korish:
    sl = prs.slides[n - 1]
    print("═══ %d-slayd ═══" % n)
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            print("   ", sh.text_frame.text.replace("\n", " ⏎ ")[:170])
    print()
