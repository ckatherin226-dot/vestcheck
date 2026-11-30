# VestCheck / SiteGuard Python prototype

This is an optional photo-based Python MVP alongside the existing VestCheck mobile and model-development roadmap. It uses a hosted vision API, **not** the planned trained on-device YOLO model. It does not replace the existing model preparation work or implement native mobile/live video. A simplified browser interface is included in addition to the Python Streamlit UI.

## Start in GitHub Codespaces

1. Select this branch and choose Code > Codespaces > Create codespace.
2. In the terminal run:
   
       cd prototype
       python -m streamlit run app.py --server.address 0.0.0.0

3. Open forwarded port 8501 in the Ports panel. Keep port visibility **Private**. Use only your own authorized development environment, not a shared production deployment.
4. Choose Try fictional sample for a credential-free demonstration.

To enable real photo analysis, create an OPENAI_API_KEY as a Codespaces secret scoped to this repository and restart the codespace. API access, billing, and a compatible vision model are required. Never paste the key into source files, browser JavaScript, or commits. OPENAI_MODEL is optional (default gpt-4.1-mini).

## Local development

Python 3.11 or 3.12 recommended.

    cd prototype
    python -m venv .venv
    # Activate .venv using your platform's shell.
    python -m pip install -r requirements-ui.txt
    python -m streamlit run app.py --server.address 127.0.0.1

Alternative local browser interface:

    python -m pip install -r requirements.txt
    python server.py

Open http://127.0.0.1:8000. This interface supports JSON download and browser print/PDF. Set OPENAI_API_KEY in the server environment for live inference. The .env.example is informational, not automatically loaded.

## Edit the code

- app.py — Python frontend entry point
- siteguard/frontend.py — upload/camera, dashboard, review guidance and export
- siteguard/web_api.py and web/index.html — alternate local browser and API
- siteguard/image_processing.py — validate and normalize photographs
- siteguard/ai_engine.py — vision API and structured observations
- siteguard/regulations.py — selected PPE policies and OSHA references
- siteguard/reporting.py — potential concerns, review status, corrective guidance
- siteguard/inspection.py — pipeline orchestration
- siteguard/database.py — SQLite findings and history
- siteguard/demo.py — fictional sample, never used as actual inference
- siteguard/config.py and errors.py — shared settings and exceptions
- tests/ — unit, integration, HTTP and optional Streamlit smoke tests

Run from prototype:

    python -m compileall -q app.py server.py siteguard tests
    python -m unittest discover -v

GitHub Actions is configured to run these checks on Python 3.11 and 3.12. No live provider credentials are used by the automated tests. The earlier local modular backend passed 14 tests; the updated GitHub version needs its own CI verification.

## Safety and privacy

Visual screening is not an OSHA compliance determination, authorization to work or worker disciplinary system. A qualified reviewer must independently verify actual hazards, applicable requirements, PPE fit, condition and certification. High-visibility apparel is not universally required. The system distinguishes present, absent and unclear and does not treat an empty detection as safety evidence.

Photo analysis is opt-in and transmits a normalized image to the API provider; provider policies apply. SQLite stores observations, not photographs. Do not upload private worker photos, inspection data, keys, model artifacts or datasets to this public repository. Do not expose this single-user development prototype publicly; it lacks production authentication, access control, retention management, audit trails and supervisor approval workflow. Live accuracy and the new UI must be validated before real-world use.

The existing repository's local-first mobile architecture remains unchanged. Any transition to this hosted API in a real product requires a separate architecture and privacy decision.
