"""Global CSS for The Muse — premium editorial UI."""

EDITORIAL_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,400&display=swap');

:root {
    --ink: #1a1714;
    --ink-soft: #3d3834;
    --muted: #7a736a;
    --line: #ddd6cc;
    --paper: #f3efe8;
    --cream: #faf8f5;
    --card: #ffffff;
    --accent: #5c4332;
    --accent-light: #8b6b52;
    --shadow: 0 12px 40px rgba(26, 23, 20, 0.07);
    --shadow-sm: 0 2px 12px rgba(26, 23, 20, 0.05);
}

/* —— Reset Streamlit heading colors (fixes invisible white title) —— */
.stApp, .stApp * { box-sizing: border-box; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdown"] h1, [data-testid="stMarkdown"] h2 {
    color: var(--ink) !important;
    font-family: 'Cormorant Garamond', Georgia, serif !important;
}
#MainMenu, footer, header { visibility: hidden; height: 0; }

.stApp {
    background-color: var(--cream) !important;
    background-image:
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(139, 107, 82, 0.12), transparent),
        linear-gradient(180deg, var(--cream) 0%, var(--paper) 100%) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.block-container {
    max-width: 960px !important;
    padding: 1.25rem 1.5rem 3.5rem !important;
    margin-left: auto !important;
    margin-right: auto !important;
}

/* Column & block alignment */
[data-testid="stHorizontalBlock"] {
    align-items: flex-start !important;
    gap: 1.25rem !important;
    width: 100% !important;
}
[data-testid="column"] {
    min-width: 0 !important;
    display: flex !important;
    flex-direction: column !important;
}
[data-testid="column"] > div {
    width: 100% !important;
}
div[data-testid="stVerticalBlock"] > div {
    gap: 0.65rem !important;
}
hr {
    margin: 2rem 0 !important;
    border: none !important;
    border-top: 1px solid var(--line) !important;
}

/* Bordered Streamlit containers → editorial cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--card) !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
    padding: 1.35rem 1.5rem !important;
    box-shadow: var(--shadow-sm) !important;
    margin-bottom: 0 !important;
    width: 100% !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: var(--shadow) !important;
}

/* Hero panel */
.muse-hero-panel {
    background: linear-gradient(135deg, #2a2420 0%, #3d322c 50%, #2a2420 100%);
    border-radius: 16px;
    padding: 2.75rem 2.5rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow);
    animation: muse-up 0.7s ease-out;
}
.muse-hero-panel::before {
    content: '';
    position: absolute;
    top: -40%;
    right: -10%;
    width: 55%;
    height: 140%;
    background: radial-gradient(circle, rgba(139, 107, 82, 0.25) 0%, transparent 70%);
    pointer-events: none;
}
.muse-hero-panel::after {
    content: '';
    position: absolute;
    inset: 0;
    background: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
    opacity: 0.5;
    pointer-events: none;
}
.muse-eyebrow {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.62rem;
    font-weight: 600;
    letter-spacing: 0.32em;
    text-transform: uppercase;
    color: #c4a882 !important;
    margin: 0 0 1.1rem 0;
    position: relative;
    z-index: 1;
}
.muse-brand {
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: clamp(2.8rem, 7vw, 4.2rem) !important;
    font-weight: 500 !important;
    color: #faf8f5 !important;
    margin: 0 !important;
    line-height: 1.02 !important;
    letter-spacing: 0.01em;
    position: relative;
    z-index: 1;
}
.muse-tagline {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 1.3rem;
    font-style: italic;
    color: rgba(250, 248, 245, 0.72) !important;
    margin: 0.85rem 0 0 0;
    position: relative;
    z-index: 1;
}
.muse-hero-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin-top: 2rem;
    padding-top: 1.5rem;
    border-top: 1px solid rgba(255,255,255,0.12);
    position: relative;
    z-index: 1;
    text-align: center;
}
.muse-hero-stats > div {
    padding: 0 0.25rem;
}
.muse-stat-num {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.75rem;
    font-weight: 500;
    color: #faf8f5 !important;
    line-height: 1;
}
.muse-stat-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.62rem;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: rgba(250, 248, 245, 0.5) !important;
    margin-top: 0.25rem;
}

