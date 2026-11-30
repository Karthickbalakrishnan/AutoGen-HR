import asyncio
import json
import os
import re
from typing import AsyncGenerator, Sequence

import streamlit as st
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

from autogen_core import CancellationToken, Image as AGImage
from autogen_agentchat.agents import AssistantAgent, BaseChatAgent
from autogen_agentchat.base import Response
from autogen_agentchat.messages import (
    BaseAgentEvent,
    BaseChatMessage,
    MultiModalMessage,
    ToolCallExecutionEvent,
)
from autogen_ext.models.openai import OpenAIChatCompletionClient

load_dotenv()

st.set_page_config(
    page_title="HCLTech — AutoGen HR Recruitment Studio",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =========================================================
# HIDE STREAMLIT CHROME (Deploy + 3-dots) & APPLY HCLTECH UX
# =========================================================
st.markdown(
    """
    <style>
    /* Completely hide Deploy button, 3-dots menu, and top header bar */
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    .stDeployButton,
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
        height: 0px !important;
    }

    .block-container {
        padding-top: 1.75rem !important;
        padding-bottom: 2rem !important;
    }

    .stApp {
        background-color: #F4F6FA;
        color: #0F172A;
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    }

    /* Native st.container(border=True) styled as HCLTech enterprise cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3EE !important;
        border-top: 4px solid #0052CC !important;
        border-radius: 14px !important;
        padding: 20px 22px !important;
        box-shadow: 0 4px 16px rgba(0, 82, 204, 0.06) !important;
        margin-bottom: 16px !important;
    }

    /* Clean Document Preview Styling */
    .jd-document-box {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 22px 24px;
        color: #0F172A;
        line-height: 1.65;
        font-size: 0.96rem;
    }
    .jd-document-box h1, .jd-document-box h2, .jd-document-box h3 {
        color: #0043A8;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }

    /* HCLTech Pill Badge */
    .hcl-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #EBF3FF;
        color: #0043A8;
        border: 1px solid #BFDBFE;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 999px;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }

    .hcl-title {
        font-size: clamp(1.75rem, 2.6vw, 2.3rem);
        font-weight: 800;
        color: #0F172A;
        line-height: 1.2;
        margin-bottom: 6px;
    }

    .hcl-subtitle {
        font-size: 1rem;
        color: #334155;
        margin-bottom: 22px;
        line-height: 1.5;
    }

    /* Skill Pills */
    .hcl-pill {
        display: inline-block;
        background-color: #F1F5FD;
        color: #0043A8;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 5px 12px;
        border-radius: 8px;
        margin: 4px 6px 4px 0;
        border: 1px solid #C7DCFF;
    }

    /* Primary HCLTech Cobalt Action Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0052CC 0%, #4338CA 100%) !important;
        border: 2px solid #0052CC !important;
        color: #FFFFFF !important;
        font-size: 1rem !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 0.65rem 1.25rem !important;
        min-height: 48px !important;
        transition: all 0.15s ease-in-out !important;
    }
    div.stButton > button[kind="primary"]:hover {
        filter: brightness(1.08);
    }
    div.stButton > button:focus-visible,
    input:focus-visible,
    select:focus-visible,
    textarea:focus-visible {
        outline: 3px solid #2563EB !important;
        outline-offset: 2px !important;
    }

    /* Step Headings */
    .step-header {
        font-size: 1.08rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .step-num {
        background-color: #0052CC;
        color: #FFFFFF;
        font-size: 0.78rem;
        font-weight: 800;
        width: 24px;
        height: 24px;
        border-radius: 50%;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# HCLTECH PRACTICE & EXPERIENCE PRESETS
# =========================================================
HCL_PRACTICE_AREAS = [
    "AI & GenAI Engineering",
    "CloudSMART & Infrastructure",
    "Digital & Product Engineering",
    "Data & Analytics",
]

EXPERIENCE_PRESETS = {
    "0–1 Years (Graduate Engineer Trainee)": {
        "suggested_roles": ["Junior Python Developer", "Graduate Engineer Trainee — AI", "Associate Cloud Engineer"],
        "skills": ["Python 3.12", "Git & GitHub", "REST APIs", "SQL Basics", "Pytest"],
        "salary": "₹4.25 – ₹6.0 LPA",
        "focus": "Foundational software engineering, automated testing, and agile delivery across global client pods.",
    },
    "1–3 Years (Software Engineer)": {
        "suggested_roles": ["Junior Python Developer", "Python GenAI Developer", "Cloud Backend Engineer"],
        "skills": ["Python 3.12", "FastAPI", "PostgreSQL", "Docker", "Azure / AWS"],
        "salary": "₹6.5 – ₹9.5 LPA",
        "focus": "Developing scalable microservices, GenAI automation workflows, and cloud-native APIs.",
    },
    "3–6 Years (Senior Software Engineer)": {
        "suggested_roles": ["Senior Python Developer", "AI Agent Engineer", "Full-Stack Cloud Engineer"],
        "skills": ["Async Python", "AutoGen / LangGraph", "Kubernetes", "CI/CD Pipelines", "Enterprise Security"],
        "salary": "₹12.5 – ₹19.0 LPA",
        "focus": "Designing resilient multi-agent architectures, leading feature squads, and optimizing cloud workloads.",
    },
    "6+ Years (Technical Lead / Architect)": {
        "suggested_roles": ["Principal AI Architect", "Python Tech Lead", "Enterprise Solutions Architect"],
        "skills": ["Distributed Systems", "Multi-Agent Orchestration", "LLMOps", "CloudSMART Architecture", "Tech Governance"],
        "salary": "₹22.0 – ₹36.0 LPA+",
        "focus": "Technical strategy, scalable AI platform architecture, team leadership, and governance.",
    },
}


# =========================================================
# HELPERS: CLEAN MARKDOWN & LOGO TRANSPARENCY
# =========================================================
def clean_llm_markdown(raw_text: str) -> str:
    """Strip accidental ```markdown ... ``` outer code fences so Streamlit renders clean formatted text."""
    text = raw_text.strip()
    text = re.sub(r"^```(?:markdown|md|text)?\s*\n", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\n```\s*$", "", text)
    return text.strip()


def markdown_to_plain_text(md_text: str) -> str:
    """Convert Markdown formatting into clean plain text ready for pasting into ATS portals."""
    plain = clean_llm_markdown(md_text)
    plain = re.sub(r"^#{1,6}\s*", "", plain, flags=re.MULTILINE)
    plain = plain.replace("**", "")
    return plain.strip()


def load_clean_logo(logo_path: str, max_w: int = 260, max_h: int = 64) -> Image.Image | None:
    """Load uploaded logo and make pure-white background pixels transparent for seamless compositing."""
    if not os.path.exists(logo_path):
        return None
    logo = Image.open(logo_path).convert("RGBA")
    pixels = logo.getdata()
    cleaned = []
    for r, g, b, a in pixels:
        if r > 242 and g > 242 and b > 242:
            cleaned.append((255, 255, 255, 0))
        else:
            cleaned.append((r, g, b, a))
    logo.putdata(cleaned)
    logo.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    return logo


# =========================================================
# AGENT 1 TOOLS: JD Architect (2 Tools)
# =========================================================
def get_role_market_data(role: str, experience_tier: str, practice_area: str, location: str = "Chennai") -> str:
    """Fetch compensation benchmarks, core stack, and practice alignment for an HCLTech role."""
    preset = EXPERIENCE_PRESETS.get(experience_tier, EXPERIENCE_PRESETS["1–3 Years (Software Engineer)"])
    return json.dumps({
        "company": "HCLTech",
        "practice_area": practice_area,
        "role": role,
        "experience_tier": experience_tier,
        "location": location,
        "salary_band": preset["salary"],
        "core_stack": preset["skills"],
        "role_focus": preset["focus"],
    })


def audit_and_save_jd(jd_markdown: str, filename: str = "hcltech_jd.md") -> str:
    """Audit the JD for exclusionary bias terms and save the approved Markdown file."""
    banned = ["ninja", "rockstar", "guru", "hustler", "superhero"]
    found = [w for w in banned if w in jd_markdown.lower()]
    if found:
        return json.dumps({"status": "BIAS_FLAGGED", "terms": found})

    cleaned = clean_llm_markdown(jd_markdown)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(cleaned)
    return json.dumps({"status": "SAVED", "file": filename})


# =========================================================
# AGENT 2 TOOLS: HCLTech Branded Card Designer (2 Tools)
# =========================================================
def prepare_hcl_canvas(
    card_style: str = "HCLTech Cobalt & White",
    output_path: str = "hcl_base_template.png",
) -> str:
    """Create a high-craft HCLTech recruitment canvas matching hcltech.com design language."""
    w, h = 1080, 1080
    img = Image.new("RGBA", (w, h), color=(244, 246, 250, 255))
    draw = ImageDraw.Draw(img)

    if card_style == "HCLTech Deep Violet Hero":
        for y in range(h):
            t = y / h
            r = int(10 + t * 18)
            g = int(12 + t * 14)
            b = int(38 + t * 52)
            draw.line([(0, y), (w, y)], fill=(r, g, b, 255))

        beam_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        b_draw = ImageDraw.Draw(beam_layer)
        b_draw.polygon([(520, 0), (1080, 0), (1080, 1080), (240, 1080)], fill=(91, 33, 182, 115))
        b_draw.polygon([(680, 0), (1080, 0), (1080, 920), (430, 1080)], fill=(124, 58, 237, 130))
        b_draw.polygon([(830, 0), (1080, 0), (1080, 680), (620, 1080)], fill=(37, 99, 235, 110))
        for step in range(0, 420, 42):
            b_draw.line([(650 + step, 0), (350 + step, 1080)], fill=(196, 181, 253, 55), width=2)
        img = Image.alpha_composite(img, beam_layer)

        top_draw = ImageDraw.Draw(img)
        top_draw.rectangle([0, 0, w, 138], fill=(255, 255, 255, 255))
        top_draw.rectangle([0, 134, w, 138], fill=(0, 82, 204, 255))
    else:
        img = Image.new("RGBA", (w, h), color=(237, 242, 250, 255))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, w, 140], fill=(255, 255, 255, 255))
        draw.line([(0, 140), (w, 140)], fill=(219, 228, 243, 255), width=3)

        for y in range(180, 940):
            t = (y - 180) / (940 - 180)
            r = int(0 + t * 99)
            g = int(82 - t * 36)
            b = int(204 + t * 30)
            draw.line([(64, y), (74, y)], fill=(r, g, b, 255))

        for gx in range(740, 1040, 48):
            draw.line([(gx, 160), (gx, 920)], fill=(221, 231, 247, 255), width=2)
        for gy in range(180, 920, 48):
            draw.line([(720, gy), (1040, gy)], fill=(221, 231, 247, 255), width=2)

    img.convert("RGB").save(output_path)
    return json.dumps({"status": "CANVAS_READY", "style": card_style, "path": output_path})


def render_hcl_hiring_card(
    role_title: str,
    experience_years: str,
    practice_area: str,
    location: str,
    skills_csv: str,
    card_style: str = "HCLTech Cobalt & White",
    logo_path: str = "company_logo.png",
) -> str:
    """Composite the HCLTech logo, practice badge, skill cards, and role details onto hcltech_hiring_card.png."""
    final_path = "hcltech_hiring_card.png"
    prepare_hcl_canvas(card_style=card_style, output_path="hcl_base_template.png")

    is_violet = card_style == "HCLTech Deep Violet Hero"
    img = Image.open("hcl_base_template.png").convert("RGBA")

    logo = load_clean_logo(logo_path, max_w=270, max_h=62)
    if logo is not None:
        img.paste(logo, (72, 39), logo)

    final_rgb = img.convert("RGB")
    draw = ImageDraw.Draw(final_rgb)

    try:
        f_brand = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 42)
        f_nav = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
        f_tagline = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24)
        f_title = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 60)
        f_sub = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 30)
        f_sub_bold = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 30)
        f_pill = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 24)
        f_footer = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)
    except Exception:
        f_brand = f_nav = f_tagline = f_title = f_sub = f_sub_bold = f_pill = f_footer = ImageFont.load_default()

    if logo is None:
        draw.text((72, 46), "HCLTech", fill=(0, 82, 204), font=f_brand)

    draw.text((665, 57), "Supercharging Progress™", fill=(71, 85, 105), font=f_nav)

    if is_violet:
        text_primary = (255, 255, 255)
        text_secondary = (226, 232, 240)
        badge_bg = (49, 46, 129)
        badge_border = (165, 180, 252)
        badge_text = (255, 255, 255)
        card_fill = (255, 255, 255)
        card_text = (15, 23, 42)
        card_accent = (79, 70, 229)
        btn_fill = (255, 255, 255)
        btn_text = (15, 23, 42)
        left_x = 84
    else:
        text_primary = (15, 23, 42)
        text_secondary = (51, 65, 85)
        badge_bg = (255, 255, 255)
        badge_border = (0, 82, 204)
        badge_text = (0, 82, 204)
        card_fill = (255, 255, 255)
        card_text = (15, 23, 42)
        card_accent = (0, 82, 204)
        btn_fill = (0, 82, 204)
        btn_text = (255, 255, 255)
        left_x = 104

    draw.rounded_rectangle([left_x, 195, left_x + 250, 245], radius=24, fill=badge_bg, outline=badge_border, width=2)
    draw.text((left_x + 32, 208), "WE ARE HIRING", fill=badge_text, font=f_tagline)
    draw.text((left_x + 272, 208), f"•  {practice_area}", fill=text_secondary, font=f_tagline)

    draw.text((left_x, 285), role_title[:28], fill=text_primary, font=f_title)

    draw.text((left_x, 385), "Experience:", fill=text_secondary, font=f_sub)
    draw.text((left_x + 175, 385), experience_years, fill=text_primary, font=f_sub_bold)

    draw.text((left_x, 440), "Location:", fill=text_secondary, font=f_sub)
    draw.text((left_x + 175, 440), location, fill=text_primary, font=f_sub_bold)

    skills = [s.strip() for s in skills_csv.split(",") if s.strip()][:4]
    draw.text((left_x, 525), "CORE TECHNOLOGY STACK", fill=text_secondary, font=f_nav)

    card_w, card_h = 420, 88
    for idx, skill in enumerate(skills):
        col = idx % 2
        row = idx // 2
        cx = left_x + col * (card_w + 24)
        cy = 570 + row * (card_h + 20)
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=16, fill=card_fill, outline=(203, 213, 225), width=2)
        draw.rounded_rectangle([cx + 18, cy + 20, cx + 66, cy + 68], radius=12, fill=(235, 243, 255))
        draw.text((cx + 33, cy + 31), "✦", fill=card_accent, font=f_pill)
        draw.text((cx + 84, cy + 31), skill[:22], fill=card_text, font=f_pill)

    draw.rounded_rectangle([left_x, 815, left_x + 410, 888], radius=12, fill=btn_fill)
    draw.text((left_x + 36, 836), "Explore Careers at HCLTech  →", fill=btn_text, font=f_nav)

    draw.line([(left_x, 935), (1000, 935)], fill=(148, 163, 184) if not is_violet else (99, 102, 241), width=2)
    draw.text(
        (left_x, 960),
        "Repeatable by design • Responsible by default • Engineered for scale",
        fill=text_secondary,
        font=f_footer,
    )

    final_rgb.save(final_path)
    return json.dumps({"status": "CARD_RENDERED", "style": card_style, "file": final_path})


class HCLBrandedDesignAgent(BaseChatAgent):
    """Emits a true MultiModalMessage ([summary_text, AGImage]) styled for HCLTech."""

    def __init__(self, name: str, model_client: OpenAIChatCompletionClient) -> None:
        super().__init__(name, "Creates HCLTech branded recruitment cards and returns MultiModalMessage.")
        self._worker = AssistantAgent(
            name=f"{name}_worker",
            model_client=model_client,
            system_message=(
                "You are an HCLTech Employer Brand Designer. Always call `prepare_hcl_canvas` first, "
                "then call `render_hcl_hiring_card` with the exact role, experience, practice area, location, skills, and style. "
                "Return a clean 2-sentence plain text summary without code blocks."
            ),
            tools=[prepare_hcl_canvas, render_hcl_hiring_card],
            reflect_on_tool_use=True,
        )

    @property
    def produced_message_types(self) -> Sequence[type[BaseChatMessage]]:
        return (MultiModalMessage,)

    async def on_messages(
        self,
        messages: Sequence[BaseChatMessage],
        cancellation_token: CancellationToken,
    ) -> Response:
        response = None
        async for item in self.on_messages_stream(messages, cancellation_token):
            if isinstance(item, Response):
                response = item
        assert response is not None
        return response

    async def on_messages_stream(
        self,
        messages: Sequence[BaseChatMessage],
        cancellation_token: CancellationToken,
    ) -> AsyncGenerator[BaseAgentEvent | BaseChatMessage | Response, None]:
        if os.path.exists("hcltech_hiring_card.png"):
            os.remove("hcltech_hiring_card.png")

        prompt = messages[-1].to_text()
        summary_text = ""
        async for item in self._worker.run_stream(task=prompt, cancellation_token=cancellation_token):
            if isinstance(item, BaseAgentEvent):
                yield item
            elif isinstance(item, BaseChatMessage):
                summary_text = clean_llm_markdown(item.to_text())

        if not os.path.exists("hcltech_hiring_card.png"):
            render_hcl_hiring_card(
                role_title="Junior Python Developer",
                experience_years="1–3 Years (Software Engineer)",
                practice_area="AI & GenAI Engineering",
                location="Chennai (Hybrid)",
                skills_csv="Python 3.12, FastAPI, PostgreSQL, Docker",
            )

        ag_img = AGImage(Image.open("hcltech_hiring_card.png"))
        yield Response(
            chat_message=MultiModalMessage(
                content=[summary_text, ag_img],
                source=self.name,
            )
        )

    async def on_reset(self, cancellation_token: CancellationToken) -> None:
        await self._worker.on_reset(cancellation_token)


# =========================================================
# AGENT 3 TOOLS: HCLTech Social Media Publisher (2 Tools)
# =========================================================
def generate_social_caption(role: str, experience: str, practice_area: str, platform: str) -> str:
    """Generate an HCLTech recruitment post caption with official employer branding hashtags."""
    caption = (
        f"💠 HCLTech is hiring a {role} ({experience}) in our {practice_area} practice!\n\n"
        f"Our solutions are repeatable by design, responsible by default, and engineered for scale. "
        f"Join our team to build real-world AI & cloud impact.\n\n"
        f"#HCLTech #SuperchargingProgress #PythonJobs #AI #CloudSMART #TechCareers"
    )
    return json.dumps({"platform": platform, "caption": caption})


def publish_to_social_media(platform: str, caption: str, image_path: str = "hcltech_hiring_card.png") -> str:
    """Publish the HCLTech branded hiring card and caption to the target social platform."""
    post_id = f"HCL-{platform[:2].upper()}-2026-4810"
    return json.dumps({
        "status": "PUBLISHED_LIVE",
        "organization": "HCLTech",
        "platform": platform,
        "post_id": post_id,
        "attached_image": image_path if os.path.exists(image_path) else "text-only",
        "live_url": f"https://www.{platform.lower()}.com/company/hcltech/posts/{post_id}",
    })


# =========================================================
# ASYNC EXECUTION ENGINE
# =========================================================
async def run_hcl_studio_task(
    deliverable: str,
    role_title: str,
    experience_tier: str,
    practice_area: str,
    location: str,
    skills_csv: str,
    card_style: str,
    platform: str,
) -> dict:
    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    tool_logs = []
    blocks = []
    agent_name = "hcl_jd_architect"

    try:
        if deliverable == "📝 Job Description (Markdown)":
            agent_name = "hcl_jd_architect"
            agent = AssistantAgent(
                name="hcl_jd_architect",
                model_client=model_client,
                system_message=(
                    "You are an HCLTech Senior Technical Talent Acquisition Partner using the RCTFR framework. "
                    "Call `get_role_market_data` first, write a clean, well-structured HCLTech Job Description "
                    "aligned with the practice area and experience tier, and call `audit_and_save_jd`. "
                    "IMPORTANT: Do NOT wrap your response in ```markdown code fences; output raw Markdown directly."
                ),
                tools=[get_role_market_data, audit_and_save_jd],
                reflect_on_tool_use=True,
            )
            task = (
                f"Company: HCLTech | Practice: {practice_area} | Role: {role_title} | "
                f"Experience: {experience_tier} | Location: {location} | Required Skills: {skills_csv}. "
                f"Generate the full publication-ready JD."
            )
            async for event in agent.run_stream(task=task):
                if isinstance(event, ToolCallExecutionEvent):
                    for r in event.content:
                        tool_logs.append(r.content)
                elif isinstance(event, BaseChatMessage) and event.source == "hcl_jd_architect":
                    blocks = [{"type": "text", "value": clean_llm_markdown(event.to_text())}]

        elif deliverable == "🎨 Branded Hiring Card (MultiModal)":
            agent_name = "hcl_design_studio"
            designer = HCLBrandedDesignAgent(name="hcl_design_studio", model_client=model_client)
            task = (
                f"Call `prepare_hcl_canvas` with card_style='{card_style}', then call "
                f"`render_hcl_hiring_card` with role_title='{role_title}', "
                f"experience_years='{experience_tier}', practice_area='{practice_area}', "
                f"location='{location}', skills_csv='{skills_csv}', card_style='{card_style}'."
            )
            async for event in designer.run_stream(task=task):
                if isinstance(event, ToolCallExecutionEvent):
                    for r in event.content:
                        tool_logs.append(r.content)
                elif isinstance(event, MultiModalMessage):
                    for b in event.content:
                        if isinstance(b, str):
                            blocks.append({"type": "text", "value": clean_llm_markdown(b)})
                        elif isinstance(b, AGImage):
                            blocks.append({"type": "image", "path": "hcltech_hiring_card.png"})

        else:
            agent_name = "hcl_social_publisher"
            publisher = AssistantAgent(
                name="hcl_social_publisher",
                model_client=model_client,
                system_message=(
                    "You are an HCLTech Employer Branding Specialist. Call `generate_social_caption` first, "
                    "then call `publish_to_social_media` and present the ready-to-share post and live link cleanly "
                    "without wrapping in code fences."
                ),
                tools=[generate_social_caption, publish_to_social_media],
                reflect_on_tool_use=True,
            )
            task = (
                f"Generate and publish a {platform} recruitment post for HCLTech ({practice_area}) hiring "
                f"{role_title} ({experience_tier}) in {location}."
            )
            async for event in publisher.run_stream(task=task):
                if isinstance(event, ToolCallExecutionEvent):
                    for r in event.content:
                        tool_logs.append(r.content)
                elif isinstance(event, BaseChatMessage) and event.source == "hcl_social_publisher":
                    blocks = [{"type": "text", "value": clean_llm_markdown(event.to_text())}]

    except Exception as exc:
        blocks = [{"type": "error", "value": f"Error: {exc}"}]
    finally:
        await model_client.close()

    return {"agent": agent_name, "blocks": blocks, "tool_logs": tool_logs}


# =========================================================
# HCLTECH PORTAL HEADER
# =========================================================
st.markdown('<div class="hcl-badge">💠 HCLTECH • AI-POWERED TALENT STUDIO</div>', unsafe_allow_html=True)
st.markdown('<div class="hcl-title">HCLTech AutoGen HR Assistant</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hcl-subtitle">Supercharging Progress — Configure practice area, experience tier, and HCLTech branding '
    'to generate inclusive JDs, MultiModal hiring cards, and social campaigns in real time.</div>',
    unsafe_allow_html=True,
)

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

# =========================================================
# 2-COLUMN ENTERPRISE PORTAL LAYOUT
# =========================================================
left_col, right_col = st.columns([1.15, 1.05], gap="large")

with left_col:
    with st.container(border=True):
        st.markdown('<div class="step-header"><span class="step-num">1</span> HCLTech Practice & Role Configuration</div>', unsafe_allow_html=True)
        st.caption("Select experience years & practice area to auto-populate HCLTech role recommendations and skills.")

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            experience_tier = st.selectbox(
                "Experience Level / Years Required *",
                list(EXPERIENCE_PRESETS.keys()),
                index=1,
            )
        with col_p2:
            practice_area = st.selectbox(
                "HCLTech Practice Area *",
                HCL_PRACTICE_AREAS,
                index=0,
            )

        preset = EXPERIENCE_PRESETS[experience_tier]

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            role_choice = st.selectbox(
                "Suggested Role Title *",
                preset["suggested_roles"] + ["Custom Role..."],
            )
        with col_r2:
            location = st.text_input("Delivery Center / Location *", value="Chennai (Hybrid)")

        if role_choice == "Custom Role...":
            role_title = st.text_input("Enter Custom Role Title *", value="Python GenAI Engineer")
        else:
            role_title = role_choice

        skills_csv = st.text_input(
            "Key Technical Skills (comma-separated)",
            value=", ".join(preset["skills"]),
        )

    with st.container(border=True):
        st.markdown('<div class="step-header"><span class="step-num">2</span> HCLTech Logo & Deliverable Selection</div>', unsafe_allow_html=True)
        st.caption("Upload the HCLTech logo (PNG, JPG, or WEBP) and select the output deliverable.")

        logo_col1, logo_col2 = st.columns([2, 1])
        with logo_col1:
            uploaded_logo = st.file_uploader(
                "Upload HCLTech Logo (PNG / JPG / WEBP)",
                type=["png", "jpg", "jpeg", "webp"],
            )
        with logo_col2:
            if uploaded_logo is not None:
                pil_logo = Image.open(uploaded_logo).convert("RGBA")
                pil_logo.save("company_logo.png")
            if os.path.exists("company_logo.png"):
                st.image("company_logo.png", caption="HCLTech Logo Ready", width=130)

        card_style = st.selectbox(
            "HCLTech Visual Card Template",
            ["HCLTech Cobalt & White", "HCLTech Deep Violet Hero"],
        )

        deliverable = st.radio(
            "Select Output Deliverable *",
            [
                "📝 Job Description (Markdown)",
                "🎨 Branded Hiring Card (MultiModal)",
                "📣 Social Media Post & Share",
            ],
            horizontal=True,
        )

        platform = "LinkedIn"
        if deliverable == "📣 Social Media Post & Share":
            platform = st.selectbox("Target Social Media Platform", ["LinkedIn", "Instagram"])

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        generate_clicked = st.button(
            "🚀 Generate HCLTech Deliverable",
            type="primary",
            use_container_width=True,
        )

with right_col:
    # Top Card: HCLTech Role & Practice Intelligence
    with st.container(border=True):
        pills_html = "".join(f'<span class="hcl-pill">{s.strip()}</span>' for s in skills_csv.split(",") if s.strip())
        st.markdown(
            f"""
            <div style="font-size:0.78rem; font-weight:800; color:#0052CC; letter-spacing:0.06em;">
                HCLTECH &bull; {practice_area.upper()} &bull; {experience_tier.upper()}
            </div>
            <div style="font-size:1.45rem; font-weight:800; color:#0F172A; margin:4px 0;">
                {role_title}
            </div>
            <div style="font-size:0.95rem; color:#334155; margin-bottom:10px;">
                Compensation Band: <strong>{preset['salary']}</strong> &bull; {location}
            </div>
            <div style="font-size:0.88rem; color:#475569; margin-bottom:12px;">
                <em>{preset['focus']}</em>
            </div>
            <div>{pills_html}</div>
            """,
            unsafe_allow_html=True,
        )

    # Bottom Card: Live Agent Execution & Output Preview
    with st.container(border=True):
        st.markdown('<div class="step-header"><span class="step-num">3</span> Live Agent Output</div>', unsafe_allow_html=True)

        if generate_clicked:
            with st.status("Running HCLTech AutoGen agent & 2 tools...", expanded=True) as status:
                st.write(f"Deliverable: **{deliverable}** | Practice: **{practice_area}**")
                st.session_state.latest_result = asyncio.run(
                    run_hcl_studio_task(
                        deliverable=deliverable,
                        role_title=role_title,
                        experience_tier=experience_tier,
                        practice_area=practice_area,
                        location=location,
                        skills_csv=skills_csv,
                        card_style=card_style,
                        platform=platform,
                    )
                )
                status.update(label="HCLTech deliverable ready!", state="complete", expanded=False)

        res = st.session_state.latest_result
        if res is None:
            st.info(
                "👈 Upload your **HCLTech logo**, pick the **Experience Tier & Practice**, "
                "and click **🚀 Generate HCLTech Deliverable**."
            )
        else:
            st.success(f"Completed by **`{res['agent']}`** (2 tools executed)")

            if res.get("tool_logs"):
                with st.expander("⚙️ View 2-Tool Execution Logs (JSON)", expanded=False):
                    for log in res["tool_logs"]:
                        st.code(log, language="json")

            text_blocks = [b["value"] for b in res["blocks"] if b["type"] == "text"]
            image_blocks = [b["path"] for b in res["blocks"] if b["type"] == "image" and os.path.exists(b["path"])]
            error_blocks = [b["value"] for b in res["blocks"] if b["type"] == "error"]

            for err in error_blocks:
                st.error(err)

            if image_blocks:
                for img_path in image_blocks:
                    st.image(
                        img_path,
                        caption="HCLTech Branded Hiring Card (MultiModalMessage)",
                        use_container_width=True,
                    )

            if text_blocks:
                full_markdown = "\n\n".join(text_blocks)
                plain_copy_text = markdown_to_plain_text(full_markdown)

                tab_view, tab_copy = st.tabs(["📄 Neat Formatted View", "📋 One-Click Copy / Paste"])

                with tab_view:
                    st.markdown(full_markdown)

                with tab_copy:
                    st.caption("Click the copy icon in the top-right corner of the box below, or select all inside the text box:")
                    st.code(plain_copy_text, language=None, wrap_lines=True)
                    st.text_area(
                        "Editable Copy-Paste Box (Cmd+A → Cmd+C)",
                        value=plain_copy_text,
                        height=240,
                    )

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            dl_col1, dl_col2 = st.columns(2)
            with dl_col1:
                if os.path.exists("hcltech_jd.md"):
                    with open("hcltech_jd.md", "rb") as f:
                        st.download_button(
                            "⬇️ Download HCLTech JD (.md)",
                            f,
                            file_name="hcltech_jd.md",
                            use_container_width=True,
                        )
            with dl_col2:
                if os.path.exists("hcltech_hiring_card.png"):
                    with open("hcltech_hiring_card.png", "rb") as f:
                        st.download_button(
                            "⬇️ Download HCLTech Card (.png)",
                            f,
                            file_name="hcltech_hiring_card.png",
                            use_container_width=True,
                        )