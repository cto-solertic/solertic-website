"""The free downloads on Insights: insights/files/*.docx and *.xlsx, plus a PDF of the checklist.

    python3 -B source/build_downloads.py   (needs python-docx, openpyxl and LibreOffice for the PDF)
"""
import os, subprocess
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'insights', 'files')
NAVY, BLUE = RGBColor(0x0B, 0x1F, 0x45), RGBColor(0x0A, 0x5C, 0xE6)
FONT = 'Arial'   # on every computer, so the template opens the same everywhere


def doc(title, intro):
    d = Document(); s = d.sections[0]
    s.page_width, s.page_height = Cm(21.59), Cm(27.94); s.left_margin = s.right_margin = Cm(2.3); s.top_margin = s.bottom_margin = Cm(2)
    d.core_properties.title, d.core_properties.author, d.core_properties.language = title, 'Solertic', 'en-CA'
    for name, size, color, before, after in (('Normal', 10.5, NAVY, 0, 6), ('Title', 28, NAVY, 0, 6), ('Heading 1', 15, BLUE, 12, 4), ('List Bullet', 10.5, NAVY, 0, 3)):
        st = d.styles[name]; st.font.name, st.font.size, st.font.color.rgb = FONT, Pt(size), color
        rpr = st.element.get_or_add_rPr(); f = rpr.find(qn('w:rFonts'))
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): f.set(qn(a), FONT)
        for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'): f.attrib.pop(qn(a), None)
        st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(before), Pt(after)
    b = d.styles['Title'].element.find('.//' + qn('w:pBdr'))
    if b is not None: b.getparent().remove(b)
    d.add_paragraph(title, 'Title'); d.add_paragraph(intro)
    p = s.footer.paragraphs[0]; p.text = 'Free template from Solertic, solertic.com. Use it and change it as you like.'; p.runs[0].font.size = Pt(8.5)
    return d


def shade(cell, color):
    e = OxmlElement('w:shd'); e.set(qn('w:val'), 'clear'); e.set(qn('w:color'), 'auto'); e.set(qn('w:fill'), color); cell._tc.get_or_add_tcPr().append(e)


def table(d, rows, widths, head=None):
    t = d.add_table(rows=0, cols=len(widths)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    b = OxmlElement('w:tblBorders')
    for k in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement(f'w:{k}'); e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), 'BFD6F2'); b.append(e)
    t._tbl.tblPr.append(b)
    for i, row in enumerate(([head] if head else []) + rows):
        r = t.add_row()
        for j, (c, w) in enumerate(zip(r.cells, widths)):
            c.width = Cm(w); p = c.paragraphs[0]; p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(4)
            run = p.add_run(row[j]); run.font.size = Pt(10); run.bold = bool(head and i == 0) or (j == 0 and len(widths) == 2)
            if (head and i == 0) or (j == 0 and len(widths) == 2): shade(c, 'EDF5FF')
        e = OxmlElement('w:cantSplit'); r._tr.get_or_add_trPr().append(e)
        if len(widths) == 2: r.height = Cm(1.05)
        if head and i == 0:
            e = OxmlElement('w:tblHeader'); e.set(qn('w:val'), 'true'); r._tr.get_or_add_trPr().append(e)
    for c, w in zip(t.columns, widths): c.width = Cm(w)
    if head: d.add_paragraph().paragraph_format.space_after = Pt(0)