/* Section labels inside cards */
.muse-card-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.24em;
    text-transform: uppercase;
    color: var(--muted) !important;
    margin: 0 0 1rem 0;
}
.muse-hint {
    font-size: 0.8rem;
    color: var(--muted) !important;
    margin: 0 0 1rem 0;
    line-height: 1.5;
}
.muse-example-cell {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    min-height: 5.5rem;
}
.muse-example-caption {
    font-size: 0.7rem;
    color: var(--muted) !important;
    line-height: 1.4;
    margin: 0.4rem 0 0 0;
    flex: 1;
}

/* Results */
.muse-results-header {
    text-align: center;
    margin: 0 auto 1.5rem;
    max-width: 720px;
}
.muse-result-ribbon {
    background: var(--ink);
    color: var(--cream) !important;
    text-align: center;
    font-family: 'DM Sans', sans-serif;
    font-size: 0.62rem;
    font-weight: 600;
    letter-spacing: 0.28em;
    text-transform: uppercase;
    padding: 0.55rem 1rem;
    border-radius: 8px;
    margin-bottom: 1.5rem;
    animation: muse-up 0.5s ease-out;
}
.muse-brief-title {
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: clamp(2rem, 4.5vw, 3rem) !important;
    font-weight: 500 !important;
    color: var(--ink) !important;
    margin: 0 0 0.75rem 0 !important;
    line-height: 1.12 !important;
    text-align: center;
}
.muse-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    justify-content: center;
    margin: 0;
}
.muse-meta-pill {
    font-size: 0.68rem;
    font-weight: 500;
    color: var(--ink-soft) !important;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 100px;
    padding: 0.32rem 0.8rem;
}
.muse-section-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.62rem;
    font-weight: 600;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: var(--muted) !important;
    margin: 0 0 0.75rem 0;
    padding-bottom: 0.45rem;
    border-bottom: 1px solid var(--line);
}
.muse-prose {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 1.22rem;
    line-height: 1.72;
    color: var(--ink-soft) !important;
    margin: 0;
    text-align: left;
}
.muse-quote-card {
    background: var(--paper);
    border-radius: 10px;
    padding: 1rem 1.15rem 1rem 1.35rem;
    margin-bottom: 0.75rem;
    border: 1px solid var(--line);
    position: relative;
}
.muse-quote-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--accent);
    border-radius: 10px 0 0 10px;
}
.muse-quote-num {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.58rem;
    font-weight: 600;
    color: var(--accent-light) !important;
    letter-spacing: 0.1em;
    margin-bottom: 0.35rem;
}
.muse-quote-text {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 1.12rem;
    font-style: italic;
    line-height: 1.5;
    color: var(--ink) !important;
    margin: 0 0 0.4rem 0;
}
.muse-quote-meta {
    font-size: 0.7rem;
    color: var(--muted) !important;
    margin: 0;
}
.muse-motif-wrap { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.muse-motif-tag {
    font-size: 0.76rem;
    color: var(--ink-soft) !important;
    background: var(--cream);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 0.38rem 0.7rem;
}
.palette-strip {
    display: flex;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid var(--line);
    box-shadow: var(--shadow-sm);
}
.palette-strip .swatch {
    flex: 1;
    min-height: 76px;
    position: relative;
    transition: flex 0.3s ease;
}
.palette-strip .swatch:hover { flex: 1.2; }
.palette-strip .hex {
    position: absolute;
    bottom: 7px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 0.55rem;
    font-weight: 600;
    color: #fff !important;
    text-shadow: 0 1px 3px rgba(0,0,0,0.5);
    letter-spacing: 0.05em;
}
.muse-image-wrap {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid var(--line);
    box-shadow: var(--shadow);
}
.muse-image-caption {
    font-size: 0.62rem;
    color: var(--muted) !important;
    text-align: center;
    margin-top: 0.6rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.muse-note {
    font-size: 0.82rem;
    color: var(--muted) !important;
    text-align: center;
    padding: 1.25rem;
    background: var(--paper);
    border-radius: 8px;
    border: 1px dashed var(--line);
}
.muse-steps {
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
    margin-top: 0.25rem;
}
.muse-step {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    text-align: left;
    padding: 0.85rem 1rem;
    background: var(--paper);
    border-radius: 8px;
    border: 1px solid var(--line);
}
.muse-step-n {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.35rem;
    color: var(--accent) !important;
    line-height: 1;
    flex-shrink: 0;
    min-width: 1.25rem;
}
.muse-step-t {
    font-size: 0.78rem;
    color: var(--ink-soft) !important;
    margin: 0.15rem 0 0 0;
    line-height: 1.45;
    flex: 1;
}
/* Image — style Streamlit output directly */
[data-testid="stImage"] {
    display: flex !important;
    justify-content: center !important;
    margin: 0 !important;
}
[data-testid="stImage"] img {
    border-radius: 10px !important;
    border: 1px solid var(--line) !important;
    box-shadow: var(--shadow) !important;
    width: 100% !important;
    object-fit: cover !important;
}
.muse-loader-wrap { text-align: center; padding: 2rem; }
.muse-loader { display: inline-flex; gap: 0.45rem; margin-bottom: 0.85rem; }
.muse-loader span {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--accent);
    animation: muse-pulse 1.3s ease-in-out infinite;
}
.muse-loader span:nth-child(2) { animation-delay: 0.15s; }
.muse-loader span:nth-child(3) { animation-delay: 0.3s; }
.muse-loader-text {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    font-size: 1.1rem;
    color: var(--muted) !important;
}
.muse-footer {
    text-align: center;
    font-size: 0.62rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--muted) !important;
    margin-top: 2.5rem;
    padding-top: 1.25rem;
    border-top: 1px solid var(--line);
}

