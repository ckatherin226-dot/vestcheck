"""Python-native UI: capture, inspect, review and export."""
import os
import hashlib
from .database import init, history, get_reviews, record_review, REVIEW_STATES
from .demo import sample_report
from .errors import Problem
from .image_processing import image_data_url, normalize_image
from .inspection import analyze
from .regulations import NOTICE, RULES
from .reporting import export_json
from .pdf_export import export_pdf

HEAD = {'unknown': 'Unknown – confirm hazards', 'required': 'Required – hazard or site policy', 'not_required': 'Not required – reviewer-established'}
VEST = {'unknown': 'Unknown – confirm policy', 'site': 'Required – site policy', 'road': 'Required – road / highway work zone', 'not_required': 'Not required – reviewer-established'}

def show_report(st, result):
    st.caption('FICTIONAL SAMPLE – NOT AI' if result['mode'] == 'demo' else 'AI OBSERVATIONS – HUMAN REVIEW REQUIRED')
    st.subheader(result['status'])
    st.caption(f"Site: {result['context']['site']} | Image quality: {result['quality']}")
    st.caption(f"Helmet policy: {result['context']['head']} | High-vis policy: {result['context']['vest']}")
    cols = st.columns(3)
    for col, label, key in zip(cols, ['People observed', 'Potential gaps', 'Other review cases'], ['people', 'flags', 'unclear']):
        col.metric(label, result['summary'][key])
    st.write(result['scene_notes'])
    if not result['workers']:
        st.warning('No people identified. This does not establish that the area is safe.')
    for worker in result['workers']:
        with st.expander(f"Person {worker['id']} – {worker['location']} – {worker['status']}", expanded=True):
            st.write(f"Helmet: {worker['helmet']} | High-vis apparel: {worker['vest']}")
            st.write(worker['notes'])
            for issue in worker['issues']:
                st.write('• ' + issue)
    st.subheader('Recommended next steps')
    for action in result['actions']:
        st.write('• ' + action)
    st.warning(result['notice'])
    st.subheader('Human review')
    if result['mode'] == 'demo':
        st.caption('Fictional samples cannot be recorded as actual inspections.')
        reviews = []
    else:
        st.caption('Record your review of the observations, not a legal compliance decision. Do not include personal identifiers.')
        with st.form('review_' + result['id'], clear_on_submit=True):
            outcome = st.selectbox('Review outcome', REVIEW_STATES)
            notes = st.text_area('Findings and corrective-action notes', max_chars=2000)
            if st.form_submit_button('Save review'):
                try:
                    record_review(result['id'], outcome, notes)
                    st.success('Review recorded.')
                except Problem as exc:
                    st.error(exc.message)
        reviews = get_reviews(result['id'])
        if not reviews:
            st.warning('No saved human review.')
        for review in reviews:
            st.write(review['created'] + ' | ' + review['outcome'])
            st.write(review['notes'])
    export = dict(result, reviews=reviews)
    pdf_col, json_col = st.columns(2)
    pdf_col.download_button('Download PDF report', export_pdf(export), f"vestcheck-{result['id']}.pdf", 'application/pdf')
    json_col.download_button('Download JSON', export_json(export), f"vestcheck-{result['id']}.json", 'application/json')

def main():
    import streamlit as st
    st.set_page_config(page_title='VestCheck', page_icon='⛑️', layout='wide')
    init()
    st.title('VestCheck | Construction PPE screening')
    st.warning(NOTICE)
    ready = bool(os.environ.get('OPENAI_API_KEY'))
    st.caption('Live AI credentials configured (connection not yet verified)' if ready else 'Live AI unavailable — configure OPENAI_API_KEY. Fictional sample available.')
    left, right = st.columns([1, 1.25])
    with left:
        st.subheader('01 / Capture site evidence')
        source = st.radio('Image source', ['Upload', 'Camera'], horizontal=True)
        photo = st.file_uploader('Site photograph', type=['jpg', 'jpeg', 'png', 'webp']) if source == 'Upload' else st.camera_input('Take a site photo')
        site = st.text_input('Site / project', max_chars=100)
        head = st.selectbox('Head protection requirement', list(HEAD), format_func=HEAD.get)
        vest = st.selectbox('High-visibility clothing requirement', list(VEST), format_func=VEST.get)
        consent = st.checkbox('I am authorized to send this photo to the AI provider. Findings are stored locally; provider data policies apply.')
        raw = photo.getvalue() if photo is not None else b''
        signature = (source, hashlib.sha256(raw).hexdigest(), site, head, vest)
        if st.session_state.get('input_signature') != signature:
            st.session_state['result'] = None
            st.session_state['input_signature'] = signature
        data_url = None
        if photo is not None:
            try:
                data_url = image_data_url(raw, photo.type)
                normalize_image(data_url)
                st.image(raw, caption='Selected photograph')
            except Problem as exc:
                data_url = None
                st.error(exc.message)
        if st.button('Analyze photo', type='primary', disabled=not (ready and data_url and consent)):
            st.session_state['result'] = None
            try:
                with st.spinner('Analyzing photograph…'):
                    st.session_state['result'] = analyze({'image': data_url, 'site': site, 'head': head, 'vest': vest, 'consent': consent})
            except Problem as exc:
                st.error(exc.message)
            except Exception:
                st.error('Inspection failed. No safety determination was made.')
        if st.button('Try fictional sample'):
            st.session_state['result'] = sample_report()
        st.caption('Sample results never describe the uploaded photograph.')
        st.subheader('Saved inspections')
        for item in history():
            if st.button(f"{item['context']['site']} | {item['created'][:19]}", key=item['id']):
                st.session_state['result'] = item
                st.session_state['historical_id'] = item['id']
    with right:
        st.subheader('02 / Screening results')
        result = st.session_state.get('result')
        if result:
            if result['id'] == st.session_state.get('historical_id'):
                st.info('Historical report — not the current photograph.')
            show_report(st, result)
        else:
            st.info('Upload a photograph or try the fictional sample.')
        st.subheader('03 / Regulatory references')
        for rule in RULES:
            st.markdown(f"[{rule['title']}]({rule['url']})")
        st.caption('High-visibility apparel requirements depend on the task, hazards and applicable policy.')