def website_brief():
    d = doc('Website Brief', 'Fill in what you know and leave the rest blank. Two pages of clear answers are enough for a team to give you a scope and a price.')
    for h, rows in (
        ('Your Organization', [('Name and what you do', ''), ('Current website, if any', ''), ('Who approves the website', ''), ('Who will update it afterwards', '')]),
        ('Why Now', [('What is not working today', ''), ('What should be different one year after launch', ''), ('Fixed dates, such as an event or a grant deadline', '')]),
        ('Visitors', [('Main group, and what they come to do', ''), ('Second group, and what they come to do', ''), ('Languages needed', ''), ('Accessibility requirements you must meet', '')]),
        ('Pages and Content', [('Pages you know you need', ''), ('Text: ready, needs editing or needs writing', ''), ('Photos and logo files: what you already have', ''), ('Documents to publish, and roughly how many', '')]),
        ('What It Must Do', [('Must have (for example: online payments, bookings, donations)', ''), ('Nice to have', ''), ('Systems it must connect to', '')]),
        ('Budget and Decision', [('Budget range', ''), ('Decision date', ''), ('Launch date', ''), ('Three websites you like, and what you like about each', '')])):
        d.add_heading(h, 1).paragraph_format.keep_with_next = True; table(d, rows, [6.2, 10.8])
    d.save(f'{OUT}/website-brief-template.docx')


def ai_policy():
    d = doc('How Our Team Uses AI', 'A starting policy for teams that use AI tools at work. Replace the words in [brackets], delete what does not apply, and have the people responsible for privacy and legal matters review it before you adopt it.')
    for h, items in (
        ('Purpose', ['[Organization] allows staff to use approved AI tools to work faster. People stay responsible for everything we publish, send or decide.']),
        ('Tools We Allow', None),
        ('What Never Goes Into an AI Tool', ['Passwords, access keys and security details.', 'Personal information about clients, staff or the people we serve, unless [role] has approved the tool for it.', 'Confidential documents from clients or partners, unless our agreement with them allows it.', '[Add your own]']),
        ('Before You Use an Answer', ['Check facts, numbers, names and quotes against the source.', 'Read it for bias, and for anything that could harm or exclude people.', 'Rewrite it so it is accurate and sounds like us.', 'A person approves anything that affects someone’s rights, money, health or job.']),
        ('Tell People', ['Say so when AI wrote a substantial part of something we publish, or when a person is talking to an AI assistant.', 'Tell a client before using AI on their confidential work.']),
        ('If Something Goes Wrong', ['Stop, and tell [name and contact] the same day. Reporting a mistake early is never punished.']),
        ('Owner and Review', ['Owner: [role]. In effect from: [date]. Reviewed every [six] months and whenever we add a tool.'])):
        d.add_heading(h, 1)
        if items is None: table(d, [['[Tool]', '[For example: drafts, summaries]', '[For example: public information only]'], ['', '', ''], ['', '', '']], [4.6, 6.2, 6.2], ['Tool', 'Use it for', 'What may go into it'])
        elif len(items) == 1: d.add_paragraph(items[0])
        else:
            for i in items: d.add_paragraph(i, 'List Bullet')
    d.save(f'{OUT}/ai-policy-template.docx')


def handoff():
    d = doc('Before Your Report Goes to Design', 'Tick these off before you send the files. Every one that is settled now saves a round of changes later.')
    for h, items in (
        ('Text', ['The text is final and approved by everyone who must approve it.', 'Headings are marked by level, and the order is settled.', 'Every number in the text matches the tables and charts.', 'Acronyms are spelled out the first time.']),
        ('Charts and Tables', ['The data behind each chart is included as a spreadsheet, not as a picture.', 'Each chart has one message, a title and a source.', 'Units, dates and rounding are the same throughout.']),
        ('Photos', ['Photos are the original files, not copies pasted into Word.', 'Consent is recorded for the people shown, and captions and credits are written.']),
        ('Logos and Visibility', ['Partner and donor logos are included as vector files (SVG, EPS or PDF).', 'You have the donor’s current visibility rules, and know who checks against them.']),
        ('Format', ['Page size, print or screen, and languages are decided.', 'Accessibility needs are known, such as a tagged PDF and descriptions for images.', 'One person collects all comments and sends them together.'])):
        d.add_heading(h, 1)
        for i in items:
            p = d.add_paragraph(); p.paragraph_format.left_indent, p.paragraph_format.first_line_indent, p.paragraph_format.space_after = Cm(0.75), Cm(-0.75), Pt(4)
            r = p.add_run('☐'); r.font.name = 'Segoe UI Symbol'; p.paragraph_format.tab_stops.add_tab_stop(Cm(0.75)); p.add_run('\t' + i)
    d.save(f'{OUT}/report-design-checklist.docx')