@keyframes muse-up {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes muse-pulse {
    0%, 80%, 100% { opacity: 0.2; transform: scale(0.85); }
    40% { opacity: 1; transform: scale(1); }
}

/* Widgets */
div[data-testid="stTextInput"] label,
div[data-testid="stTextArea"] label {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: var(--muted) !important;
}
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.92rem !important;
    border: 1px solid var(--line) !important;
    border-radius: 10px !important;
    background: var(--cream) !important;
    color: var(--ink) !important;
}
div[data-testid="stTextArea"] textarea { min-height: 128px !important; line-height: 1.6 !important; }

div[data-testid="stButton"] button[kind="secondary"] {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.76rem !important;
    font-weight: 500 !important;
    color: var(--ink-soft) !important;
    background: var(--cream) !important;
    border: 1px solid var(--line) !important;
    border-radius: 10px !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stButton"] button[kind="secondary"]:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: #fff !important;
}
div[data-testid="stButton"] button[kind="primary"] {
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    background: linear-gradient(135deg, #2a2420, #3d322c) !important;
    color: #faf8f5 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.9rem 1.5rem !important;
    box-shadow: 0 4px 14px rgba(42, 36, 32, 0.25) !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease !important;
}
div[data-testid="stButton"] button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(42, 36, 32, 0.3) !important;
}
div[data-testid="stDownloadButton"] button {
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    background: var(--card) !important;
    color: var(--ink) !important;
    border: 2px solid var(--ink) !important;
    border-radius: 10px !important;
}
[data-testid="stStatus"] {
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
    background: var(--card) !important;
    box-shadow: var(--shadow-sm) !important;
}
[data-testid="stStatus"] p, [data-testid="stSpinner"] p {
    font-family: 'Cormorant Garamond', serif !important;
    font-style: italic !important;
    color: var(--muted) !important;
}
div[data-testid="stAlert"] { border-radius: 10px !important; }
"""
