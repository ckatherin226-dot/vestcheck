# VestCheck

AI-assisted construction PPE screening for site safety teams.

## Run the working Python prototype

[![Python prototype checks](https://github.com/ckatherin226-dot/vestcheck/actions/workflows/siteguard-prototype.yml/badge.svg)](https://github.com/ckatherin226-dot/vestcheck/actions/workflows/siteguard-prototype.yml)

Open the repository in a private GitHub Codespace (Code > Codespaces), then run:

```bash
cd prototype
python -m streamlit run app.py --server.address 0.0.0.0
```

Open the forwarded port 8501 and keep it private. The **Try fictional sample** button works without credentials. For real photo analysis, set OPENAI_API_KEY in your Codespaces secrets and restart; authorized API access and billing are required.

For local Python installation and tests, see [prototype setup](prototype/README.md).

## What works today

- Photo upload and camera capture; validated images are transmitted to a hosted vision API only with explicit authorization.
- Per-person visual observations of helmets and high-visibility apparel.
- Configurable site PPE policies, potential concern flags, and corrective-action suggestions.
- Local SQLite inspection history, append-only human review notes, and downloadable PDF/JSON reports.

The prototype is a **single-user development application**, not a certified OSHA inspector, a trained VestCheck model, a native mobile app, or live video monitoring. An image cannot prove equipment certification, fit, condition or overall site safety. Human verification is always required. Do not use this tool to authorize work or discipline workers.

## Repository layout

| Directory | Purpose |
| --- | --- |
| [prototype/](prototype/) | Runnable Python application, dependencies and application tests |
| [model/](model/) | Dataset acquisition, auditing, preparation and future model training |
| [tests/](tests/) | Dataset development tests |
| [mobile/](mobile/) | Future native mobile application boundary |
| [docs/](docs/) | Architecture, requirements, datasets, evaluation and roadmap |
| .github/workflows/ | Continuous integration |
| .devcontainer/ | GitHub Codespaces configuration |

## Development direction

The existing mobile-first architecture and on-device model development remain the long-term plan. The hosted photo prototype is an optional implementation for validating the workflow while the custom model is developed. It is not a replacement for the model work.

See [roadmap](docs/ROADMAP.md), [architecture](docs/ARCHITECTURE.md), [requirements](docs/REQUIREMENTS.md), [datasets](docs/DATASETS.md) and [evaluation](docs/EVALUATION.md).

## Privacy and collaboration

This repository is public. Never commit API keys, real construction photos, inspection records, private datasets, reports, or model weights. Use private development environments and authorized images. Provider data policies apply. The application lacks production authentication, access control, and managed retention; keep it off public endpoints.

Use feature branches and pull requests; automated tests run on Python 3.11 and 3.12.
