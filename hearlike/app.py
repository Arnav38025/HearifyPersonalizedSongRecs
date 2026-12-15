"""Streamlit UI: python -m streamlit run hearlike/app.py"""

import html
import math

import streamlit as st

from hearlike import export, profile, similarity
from hearlike.cli import find_pool

st.set_page_config(page_title="hearlike", page_icon="🎧", layout="wide")

# ---------------------------------------------------------------------------
# Theme: deep charcoal, one violet -> cyan accent gradient, rounded cards.
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    .stApp {
        background:
            radial-gradient(1100px 550px at 85% -10%, rgba(139, 92, 246, 0.20), transparent 60%),
            radial-gradient(900px 500px at -10% 0%, rgba(34, 211, 238, 0.10), transparent 55%),
            #0d0d13;
        color: #eceef4;
    }
    [data-testid="stSidebar"] {
        background: #12121b;
        border-right: 1px solid rgba(255, 255, 255, 0.07);
    }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {
        color: #c9cdd8;
    }

    /* Hide default Streamlit chrome, tastefully. */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    [data-testid="stToolbar"] { display: none; }
    [data-testid="stDecoration"] { display: none; }
    header[data-testid="stHeader"] { background: transparent; }

    /* Hero */
    .hl-hero { text-align: center; padding: 1.6rem 1rem 0.4rem 1rem; }
    .hl-title {
        font-size: 3.4rem; font-weight: 800; letter-spacing: -0.035em; line-height: 1.05;
        background: linear-gradient(92deg, #a78bfa 0%, #818cf8 45%, #22d3ee 100%);
        -webkit-background-clip: text; background-clip: text; color: transparent;
        margin: 0;
    }
    .hl-tagline { font-size: 1.15rem; color: #e6e8f0; font-weight: 500; margin-top: 0.55rem; }
    .hl-caption { font-size: 0.9rem; color: #9aa0b4; max-width: 640px; margin: 0.45rem auto 0 auto; line-height: 1.55; }

    /* Cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 18px !important;
        border: 1px solid rgba(255, 255, 255, 0.09) !important;
        background: linear-gradient(180deg, rgba(255,255,255,0.045), rgba(255,255,255,0.02));
        box-shadow: 0 10px 34px rgba(0, 0, 0, 0.38);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(167, 139, 250, 0.35) !important;
        box-shadow: 0 10px 34px rgba(0, 0, 0, 0.38), 0 0 0 1px rgba(139, 92, 246, 0.12);
    }
    [data-testid="stImage"] img { border-radius: 14px; }

    /* Buttons */
    .stButton > button { border-radius: 999px; font-weight: 600; }
    button[kind="primary"] {
        background: linear-gradient(92deg, #8b5cf6, #06b6d4);
        border: none; color: #ffffff; box-shadow: 0 6px 20px rgba(139, 92, 246, 0.35);
    }
    button[kind="primary"]:hover { filter: brightness(1.12); color: #ffffff; }
    [data-testid="stLinkButton"] a { border-radius: 999px; font-weight: 600; }

    /* Progress bars in the accent gradient */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(90deg, #8b5cf6, #22d3ee);
        border-radius: 999px;
    }

    /* Seed card bits */
    .hl-eyebrow {
        font-size: 0.72rem; font-weight: 700; letter-spacing: 0.18em;
        color: #a78bfa; text-transform: uppercase; margin-bottom: 0.2rem;
    }
    .hl-seed-title { font-size: 1.9rem; font-weight: 800; letter-spacing: -0.02em; line-height: 1.15; color: #f4f5fa; overflow-wrap: anywhere; }
    .hl-seed-sub { font-size: 1.0rem; color: #c9cdd8; margin-top: 0.15rem; }
    .hl-seed-meta { font-size: 0.85rem; color: #9aa0b4; margin-top: 0.1rem; }
    .hl-stats { display: flex; gap: 0.7rem; flex-wrap: wrap; margin: 1rem 0 0.4rem 0; }
    .hl-stat {
        flex: 1 1 90px; background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 14px;
        padding: 0.65rem 0.8rem; text-align: center;
    }
    .hl-stat-value { font-size: 1.25rem; font-weight: 700; color: #ffffff; line-height: 1.2; }
    .hl-stat-label { font-size: 0.68rem; font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase; color: #9aa0b4; margin-top: 0.15rem; }

    /* Result cards */
    .hl-rank {
        display: inline-block; font-weight: 800; font-size: 1.05rem; color: transparent;
        background: linear-gradient(92deg, #a78bfa, #22d3ee);
        -webkit-background-clip: text; background-clip: text; margin-right: 0.45rem;
    }
    .hl-track-title { font-size: 1.12rem; font-weight: 700; color: #f4f5fa; overflow-wrap: anywhere; }
    .hl-track-artist { font-size: 1.12rem; font-weight: 500; color: #b9bdd0; overflow-wrap: anywhere; }
    .hl-badge {
        float: right; margin-left: 0.6rem; font-size: 0.8rem; font-weight: 700; color: #ffffff;
        background: linear-gradient(92deg, #8b5cf6, #06b6d4);
        border-radius: 999px; padding: 0.22rem 0.7rem; white-space: nowrap;
        box-shadow: 0 4px 14px rgba(139, 92, 246, 0.35);
    }
    .hl-meta { font-size: 0.85rem; color: #9aa0b4; margin: 0.3rem 0 0.5rem 0; }
    .hl-chips { margin: 0.1rem 0 0.4rem 0; }
    .hl-chip {
        display: inline-block; font-size: 0.78rem; font-weight: 500; color: #ddd6fe;
        background: rgba(139, 92, 246, 0.14); border: 1px solid rgba(167, 139, 250, 0.35);
        border-radius: 999px; padding: 0.18rem 0.6rem; margin: 0 0.35rem 0.35rem 0;
    }
    .hl-chip-best {
        display: inline-block; font-size: 0.78rem; font-weight: 700; color: #ffffff;
        background: linear-gradient(92deg, #8b5cf6, #06b6d4);
        border-radius: 999px; padding: 0.18rem 0.6rem; margin: 0 0.35rem 0.35rem 0;
        box-shadow: 0 4px 14px rgba(139, 92, 246, 0.35);
    }
    .hl-art-fallback {
        display: flex; align-items: center; justify-content: center;
        width: 100%; aspect-ratio: 1 / 1; border-radius: 14px; font-size: 2.2rem;
        background: linear-gradient(135deg, rgba(139,92,246,0.35), rgba(34,211,238,0.25));
        border: 1px solid rgba(255,255,255,0.10);
    }

    /* Empty state */
    .hl-empty { text-align: center; padding: 3.2rem 1rem 2.6rem 1rem; }
    .hl-empty-art {
        width: 92px; height: 92px; margin: 0 auto 1.1rem auto; border-radius: 50%;
        display: flex; align-items: center; justify-content: center; font-size: 2.6rem;
        background: linear-gradient(135deg, rgba(139,92,246,0.30), rgba(34,211,238,0.22));
        border: 1px solid rgba(167, 139, 250, 0.45);
        box-shadow: 0 12px 34px rgba(139, 92, 246, 0.30);
    }
    .hl-empty-title { font-size: 1.35rem; font-weight: 700; color: #f4f5fa; }
    .hl-empty-sub { font-size: 0.92rem; color: #9aa0b4; margin-top: 0.35rem; }

    .hl-footer { text-align: center; font-size: 0.78rem; color: #6f7488; padding: 1.4rem 0 0.4rem 0; }
    .hl-section { font-size: 1.05rem; font-weight: 750; color: #f4f5fa; margin: 0.2rem 0 0.25rem 0; }
    .hl-muted { color: #9aa0b4; font-size: 0.86rem; line-height: 1.55; }
    .hl-bar-row { display: grid; grid-template-columns: 118px 1fr 48px; gap: 0.7rem; align-items: center; margin: 0.48rem 0; font-size: 0.84rem; color: #c9cdd8; }
    .hl-bar-track { height: 8px; border-radius: 999px; background: rgba(255,255,255,0.08); overflow: hidden; }
    .hl-bar-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg,#8b5cf6,#22d3ee); }
    .hl-seq { display: grid; grid-template-columns: 42px 1fr auto; gap: 0.8rem; align-items: center; padding: 0.72rem 0.2rem; border-bottom: 1px solid rgba(255,255,255,0.07); }
    .hl-seq:last-child { border-bottom: none; }
    .hl-seq-num { width: 32px; height: 32px; border-radius: 50%; display:flex; align-items:center; justify-content:center; background: rgba(139,92,246,0.16); border:1px solid rgba(167,139,250,0.35); color:#ddd6fe; font-weight:750; font-size:0.82rem; }
    [data-testid="stTabs"] button { font-weight: 650; }
    .block-container { max-width: 1180px; padding-top: 1.2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Component order/labels for the "Why this match" breakdown. similarity
# components are DISTANCES in 0..1 (0 = identical), so closeness = 1 - dist.
# Weights mirror similarity.WEIGHTS.
COMPONENTS = [
    ("tempo", "Tempo", 30),
    ("key", "Key", 25),
    ("timbre", "Timbre · texture", 25),
    ("energy", "Energy", 10),
    ("brightness", "Brightness", 10),
]


def hi_res(artwork_url: str | None) -> str:
    """artworkUrl100 -> 600x600 version for crisp cards."""
    if not artwork_url:
        return ""
    return artwork_url.replace("100x100", "600x600")


def stat_block(label: str, value: str) -> str:
    return (
        f'<div class="hl-stat"><div class="hl-stat-value">{value}</div>'
        f'<div class="hl-stat-label">{label}</div></div>'
    )


def _finite(value, default=None):
    """value as a finite float, else default (guards NaN/missing features)."""
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _clamp01(value) -> float:
    out = _finite(value, 0.0)
    return min(max(out, 0.0), 1.0)


def _fmt_bpm(feat: dict) -> str:
    tempo = _finite(feat.get("tempo"))
    return f"{tempo:.0f} BPM" if tempo is not None else "— BPM"


def _fmt_energy(feat: dict) -> str:
    energy = _finite(feat.get("energy"))
    return f"{energy:.3f}" if energy is not None else "—"


def _norm(text: str) -> str:
    return "".join(ch for ch in (text or "").lower() if ch.isalnum())


def dedupe_ranked(ranked: list, seed) -> list:
    """Drop display-level duplicates: the same song on a different album has
    a different trackId, so the pool builder can't catch it — and the seed
    itself can reappear that way. Ranked is best-first, so first wins."""
    seen = {(_norm(seed.title), _norm(seed.artist))}
    unique = []
    for item in ranked:
        key = (_norm(item[0].title), _norm(item[0].artist))
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


SORT_MODES = ("Best match", "Closest tempo", "Highest energy", "Title A–Z")


def _sort_key(seed_feat: dict, mode: str):
    """Key function for presentation-only re-sorting of ranked results.
    The recommendation ranking itself is untouched — this only reorders
    what is already on screen."""
    if mode == "Closest tempo":
        seed_tempo = _finite(seed_feat.get("tempo"))

        def tempo_gap(item):
            tempo = _finite(item[1].get("tempo"))
            if seed_tempo is None or tempo is None:
                return float("inf")
            return abs(tempo - seed_tempo)

        return tempo_gap
    if mode == "Highest energy":
        return lambda item: -_finite(item[1].get("energy"), 0.0)
    if mode == "Title A–Z":
        return lambda item: (item[0].title or "").lower()
    return lambda item: -_finite(item[2], 0.0)


def show_artwork(track) -> None:
    """Artwork with graceful fallbacks: hi-res, then original, then a tile."""
    for url in (hi_res(track.artwork), track.artwork):
        if not url:
            continue
        try:
            st.image(url, use_container_width=True)
            return
        except Exception:
            continue
    st.markdown('<div class="hl-art-fallback">🎵</div>', unsafe_allow_html=True)



def _scatter_svg(seed_feat: dict, ranked: list) -> str:
    """Tempo/brightness map as dependency-free SVG; seed is the bright ring."""
    points = [(seed_feat, 100.0, True)] + [
        (f, _finite(sc, 0.0), False) for _, f, sc, _ in ranked
    ]
    points = [
        p for p in points
        if _finite(p[0].get("tempo")) and _finite(p[0].get("brightness"))
    ]
    if len(points) < 2:
        return ""
    xs = [math.log2(float(p[0]["tempo"])) for p in points]
    ys = [float(p[0]["brightness"]) for p in points]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    xpad, ypad = max((x1 - x0) * 0.12, .08), max((y1 - y0) * 0.14, 100)
    x0, x1, y0, y1 = x0 - xpad, x1 + xpad, max(0, y0 - ypad), y1 + ypad

    def x_pos(v):
        return 58 + (math.log2(v) - x0) / (x1 - x0) * 790

    def y_pos(v):
        return 292 - (v - y0) / (y1 - y0) * 238

    grid = "".join(
        f'<line x1="58" x2="848" y1="{y}" y2="{y}" stroke="rgba(255,255,255,.07)"/>'
        for y in (54, 114, 173, 233, 292)
    )
    dots = []
    for feat, score, _ in points[1:]:
        dots.append(
            f'<circle cx="{x_pos(float(feat["tempo"])):.1f}" '
            f'cy="{y_pos(float(feat["brightness"])):.1f}" r="{4 + score / 22:.1f}" '
            f'fill="rgba(34,211,238,{0.28 + score / 180:.2f})" '
            'stroke="rgba(165,243,252,.55)"/>'
        )
    seed = points[0][0]
    sx, sy = x_pos(float(seed["tempo"])), y_pos(float(seed["brightness"]))
    dots.append(
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="10" fill="#8b5cf6" '
        f'stroke="white" stroke-width="2.5"/><text x="{sx + 15:.1f}" y="{sy + 4:.1f}" '
        'fill="#f4f5fa" font-size="13" font-weight="700">seed</text>'
    )
    return (
        '<svg viewBox="0 0 900 340" width="100%" role="img" '
        'aria-label="Tempo and brightness scatter plot">'
        + grid + "".join(dots)
        + f'<text x="58" y="322" fill="#9aa0b4" font-size="12">{2 ** x0:.0f} BPM</text>'
        + f'<text x="790" y="322" fill="#9aa0b4" font-size="12">{2 ** x1:.0f} BPM</text>'
        + f'<text x="58" y="28" fill="#9aa0b4" font-size="12">brightness {y1:,.0f} Hz</text>'
        + '<text x="400" y="322" fill="#6f7488" font-size="11">tempo (log scale) →</text></svg>'
    )


def _bars(values: dict) -> str:
    labels = {"tempo": "Tempo", "key": "Key", "timbre": "Timbre",
              "energy": "Energy", "brightness": "Brightness"}
    return "".join(
        f'<div class="hl-bar-row"><span>{labels.get(k, k)}</span>'
        f'<div class="hl-bar-track"><div class="hl-bar-fill" '
        f'style="width:{_clamp01(v):.1%}"></div></div>'
        f'<strong>{_clamp01(v):.0%}</strong></div>'
        for k, v in values.items()
    )


# ---------------------------------------------------------------------------
# Sidebar controls
# ---------------------------------------------------------------------------
PRESETS = {
    "Drake — Marvins Room": ("Marvins Room", "Drake"),
    "The Weeknd — The Morning": ("The Morning", "The Weeknd"),
    "PARTYNEXTDOOR — Persian Rugs": ("Persian Rugs", "PARTYNEXTDOOR"),
    "The-Dream — Rockin' That Shit": ("Rockin' That Shit", "The-Dream"),
    "The Local Train — Choo Lo": ("Choo Lo", "The Local Train"),
}


def _apply_preset():
    """Fill the Song/Artist inputs from the chosen example seed."""
    choice = st.session_state.get("hl_preset")
    if choice in PRESETS:
        song, artist_name = PRESETS[choice]
        st.session_state["hl_title"] = song
        st.session_state["hl_artist"] = artist_name


# Shareable searches: ?song=Marvins+Room&artist=Drake&run=1
_params = st.query_params
for _key, _param, _default in (
    ("hl_title", "song", "Marvins Room"),
    ("hl_artist", "artist", "Drake"),
    ("hl_extra", "queries", "PARTYNEXTDOOR, The Weeknd, Bryson Tiller"),
):
    st.session_state.setdefault(_key, _params.get(_param, _default))

with st.sidebar:
    st.markdown("### 🎧 hearlike")
    st.caption("Songs that *sound* alike — matched on the audio itself.")
    st.selectbox(
        "Try an example",
        ["— Pick an example —", *PRESETS],
        key="hl_preset",
        on_change=_apply_preset,
    )
    title = st.text_input("Song", key="hl_title")
    artist = st.text_input("Artist (optional)", key="hl_artist")
    extra = st.text_input(
        "Extra searches to widen the pool (comma separated)",
        key="hl_extra",
    )
    limit = st.slider("Matches to show", 3, 20, 10, key="hl_limit")
    go = st.button("Find similar", type="primary", use_container_width=True)
    st.divider()
    st.markdown("#### Tune the ear")
    st.caption("Re-ranks the analyzed pool instantly — no previews are downloaded again.")
    preset = st.selectbox("Listening preset", list(similarity.WEIGHT_PRESETS), key="hl_weight_preset")
    diversity = st.slider(
        "Diversity", 0.0, 0.8, 0.0, 0.05, key="hl_diversity",
        help="Maximal marginal relevance: higher values avoid near-duplicate matches.",
    )
    max_per_artist = st.slider("Max songs per artist", 1, 10, 10, key="hl_max_artist")
    with st.expander("Custom weights"):
        use_custom = st.checkbox("Use custom weights", key="hl_custom")
        custom_weights = {
            name: st.slider(name.title(), 0, 50, int(similarity.WEIGHTS[name] * 100), key=f"hl_w_{name}")
            for name in similarity.COMPONENT_NAMES
        }
    try:
        active_weights = similarity.normalize_weights(
            custom_weights if use_custom else similarity.WEIGHT_PRESETS[preset]
        )
    except ValueError:
        active_weights = dict(similarity.WEIGHTS)
        st.caption("Custom weights were all zero, so Balanced is active.")
    st.divider()
    with st.expander("How it works"):
        st.markdown(
            "hearlike listens to each song's 30-second preview and measures its "
            "tempo, key, energy, brightness, and timbre (MFCC texture) — then ranks "
            "the pool by how close those measurements land. No genre tags, no "
            "collaborative filtering. First runs are slower while previews are "
            "analyzed; results are cached afterwards."
        )

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hl-hero">
        <p class="hl-title">hearlike</p>
        <div class="hl-tagline">Find songs that sound like the one you love.</div>
        <div class="hl-caption">
            Matched by ear, not by tags — every candidate is scored on its actual
            audio: tempo, key, energy, brightness &amp; timbre, measured from
            30-second previews.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Search (results cached in session state so widget reruns don't re-run it)
# ---------------------------------------------------------------------------
_autorun = _params.get("run") == "1" and not st.session_state.get("hl_autorun_done")
if _autorun:
    st.session_state["hl_autorun_done"] = True
if go or _autorun:
    title = title.strip()
    artist = artist.strip()
    if not title:
        st.session_state["hl_result"] = None
        st.session_state["hl_error"] = "Type a song name in the sidebar first."
    else:
        queries = [q.strip() for q in extra.split(",") if q.strip()]
        # Clear the previous result up front so a failed search never leaves
        # stale cards sitting under the new error.
        st.session_state["hl_result"] = None
        with st.spinner("Listening to previews… (first run analyzes each candidate)"):
            try:
                st.session_state["hl_result"] = find_pool(
                    title, artist or None, queries, pool_cap=40
                )
                st.session_state["hl_error"] = None
                st.session_state["hl_search_key"] = (title, artist, extra)
            except SystemExit as e:
                st.session_state["hl_error"] = str(e) or "That search failed."
            except Exception:
                st.session_state["hl_error"] = (
                    "Something went wrong while searching — check your "
                    "connection and try again."
                )

error = st.session_state.get("hl_error")
result = st.session_state.get("hl_result")

if error:
    st.error(error)

if result:
    seed, seed_feat, analyzed_pool = result
    analyzed_pool = dedupe_ranked(analyzed_pool, seed)
    ranked_base = similarity.rank(
        seed_feat, analyzed_pool, weights=active_weights, diversity=diversity,
        limit=limit, max_per_artist=max_per_artist,
    )

    # --- Seed card ---------------------------------------------------------
    with st.container(border=True):
        art_col, info_col = st.columns([1, 2.6])
        with art_col:
            show_artwork(seed)
        with info_col:
            st.markdown(
                '<div class="hl-eyebrow">Seed track</div>', unsafe_allow_html=True
            )
            st.markdown(
                f'<div class="hl-seed-title">{html.escape(seed.title or "Unknown title")}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="hl-seed-sub">{html.escape(seed.artist or "Unknown artist")}</div>',
                unsafe_allow_html=True,
            )
            meta_bits = [b for b in (seed.album, seed.genre) if b]
            if meta_bits:
                st.markdown(
                    f'<div class="hl-seed-meta">'
                    f'{html.escape(" · ".join(meta_bits))}</div>',
                    unsafe_allow_html=True,
                )
            stats = [
                stat_block("Tempo", _fmt_bpm(seed_feat)),
                stat_block("Key", html.escape(str(seed_feat.get("key") or "—"))),
                stat_block("Energy", _fmt_energy(seed_feat)),
            ]
            brightness = _finite(seed_feat.get("brightness"))
            if brightness is not None:
                stats.append(stat_block("Brightness", f"{brightness:,.0f} Hz"))
            st.markdown(
                f'<div class="hl-stats">{"".join(stats)}</div>',
                unsafe_allow_html=True,
            )
            if seed.preview_url:
                st.audio(seed.preview_url)
            else:
                st.caption("No preview available for the seed track.")

    matches_tab, profile_tab, playlist_tab = st.tabs(
        ["Closest matches", "Sound profile", "Playlist & export"]
    )
    with matches_tab:
        # --- Results -----------------------------------------------------------
        ranked = list(ranked_base)
        st.markdown("### Closest matches")
        ctrl_col, min_col = st.columns([1.6, 1])
        with ctrl_col:
            sort_mode = st.selectbox("Sort results", SORT_MODES, key="hl_sort")
        with min_col:
            min_match = st.slider(
                "Minimum match", 0, 95, 0, key="hl_min_match", format="%d%%"
            )
        if min_match:
            ranked = [r for r in ranked if _finite(r[2], 0.0) >= min_match]
        ranked = sorted(ranked, key=_sort_key(seed_feat, sort_mode))
        if ranked:
            scores = [_finite(r[2], 0.0) for r in ranked]
            st.caption(
                f"{len(ranked)} songs ranked by audio similarity to {seed.label()} · "
                f"best {max(scores):.0f}% · average {sum(scores) / len(scores):.0f}% — "
                "open “Why this match” on any card to see the component breakdown."
            )
        else:
            st.caption(
                f"Ranked by audio similarity to {seed.label()} — "
                "open “Why this match” on any card to see the component breakdown."
            )
        if st.session_state.get("hl_search_key") not in (
            None,
            (title.strip(), artist.strip(), extra),
        ):
            st.caption("ℹ️ Search settings changed — press **Find similar** to refresh these results.")

        if not ranked:
            if min_match:
                st.info(
                    f"No matches at {min_match}% or above — lower the minimum match "
                    "or widen the extra searches."
                )
            else:
                st.info("No candidates were found for that search — try widening the extra searches.")

        for rank, (track, feat, score, comps) in enumerate(ranked, start=1):
            score = _finite(score, 0.0)
            try:
                reasons = similarity.explain(seed_feat, feat, comps)
            except Exception:
                reasons = ["closest overall match in the pool"]
            with st.container(border=True):
                art_col, main_col = st.columns([1, 6])
                with art_col:
                    show_artwork(track)
                with main_col:
                    st.markdown(
                        f'<span class="hl-badge">{score:.0f}% match</span>'
                        f'<span class="hl-rank">#{rank}</span>'
                        f'<span class="hl-track-title">{html.escape(track.title or "Unknown title")}</span>'
                        f' <span class="hl-track-artist">— {html.escape(track.artist or "Unknown artist")}</span>',
                        unsafe_allow_html=True,
                    )
                    st.progress(_clamp01(score / 100.0))
                    meta_bits = [
                        _fmt_bpm(feat),
                        html.escape(str(feat.get("key") or "—")),
                        f"energy {_fmt_energy(feat)}",
                        similarity.camelot_code(feat),
                        similarity.harmonic_relation(seed_feat, feat),
                    ]
                    if track.album:
                        meta_bits.append(html.escape(track.album))
                    st.markdown(
                        f'<div class="hl-meta">{" · ".join(meta_bits)}</div>',
                        unsafe_allow_html=True,
                    )
                    chips = ""
                    if rank == 1 and sort_mode == "Best match":
                        chips += '<span class="hl-chip-best">★ Best match</span>'
                    chips += "".join(
                        f'<span class="hl-chip">{html.escape(r)}</span>' for r in reasons
                    )
                    st.markdown(
                        f'<div class="hl-chips">{chips}</div>', unsafe_allow_html=True
                    )
                    with st.expander("Why this match"):
                        st.caption(
                            "How alike the two songs are on each measured component "
                            "(share of the overall score in parentheses)."
                        )
                        breakdown = similarity.score_breakdown(comps, active_weights)
                        for comp_key, comp_label, _ in COMPONENTS:
                            part = breakdown[comp_key]
                            st.progress(
                                part["closeness"],
                                text=(f"{comp_label} — {part['closeness']:.0%} alike · "
                                      f"{part['weight']:.0%} weight · "
                                      f"{part['share_of_distance']:.0%} of the distance"),
                            )
                    play_col, link_col = st.columns([4, 1.4])
                    with play_col:
                        if track.preview_url:
                            st.audio(track.preview_url)
                        else:
                            st.caption("No preview available.")
                    with link_col:
                        if track.store_url:
                            st.link_button(
                                "Open in Apple Music",
                                track.store_url,
                                use_container_width=True,
                            )

    with profile_tab:
        pool_profile = profile.summarize_pool(seed_feat, [f for _, f in analyzed_pool])
        if not pool_profile["count"]:
            st.info("No analyzed candidates to profile yet.")
        else:
            st.markdown('<div class="hl-section">Where the seed sits</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="hl-muted">{pool_profile["count"]} previews analyzed · '
                f'{pool_profile["same_key"]} in the seed key · seed energy is at the '
                f'{pool_profile["energy"]["seed_percentile"]:.0f}th percentile of this pool.</div>',
                unsafe_allow_html=True,
            )
            with st.container(border=True):
                st.markdown(_scatter_svg(seed_feat, ranked_base), unsafe_allow_html=True)
                st.caption("Shown matches only. Larger, brighter points score closer; the violet ring is the seed.")
            left, right = st.columns(2)
            with left:
                with st.container(border=True):
                    st.markdown('<div class="hl-section">Average closeness</div>', unsafe_allow_html=True)
                    st.markdown(_bars(profile.component_averages(ranked_base)), unsafe_allow_html=True)
            with right:
                with st.container(border=True):
                    st.markdown('<div class="hl-section">Pool in numbers</div>', unsafe_allow_html=True)
                    rows = []
                    for label, field, unit in (
                        ("Tempo", "tempo", " BPM"), ("Energy", "energy", ""),
                        ("Brightness", "brightness", " Hz"),
                    ):
                        d = pool_profile[field]
                        rows.append(
                            f'<div class="hl-seq"><span></span><span><strong>{label}</strong><br>'
                            f'<span class="hl-muted">pool {d["min"]:.3g}–{d["max"]:.3g}{unit} · median {d["median"]:.3g}</span></span>'
                            f'<strong>{d["seed_percentile"]:.0f}th %ile</strong></div>'
                        )
                    st.markdown("".join(rows), unsafe_allow_html=True)
                    st.caption("Most common keys: " + " · ".join(
                        f"{k} ({v})" for k, v in pool_profile["keys"][:5]
                    ))

    with playlist_tab:
        sequenced = similarity.sequence_tracks(seed_feat, ranked_base, active_weights)
        st.markdown('<div class="hl-section">Smooth-transition sequence</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="hl-muted">Greedy nearest-neighbour order from the seed, using the active '
            'weights — built to avoid jarring jumps, not simply to repeat the ranking.</div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            rows = []
            for i, (track, feat, score, _) in enumerate(sequenced, 1):
                rows.append(
                    f'<div class="hl-seq"><div class="hl-seq-num">{i}</div>'
                    f'<div><strong>{html.escape(track.title)}</strong> '
                    f'<span class="hl-muted">— {html.escape(track.artist)}</span><br>'
                    f'<span class="hl-muted">{_fmt_bpm(feat)} · {html.escape(str(feat.get("key")))} · '
                    f'{similarity.camelot_code(feat)}</span></div>'
                    f'<strong>{_finite(score, 0.0):.0f}%</strong></div>'
                )
            st.markdown("".join(rows) or '<div class="hl-muted">No matches to sequence.</div>', unsafe_allow_html=True)
        if sequenced:
            st.caption("Exports keep the measurements. M3U contains public 30-second previews, not full tracks.")
            cols = st.columns(4)
            for col, fmt, ext, mime in zip(
                cols,
                ("csv", "json", "markdown", "m3u"),
                ("csv", "json", "md", "m3u"),
                ("text/csv", "application/json", "text/markdown", "audio/x-mpegurl"),
            ):
                with col:
                    st.download_button(
                        fmt.upper(), export.export_results(sequenced, fmt, active_weights),
                        file_name=f"hearlike-matches.{ext}", mime=mime,
                        use_container_width=True,
                    )

elif not error:
    # --- Empty state -------------------------------------------------------
    with st.container(border=True):
        st.markdown(
            """
            <div class="hl-empty">
                <div class="hl-empty-art">🎧</div>
                <div class="hl-empty-title">Search a song to hear its neighborhood</div>
                <div class="hl-empty-sub">
                    Pick a track in the sidebar and hearlike will map the songs
                    that live closest to it in tempo, key, energy, brightness
                    and timbre. Or pick one of the examples in the sidebar
                    to jump straight in.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="hl-footer">hearlike · features measured from 30-second iTunes previews · audio analysis by librosa</div>',
    unsafe_allow_html=True,
)
