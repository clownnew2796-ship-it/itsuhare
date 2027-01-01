"""Run in assets/elf with ReportLab installed."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

c = Canvas("proof.pdf", pagesize=A4, invariant=1)
c.scale(mm, mm)
ink, gold, paper = map(HexColor, ["#082F38", "#E6BD75", "#FFF8E9"])


def label(x, y, text, size=3, color=ink, font="Helvetica"):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, y, text)


label(30, 273, "ITSUHARE    /    PORTRAIT STUDY     01", 4)
label(30, 265, "ELF    /    FOUNDATION PRESIDENT                                     63 x 88 mm    /    ACTUAL SIZE")
for i, style in enumerate(["ANIME", "OIL", "WATERCOLOR", "CEL"]):
    c.saveState()
    c.translate(30 + i % 2 * 87, 158 - i // 2 * 110)
    label(0, 92, f"0{i+1}    /    {style}")
    clip = c.beginPath()
    clip.rect(0, 0, 63, 88)
    c.clipPath(clip, stroke=0)
    # 69 mm full width including 3 mm bleed. Anchor to top bleed.
    c.drawImage(f"{i+1}.png", -3, -12.5, 69, 103.5)
    c.setFillColor(ink)
    c.setStrokeColor(gold)
    c.setLineWidth(.26)
    c.roundRect(-2, 79, 24, 11, 2, fill=1)
    c.rect(-1, -1, 65, 10, fill=1)
    c.roundRect(3, 22, 6, 54, 3, fill=1)
    for j in range(10):
        c.circle(6, 25.6 + 5.2*j, 1.95)
    c.circle(56, 81, 3.6, fill=1)
    label(3, 81.6, "Elvia", 4.4, paper, "Times-Bold")
    label(3, 3.3, "VP", 2.5, gold)
    label(24, 3.3, "OUTPUT", 2.5, paper)
    label(50, 3.3, f"ART 0{i+1}", 2.5, gold)
    c.restoreState()
c.setStrokeColor(ink)
c.setLineWidth(.25)
c.line(30, 30, 80, 30)
label(30, 24, "50 mm    /    Print at 100%")
c.save()
