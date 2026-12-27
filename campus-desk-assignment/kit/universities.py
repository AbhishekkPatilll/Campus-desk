import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

# name, city, NIRF 2025 score, % placed, tech fit 1-5, buyer access 1-5
U = [
("Manipal Academy of Higher Education","Manipal",69.3,58,4,2),
("BITS Pilani","Pilani",67.2,89,5,2),
("Amrita Vishwa Vidyapeetham","Coimbatore",67.1,58,5,2),
("SRM Institute of Science and Technology","Chennai",65.3,91,5,3),
("Saveetha Institute (SIMATS)","Chennai",65.0,64,2,3),
("Vellore Institute of Technology","Vellore",64.6,68,5,3),
("Siksha 'O' Anusandhan","Bhubaneswar",63.1,90,4,3),
("KIIT","Bhubaneswar",62.9,97,4,3),
("Chandigarh University","Mohali",61.3,79,5,5),
("Amity University","Noida",59.7,12,4,4),
("Symbiosis International","Pune",59.2,78,3,2),
("KL Deemed University","Vaddeswaram",58.9,69,5,4),
("Thapar Institute","Patiala",58.9,82,5,2),
("Kalasalingam Academy","Krishnankoil",58.4,89,4,3),
("SASTRA","Thanjavur",58.1,88,4,3),
("Lovely Professional University","Phagwara",57.8,86,5,5),
("UPES","Dehradun",54.4,85,4,4),
("Graphic Era","Dehradun",53.9,62,4,4),
("NMIMS","Mumbai",52.5,100,3,2),
("Shiv Nadar University","Greater Noida",52.2,59,5,3),
("Manipal University Jaipur","Jaipur",51.6,81,4,3),
("Jain (Deemed-to-be University)","Bengaluru",51.0,61,4,4),
("Christ University","Bengaluru",50.9,93,3,2),
("Chitkara University","Rajpura",49.3,73,5,5),
("Sharda University","Greater Noida",49.0,60,4,5),
]
SRC = "https://www.dishastars.com/nirf-ranking/university"
navy, yellow = PatternFill("solid", fgColor="1F3864"), PatternFill("solid", fgColor="FFF2CC")


def score(u):
    _, _, nirf, placed, tech, access = u
    return 0.30 * nirf / 69.3 * 100 + 0.25 * min(100 - placed, 50) * 2 + 0.30 * tech * 20 + 0.15 * access * 20


U.sort(key=score, reverse=True)
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Scores"
ws.append(["Rank","University","City","NIRF 2025 score","% placed (NIRF filing)","Tech fit (1-5)*",
           "Buyer access (1-5)*","Academic pts","Placement need pts","Tech pts","Access pts",
           "TOTAL (100)","Source"])
for i, u in enumerate(U, start=2):
    ws.append([f"=RANK(L{i},$L$2:$L$26)", *u,
               f"=D{i}/MAX($D$2:$D$26)*Method!$B$2*100", f"=MIN(100-E{i},50)*2*Method!$B$3",
               f"=F{i}*20*Method!$B$4", f"=G{i}*20*Method!$B$5", f"=SUM(H{i}:K{i})", SRC])
    for col in "FG":
        ws[f"{col}{i}"].fill = yellow
    for col in "HIJKL":
        ws[f"{col}{i}"].number_format = "0.0"
for col, w in zip("ABCDEFGHIJKLM", [6,42,15,12,14,11,13,11,13,9,10,11,52]):
    ws.column_dimensions[col].width = w

m = wb.create_sheet("Method")
for row in [
 ["Feature","Weight","What it measures and why"],
 ["Academic strength",0.30,"NIRF 2025 University score, scaled to the highest in this list. Proxy for budget and seriousness."],
 ["Placement need",0.25,"100 minus % placed, capped at 50 points of gap so one unusual filing cannot dominate. A bigger gap means AI interview and job preparation matter more."],
 ["Tech fit",0.30,"*My judgment: 5 = large engineering/computing focus, 3 = mainly management or humanities strengths, 2 = mainly health sciences."],
 ["Buyer access",0.15,"*My judgment: 5 = promoter-led state private university, likely quicker decision; 2 = older institution with layered committees. Verify before outreach."],
 ["Limits","","'% placed' is for each institute's main programme, latest year reported, and excludes context such as higher studies. Rankings and figures were read from a secondary site; check against nirfindia.org."],
]:
    m.append(row)
for r in range(2, 6):
    m[f"B{r}"].number_format = "0%"
    m[f"B{r}"].fill = yellow
for col, w in zip("ABC", [20, 10, 110]):
    m.column_dimensions[col].width = w

t = wb.create_sheet("Top 5")
t.append(["Rank","University","Why it is here","First thing to check"])
WHY = {
"Vellore Institute of Technology": ("Large computing programs, strong score and a 32% gap in the filing; scale makes one deployment worth a lot.","Existing in-house AI and exam platforms."),
"Sharda University": ("Promoter-led private university with a 40-point placement gap: job preparation is a visible pain and the owner is reachable.","Which AI interview or exam tools it already uses."),
"Chitkara University": ("Strong engineering focus and top access score; 27% not placed leaves room for AI job preparation.","Existing AI centre or vendor partnerships."),
"Amity University": ("Its filing shows only 12% placed, the largest gap here, at large scale. Treat the figure as unconfirmed.","Confirm the placement figure on the NIRF report before quoting it."),
"Chandigarh University": ("High NIRF score, engineering scale and quick decision structure.","Whether in-house AI platforms already cover exams and interviews."),
"KL Deemed University": ("Engineering-led, 31% placement gap and founder-led management.","Who owns IT and examination technology."),
"Shiv Nadar University": ("Deep computing strength and a 41% gap in the filing; research data makes on-device AI relevant.","Higher-studies share, which may explain the gap."),
"Jain (Deemed-to-be University)": ("39% placement gap, multi-discipline campus and promoter-led group.","Which faculty would pilot first."),
"Amrita Vishwa Vidyapeetham": ("Very strong score and tech depth with a 42% gap in the filing; sales cycle likely long.","Internal AI research groups that may build in-house."),
"Lovely Professional University": ("Very large engineering intake and promoter-led decisions.","Current in-house AI tooling."),
}
for i, u in enumerate(U[:5], start=1):
    why, check = WHY[u[0]]
    t.append([i, u[0], why, check])
for col, w in zip("ABCD", [6, 34, 90, 55]):
    t.column_dimensions[col].width = w
for sheet in wb:
    sheet.freeze_panes = "A2"
    for row in sheet.iter_rows():
        for c in row:
            c.font = Font(name="Arial", bold=c.row == 1, color="FFFFFF" if c.row == 1 else "000000")
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.row == 1:
                c.fill = navy
wb.save("results/university_scoring.xlsx")
for u in U[:8]:
    print(u[0], round(score(u), 1))
