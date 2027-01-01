"""Render A4 at 100% in assets/trial11, using independent mock UI."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

c = Canvas("proof.pdf", pagesize=A4, invariant=1)
c.scale(mm, mm)
ink, paper, gold = [HexColor(x) for x in ("#192F39","#FFF9EA","#DDB579")]


def label(x, y, value, size=3, color=ink, font="Helvetica"):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, value)


label(13, 275, "ITSUHARE    /    PORTRAIT STUDIES", 5)
label(151, 275, "V1.1     /     T01 - T03")
label(13, 259, "01    ORIGINAL ART AT CARD SIZE     /     63 x 84 mm")
label(13, 151, "02    LAYOUT TEST     /     63 x 88 mm")
for i, (name, job) in enumerate([("Lise","LIBRARIAN"), ("Nagi","CERAMICS"), ("Vela","DIRECTOR")]):
    tid = f"T0{i+1}"
    c.saveState()
    c.translate(6.5 + i*67, 55)
    c.drawImage(tid+".png", 0, 112, 63, 84)
    label(1, 106, tid+"    /    "+job)
    c.setFillColor(ink)
    c.rect(0, 0, 63, 88, fill=1, stroke=0)
    c.drawImage(tid+".png", 10.5, 10, 51, 68)
    label(4, 81, name, 4.7, paper, "Times-Bold")
    label(21, 81.5, job, 2.3, gold)
    c.setStrokeColor(gold)
    c.setLineWidth(.25)
    c.circle(56, 82, 2.8)
    label(54.9, 81, "R", 3, paper)
    for j in range(10):
        c.circle(5.5, 17+j*6.1, 2.3)
    label(3, 4, "2 VP", 3, gold)
    label(24, 4, "MAT +1", 3, paper)
    label(52, 4, tid, 3, gold)
    c.restoreState()
c.setLineWidth(.25)
c.line(13, 36, 63, 36)
label(13, 29, "50 mm    /    Print at 100%")
label(102, 29, "PLACEHOLDER VALUES    /    ART REVIEW ONLY")
c.save()
