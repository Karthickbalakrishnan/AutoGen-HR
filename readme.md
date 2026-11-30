# HCLTech AutoGen HR Recruitment Studio

An AI-assisted recruitment content studio built with **Microsoft AutoGen AgentChat**, **OpenAI**, and **Streamlit**. It helps talent teams create structured job descriptions, branded hiring-card artwork, and social-ready recruitment copy from a consistent role brief.

> **Prototype notice:** This project is a demonstration of an agent-assisted recruitment workflow. Compensation figures are predefined reference values in the application, not live market data. The social publishing function currently returns a simulated publication response; it does not connect to LinkedIn or Instagram. Review all generated content and figures before external use.

## At a glance

- **Three deliverables:** job descriptions, branded hiring cards, and social-media copy.
- **Three AutoGen-based agents:** JD Architect, Brand Design Studio, and Social Publisher.
- **Two visual templates:** HCLTech Cobalt & White and Deep Violet Hero.
- **Structured prompt design:** the workflow uses RCTFR—Role, Context, Task, Format, and Rules.
- **Interactive experience:** configure role details and preview agent output in a Streamlit interface.

## RCTFR framework

The studio uses RCTFR to make recruitment-generation requests explicit and repeatable:

| Element | How the studio applies it |
| --- | --- |
| **Role** | Assigns the model a focused responsibility, such as senior technical talent acquisition partner, employer-brand designer, or employer-branding specialist. |
| **Context** | Supplies the company, practice area, role title, experience tier, location, and relevant skills. |
| **Task** | Defines the requested outcome: draft a job description, create a hiring card, or prepare social copy. |
| **Format** | Specifies the output form, including publication-ready Markdown, a multimodal image and summary, or platform-oriented post text. |
| **Rules** | Applies workflow constraints, such as using role presets, auditing selected exclusionary terms, following the selected brand template, and avoiding Markdown code fences in generated content. |

## How it works

1. **Configure a role** — select a practice area and experience tier, choose or enter a role title, set a location, and edit the skills list.
2. **Choose a deliverable** — generate a Markdown job description, a branded hiring card, or social-media copy.
3. **Review the result** — inspect the output and tool logs in the Streamlit app, then download available files.

### Agents and outputs

- **JD Architect (`AssistantAgent`)** — uses role and experience presets, drafts a structured job description, checks for a small set of configured terms, and saves approved Markdown as `hcltech_jd.md`. The app also presents plain text suitable for copying into an ATS.
- **Brand Design Studio (`BaseChatAgent`)** — renders a 1080 × 1080 recruitment card using Pillow and returns a multimodal AutoGen message containing a text summary and image. The generated image is saved as `hcltech_hiring_card.png`.
- **Social Publisher (`AssistantAgent`)** — creates recruitment caption text and invokes the project's simulated publishing tool. No external social network API is configured.

The configured compensation bands and role/skill presets are embedded in the application. Treat them as illustrative starting points and verify them with authorized, current sources before publishing.

## Repository contents

| Path | Description |
| --- | --- |
| `streamlit_hr_studio.py` | Streamlit recruitment studio and agent workflows. |
| `hr_agent.py` | Additional AutoGen HR agent script. |
| `requirements.txt` | Python package dependencies. |
| `junior_python_developer_jd.md` | Example job-description artifact. |
| `base_template.png`, `raw_bg.png`, `role_brief.png`, `branded_hiring_card.png` | Sample visual and workflow assets. |
| `autogen_multimodal_tools_workflow.html` | Workflow visualization. |

## Requirements

- Python 3.10 or later
- An OpenAI API key with access to `gpt-4o-mini`
- Packages listed in `requirements.txt`

## Setup

Clone the repository and create an isolated Python environment:

```bash
git clone https://github.com/Karthickbalakrishnan/AutoGen-HR.git
cd AutoGen-HR
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create a `.env` file in the project root and add your API key:

```dotenv
OPENAI_API_KEY=your_openai_api_key
```

Keep `.env` private. Do not commit API keys or other credentials to source control.

## Run the application

Start the Streamlit studio from the repository root:

```bash
streamlit run streamlit_hr_studio.py
```

Streamlit will print a local URL in the terminal. Open that URL in your browser, configure a role, and generate a deliverable.

## Generated files

Depending on the selected workflow, the app may create these files in its current working directory:

- `hcltech_jd.md` — approved job description in Markdown.
- `hcltech_hiring_card.png` — generated recruitment card.
- `hcl_base_template.png` — intermediate card canvas.
- `company_logo.png` — uploaded logo saved for card composition.

Generated files may be overwritten by later runs. Move or rename anything you need to keep.

## Responsible use

- Treat generated text and artwork as drafts; have a qualified recruiter review them before use.
- Verify role requirements, compensation, location, and any company or brand claims against approved sources.
- The configured language audit checks only a limited list of terms and is not a comprehensive bias or accessibility review.
- Do not use the generated content as the sole basis for candidate evaluation or employment decisions.
- Use only logos and other assets you are authorized to use, and follow applicable privacy and data-handling requirements.

## Troubleshooting

- **Missing API key:** confirm `OPENAI_API_KEY` is present in the environment or project `.env` file and restart Streamlit.
- **Dependency/import errors:** activate the project virtual environment and reinstall `requirements.txt`.
- **Model access errors:** verify your OpenAI account has access to the configured model and that the API key is valid.
- **Logo or font differences:** card rendering uses a fallback font when the configured system font is unavailable; results may vary across environments.

## License

This project is distributed under the [MIT License](LICENSE).
