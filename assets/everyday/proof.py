from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor

c = Canvas("proof.pdf", pagesize=landscape(A4), invariant=1)
c.scale(mm, mm)
ink = HexColor("#253F40")
paper = HexColor("#F7F2EA")
c.setFillColor(ink)
c.setFont("Helvetica", 4)
c.drawString(43, 170, "ITSUHARE     /     EVERYDAY FANTASY                                      ELVIA      02")
for i, name in enumerate(["A   ANIME", "B   ADV", "C   LIGHT NOVEL"]):
    c.saveState()
    c.translate(43 + 74*i, 59)
    c.drawString(0, 94, name)
    c.rect(0, 0, 63, 88, fill=1, stroke=0)
    c.drawImage(name[0]+".png", 11, 10, 51, 76.5)
    c.setFillColor(paper)
    c.setStrokeColor(paper)
    c.setLineWidth(.22)
    for j in range(10):
        c.circle(5.5, 20+j*6, 2)
    c.setFont("Helvetica", 3)
    c.drawString(3, 4, "VP")
    c.drawString(26, 4, "OUTPUT")
    c.drawString(51, 4, "02 / "+name[0])
    c.restoreState()
c.setLineWidth(.25)
c.line(43, 39, 93, 39)
c.drawString(43, 31, "50 mm     /     100%     /     63 x 88 mm")
c.save()