def tracker():
    wb = Workbook(); ws = wb.active; ws.title = 'Indicators'
    head = ['Indicator', 'Level', 'Unit', 'Baseline', 'Target', 'Q1', 'Q2', 'Q3', 'Q4', 'Result so far', 'Progress to target', 'Status', 'Source and notes']
    fill, line = PatternFill('solid', fgColor='0B1F45'), Side(style='thin', color='BFD6F2')
    ws['A1'] = 'Indicator Tracker'; ws['A1'].font = Font(name=FONT, size=20, bold=True, color='0B1F45'); ws.row_dimensions[1].height = 34
    ws['A2'] = 'Fill in the white cells. Enter what was added in each quarter. The blue columns work themselves out. The first three rows are examples: replace them.'
    ws['A2'].font = Font(name=FONT, size=10, color='0B1F45')
    rows = [['Example: people trained', 'Output', 'People', 0, 400, 90, 120], ['Example: clinics reporting on time', 'Outcome', 'Clinics', 12, 40, 6, 9], ['Example: community meetings held', 'Output', 'Meetings', 0, 24, 6, 7]]
    for j, h in enumerate(head, 1):
        c = ws.cell(4, j, h); c.font, c.fill, c.alignment = Font(name=FONT, size=10, bold=True, color='FFFFFF'), fill, Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[4].height = 32
    for i in range(24):
        r = 5 + i
        for j, v in enumerate(rows[i] if i < len(rows) else [], 1): ws.cell(r, j, v)
        ws[f'J{r}'] = f'=IF(OR(A{r}="",COUNT(F{r}:I{r})=0),"",N(D{r})+SUM(F{r}:I{r}))'
        ws[f'K{r}'] = f'=IF(OR(J{r}="",E{r}="",E{r}=D{r}),"",(J{r}-D{r})/(E{r}-D{r}))'
        ws[f'L{r}'] = f'=IF(K{r}="","",IF(K{r}>=1,"Reached",IF(K{r}>=COUNT(F{r}:I{r})/4,"On track","Behind")))'
        ws[f'K{r}'].number_format = '0%'
        for j in range(1, 14):
            c = ws.cell(r, j); c.font, c.border, c.alignment = Font(name=FONT, size=10, color='0B1F45'), Border(bottom=line, right=line), Alignment(wrap_text=j in (1, 13), vertical='center')
            if j in (10, 11, 12): c.fill = PatternFill('solid', fgColor='EDF5FF')
        ws.row_dimensions[r].height = 22
    for col, w in zip('ABCDEFGHIJKLM', (36, 12, 12, 10, 10, 8, 8, 8, 8, 12, 13, 12, 34)): ws.column_dimensions[col].width = w
    dv = DataValidation(type='list', formula1='"Output,Outcome,Impact"', allow_blank=True); ws.add_data_validation(dv); dv.add('B5:B28')
    ws.conditional_formatting.add('K5:K28', DataBarRule(start_type='num', start_value=0, end_type='num', end_value=1, color='5CB8FF'))
    ws.freeze_panes = 'B5'; ws.sheet_view.showGridLines = False
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.title, wb.properties.creator = 'Indicator Tracker', 'Solertic'
    wb.save(f'{OUT}/indicator-tracker.xlsx')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    website_brief(); ai_policy(); handoff(); tracker()
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', OUT, f'{OUT}/report-design-checklist.docx'], check=True, capture_output=True)
    print(sorted(os.listdir(OUT)))
