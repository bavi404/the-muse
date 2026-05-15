# The Muse

**Turn feeling into a literary creative brief** — palette, prose, quotes, cinematic mood board, and a downloadable PDF.

Built for hackathons and demos: a Streamlit front end, modular Python utilities, and OpenAI (GPT + DALL·E) under the hood.

---

## Concept

You describe a mood in plain language — a season, a book, a band, a character, a texture. *The Muse* acts as an **AI literary aesthetic curator**: it interprets that input, then produces a cohesive creative brief that feels **cinematic, intimate, and intellectually artistic** — not generic “Pinterest aesthetic” copy.

**Example input**

> Day6 lyrics + Rory Gilmore autumn

**Example outputs**

- Evocative title and creative direction paragraph  
- 5-color hex palette aligned with the mood  
- 3 literary quote recommendations  
- Visual motifs and a DALL·E mood-board image  
- Editorial PDF export  

---

## Architecture

```
themuse/
├── app.py                 # Streamlit UI
├── ui/
│   ├── styles.py          # Editorial CSS & typography
│   ├── components.py      # Results layout (palette, quotes, PDF)
│   └── loading.py         # Multi-step status / loading UX
├── utils/
│   ├── config.py          # Env vars & paths
│   ├── common.py          # Shared helpers (paths, quotes, filenames)
│   ├── errors.py          # Custom exceptions
│   ├── openai_client.py   # GPT chat + prompt loading
│   ├── aesthetic_engine.py # Mood interpret → creative brief pipeline
│   ├── image_generator.py # DALL·E → outputs/
│   └── pdf_generator.py   # ReportLab editorial PDF
├── prompts/               # Curator system & step prompts (txt)
├── data/                  # Sample quotes, palettes, books (JSON)
└── outputs/               # Generated images & PDFs (gitignored)
```

### How generation works

```mermaid
flowchart LR
    A[User mood] --> B[interpret_mood]
    B --> C[generate_creative_brief]
    C --> D[generate_image]
    C --> E[create_pdf]
    D --> F[Streamlit + download]
    E --> F
```

| Step | Module | What happens |
|------|--------|----------------|
| 1 | `interpret_mood()` | GPT reads mood + optional book/music → JSON: tone, season, style, palette direction, motifs, literary themes |
| 2 | `generate_creative_brief()` | Literary curator prompt → title, direction, 5 hex colors, quotes, motifs, DALL·E prompt |
| 3 | `generate_image()` | DALL·E 3 + cinematic style suffix → PNG in `outputs/` |
| 4 | `create_pdf()` | ReportLab editorial layout → PDF in `outputs/` |

Errors are handled per layer (`MuseError` subclasses); image failure still returns the text brief.

---

## Setup

### Prerequisites

- Python 3.10+  
- [OpenAI API key](https://platform.openai.com/api-keys) with access to chat and DALL·E  

### Install

```bash
cd themuse
python -m venv .venv

# Windows
.\.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and set OPENAI_API_KEY=sk-...
```

### Run

```bash
streamlit run app.py
```

Open the local URL (usually `http://localhost:8501`).

---

## Configuration

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | — | OpenAI API key |
| `OPENAI_CHAT_MODEL` | No | `gpt-4o-mini` | GPT model for interpretation & brief |
| `OPENAI_DALLE_MODEL` | No | `dall-e-3` | Image model |

---

## API usage (without UI)

```python
from utils.aesthetic_engine import interpret_mood, generate_creative_brief, generate_brief
from utils.image_generator import generate_image
from utils.pdf_generator import create_pdf

# Full pipeline
brief = generate_brief("velvet dusk and old libraries", favorite_book="Norwegian Wood")
pdf_path = create_pdf(brief)

# Step by step
mood = interpret_mood("Day6 lyrics + Rory Gilmore autumn")
text = generate_creative_brief(mood)
image_path = generate_image(text["image_prompt"])
```

---

## Future improvements

- [ ] Quote verification against `data/quotes.json` (reduce hallucinated attributions)  
- [ ] Caching / session reuse to cut API cost on repeat moods  
- [ ] “Text-only” mode (skip DALL·E for faster demos)  
- [ ] User-selectable curator personas or era presets  
- [ ] Shareable brief links or Notion export  
- [ ] Unit tests with mocked OpenAI responses  
- [ ] Deploy to Streamlit Community Cloud with secrets management  

---

## License

MIT — demo / educational use. Respect OpenAI usage policies and literary quotation rights.
