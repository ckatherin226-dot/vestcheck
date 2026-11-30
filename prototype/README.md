# VestCheck Python application

The single supported prototype interface is Streamlit. This photo-screening implementation uses a hosted vision API; it does not require a trained local model.

## GitHub Codespaces

Choose Code > Codespaces > Create codespace. Dependencies are installed by the development container. Run:

```bash
cd prototype
python -m streamlit run app.py --server.address 0.0.0.0
```

Open forwarded port 8501, keep the port private, and use **Try fictional sample** for a credential-free demonstration.

Add OPENAI_API_KEY as a Codespaces secret scoped to the repository and restart for live analysis. API billing and model access are required. OPENAI_MODEL is optional (default gpt-4.1-mini). Never commit credentials. The .env.example is informational and is not automatically loaded.

## Local setup

Use Python 3.11 or 3.12. From this directory, create and activate a virtual environment, then:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open http://127.0.0.1:8501. Set OPENAI_API_KEY in the process environment for live analysis.

## Modules

| File | Responsibility |
| --- | --- |
| app.py | Entry point |
| siteguard/frontend.py | Capture, results, history and human review |
| siteguard/ai_engine.py | Hosted vision integration |
| siteguard/image_processing.py | Image validation and normalization |
| siteguard/regulations.py | Site policy and OSHA references |
| siteguard/inspection.py | Inspection orchestration |
| siteguard/reporting.py | Structured concerns and JSON export |
| siteguard/pdf_export.py | PDF report generation |
| siteguard/database.py | Local SQLite reports and append-only review history |
| siteguard/demo.py | Fictional sample, never actual inference |
| siteguard/config.py, errors.py | Configuration and error handling |

## Tests

```bash
python -m compileall -q app.py siteguard tests
python -m unittest discover -v
```

Tests cover image validation, policy evaluation, mocked AI, persistence, PDF generation and Streamlit smoke testing. They do not establish real-image detection accuracy.

## Safety and privacy

A photo cannot certify PPE or a safe site. Human decisions record a review of the screening findings, not legal compliance or work authorization. The original AI observations are preserved; later review notes are appended and included in exports. The fictional sample is never saved as real inspection data.

Only authorized photos may be sent to the provider. SQLite stores findings and review notes, not photographs. PDF reports contain text findings, not annotated photo evidence. Avoid personal identifiers in site names and notes. This is a single-user prototype: no identity authentication, production audit guarantees, or managed retention. Keep it private. Native mobile, continuous video, an independently validated local model and deployment security remain future work.
