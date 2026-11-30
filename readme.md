
# HCLTech AutoGen HR Recruitment Studio

An AI-powered recruitment assistant built with **Microsoft AutoGen AgentChat** and **Streamlit** using the **RCTFR (Role, Context, Task, Format, Rules)** prompt engineering framework.

## Architecture

### 1. Core CLI Agent (`hr_agent.py`)
- Uses `AssistantAgent` (`gpt-4o-mini`) with `system_message="You are an HR assistant."`
- Generates a structured 5-line Job Description for a **Junior Python Developer** via `asyncio` and `Console`.

### 2. Real-Time HCLTech Recruitment Studio (`streamlit_hr_studio.py`)
- **JD Architect (`AssistantAgent`):** Fetches role/experience compensation benchmarks (`0–1` to `6+` years), audits for inclusive language, and exports clean Markdown & ATS-ready plain text.
- **Brand Design Studio (`BaseChatAgent`):** Composites custom HCLTech logos and templates (*Cobalt & White* and *Deep Violet Hero*) and emits a true `MultiModalMessage` (`[summary_text, AGImage]`).
- **Social Publisher (`AssistantAgent`):** Generates platform-specific LinkedIn/Instagram hooks and publishes approved hiring cards.

## Quickstart

1. **Clone & create a virtual environment:**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/AutoGen-HR.git
   cd AutoGen-HR
   python3 -m venv venv
   source venv/bin/activate