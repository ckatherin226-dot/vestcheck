"""Downloadable, paginated text report; does not certify safety."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

def export_pdf(result):
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles['Title'].textColor = colors.HexColor('#183f34')
    items = []
    def add(text, style='BodyText'):
        # Escape all externally provided strings; only explicit breaks are markup.
        safe = escape(str(text)).replace('\n', '<br/>')
        items.extend([Paragraph(safe, styles[style]), Spacer(1, 6)])
    add('VestCheck | PPE screening report', 'Title')
    add('FICTIONAL SAMPLE – NOT AI' if result['mode'] == 'demo' else 'AI OBSERVATIONS – HUMAN REVIEW REQUIRED', 'Heading2')
    add('Report ID: ' + result['id'])
    add('Created (UTC): ' + result['created'])
    add('Model: ' + result['model'])
    add('Site: ' + result['context']['site'])
    add('Helmet policy: ' + result['context']['head'] + ' | High-visibility policy: ' + result['context']['vest'])
    add('Image quality: ' + result['quality'])
    add(result['status'], 'Heading2')
    add(result['notice'])
    add(result['scene_notes'])
    counts = result['summary']
    add(f"People observed: {counts['people']} | Potential gaps: {counts['flags']} | Other review cases: {counts['unclear']}")
    for worker in result['workers']:
        add(f"Person {worker['id']} – {worker['location']}", 'Heading3')
        add(f"Helmet: {worker['helmet']} | High-visibility apparel: {worker['vest']} | Status: {worker['status']}")
        add(worker['notes'])
        for issue in worker['issues']:
            add(issue)
    add('Human review history', 'Heading2')
    reviews = result.get('reviews', [])
    if not reviews:
        add('No recorded human review. Independent verification required.')
    for review in reviews:
        add(review['created'] + ' | ' + review['outcome'], 'Heading3')
        add(review['notes'])
    add('Corrective guidance', 'Heading2')
    for action in result['actions']:
        add(action)
    add('References', 'Heading2')
    for rule in result['rules']:
        add(rule['title'] + ': ' + rule['url'])
    add('This report contains text observations only; no photographic evidence is embedded.')
    def footer(canvas, doc):
        canvas.setFont('Helvetica', 8)
        canvas.drawString(54, 32, 'VestCheck | Screening only – no safety certification')
        canvas.drawRightString(letter[0]-54, 32, f'Page {doc.page}')
    SimpleDocTemplate(buffer, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=48, title='VestCheck PPE screening report').build(items, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()
