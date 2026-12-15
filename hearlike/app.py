"""Streamlit UI: python -m streamlit run hearlike/app.py"""

import html
import math

import streamlit as st

from hearlike import export, profile, similarity
from hearlike.cli import find_pool

st.set_page_config(page_title="hearlike", layout="wide")

# ---------------------------------------------------------------------------
# Theme: flat and quiet, like a music player. Near-black, white text,
# grey secondary text, one green accent for the primary action only.
# The base dark theme lives in .streamlit/config.toml; this is layout.
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    html, body, [class*="css"], .stApp, input, button, select, textarea {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                     "Helvetica Neue", Arial, sans-serif;
    }
    .stApp { background: #121212; color: #ffffff; color-scheme: dark; }
    .block-container { max-width: 1080px; padding: 2.4rem 2.6rem 3rem 2.6rem; }
    [data-testid="stVerticalBlock"] { gap: 0.65rem; }
    #MainMenu, footer { visibility: hidden; }
    [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
    header[data-testid="stHeader"] { background: transparent; }

    /* Sidebar */
    [data-testid="stSidebar"] { background: #000000; border-right: none; }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
    [data-testid="stSidebar"] hr { border-color: #1f1f1f; margin: 1.1rem 0; }
    .hl-wordmark { font-size: 1.35rem; font-weight: 700; letter-spacing: -0.02em; color: #ffffff; }
    .hl-wordmark-sub { font-size: 0.82rem; color: #b3b3b3; margin: 0.2rem 0 1.2rem 0; line-height: 1.45; }

    /* Form controls: flat dark fields, no outlines until focus */
    [data-testid="stWidgetLabel"] p { font-size: 0.8rem; font-weight: 600; color: #b3b3b3; }
    [data-testid="stTextInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background: #1f1f1f !important; color: #ffffff !important;
        border: 1px solid transparent !important; border-radius: 6px !important;
        font-size: 0.9rem;
    }
    [data-testid="stTextInput"] input:focus { border-color: #535353 !important; box-shadow: none !important; }
    [data-testid="stTextInput"] > div { background: transparent !important; border: none !important; }
    [data-testid="stCaptionContainer"] p, .stCaption p { color: #b3b3b3 !important; font-size: 0.82rem; }

    .stButton > button, [data-testid="stDownloadButton"] > button {
        border-radius: 999px; font-weight: 700; font-size: 0.88rem; box-shadow: none;
    }
    button[kind="primary"] { background: #1ed760; border: none; color: #000000; }
    button[kind="primary"]:hover { background: #3be477; color: #000000; }
    button[kind="secondary"] { background: transparent; border: 1px solid #535353; color: #ffffff; }
    button[kind="secondary"]:hover { border-color: #ffffff; color: #ffffff; background: transparent; }

    /* Expanders read as plain rows, not boxes */
    [data-testid="stExpander"] details {
        border: none !important; border-radius: 0 !important; background: transparent !important;
    }
    [data-testid="stExpander"] summary { padding: 0.45rem 0 !important; color: #b3b3b3; font-size: 0.88rem; font-weight: 600; }
    [data-testid="stExpander"] summary:hover { color: #ffffff; }
    [data-testid="stExpander"] summary svg { fill: #b3b3b3; }

    /* Tabs */
    [data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 1.4rem; border-bottom: 1px solid #232323; }
    [data-testid="stTabs"] button { font-size: 0.9rem; font-weight: 600; color: #b3b3b3; padding: 0.5rem 0.1rem; }
    [data-testid="stTabs"] button[aria-selected="true"],
    [data-testid="stTabs"] button[aria-selected="true"] * { color: #ffffff !important; }

    /* Seed header, playlist style */
    .hl-seed { display: flex; gap: 1.6rem; align-items: flex-end; padding: 0.4rem 0 1.6rem 0; }
    .hl-seed img, .hl-seed .hl-art-fallback {
        width: 176px; height: 176px; object-fit: cover; border-radius: 4px; flex: none; background: #282828;
    }
    .hl-seed-kind { font-size: 0.8rem; font-weight: 600; color: #ffffff; margin-bottom: 0.4rem; }
    .hl-seed-title { font-size: 2.9rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.05; color: #ffffff; overflow-wrap: anywhere; }
    .hl-seed-sub { font-size: 0.92rem; color: #ffffff; font-weight: 600; margin-top: 0.7rem; }
    .hl-seed-sub span, .hl-seed-meta { color: #b3b3b3; font-weight: 400; }
    .hl-seed-meta { font-size: 0.85rem; margin-top: 0.25rem; }
    .hl-seed audio { width: 320px; margin-top: 0.9rem; }

    /* Native preview players */
    audio { height: 32px; color-scheme: dark; }

    /* Track list */
    .hl-list-head, .hl-row {
        display: grid; align-items: center; column-gap: 1rem;
        grid-template-columns: 22px 48px minmax(180px, 1.5fr) minmax(150px, 1fr) 52px 190px;
        padding: 0 0.6rem;
    }
    .hl-list-head {
        font-size: 0.78rem; color: #b3b3b3; padding-bottom: 0.5rem;
        border-bottom: 1px solid #232323; margin-top: 0.6rem;
    }
    .hl-row { min-height: 64px; border-radius: 4px; padding-top: 0.35rem; padding-bottom: 0.35rem; }
    .hl-row:hover { background: #1a1a1a; }
    .hl-rank { color: #b3b3b3; font-size: 0.9rem; text-align: right; }
    .hl-row img, .hl-row .hl-art-fallback { width: 48px; height: 48px; object-fit: cover; border-radius: 4px; background: #282828; }
    .hl-track-title { font-size: 0.95rem; font-weight: 500; color: #ffffff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .hl-track-artist { font-size: 0.85rem; color: #b3b3b3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 0.1rem; }
    .hl-meta { font-size: 0.83rem; color: #b3b3b3; line-height: 1.45; }
    .hl-meta div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .hl-match { font-size: 0.9rem; color: #b3b3b3; text-align: right; font-variant-numeric: tabular-nums; }
    .hl-row audio { width: 190px; }
    .hl-no-preview { font-size: 0.8rem; color: #727272; }
    .hl-art-fallback { display: block; }

    /* Per-track explanation, closed by default */
    details.hl-why { margin: 0 0.6rem 0.35rem 6.4rem; }
    details.hl-why summary {
        list-style: none; cursor: pointer; font-size: 0.78rem; color: #727272; width: fit-content;
    }
    details.hl-why summary::-webkit-details-marker { display: none; }
    details.hl-why summary:hover { color: #ffffff; }
    .hl-why-body { padding: 0.7rem 0 0.9rem 0; max-width: 620px; font-size: 0.85rem; color: #b3b3b3; line-height: 1.55; }
    .hl-why-body a { color: #ffffff; text-decoration: underline; text-underline-offset: 3px; }
    .hl-why-body a:hover { color: #1ed760; }

    .hl-section { font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; color: #ffffff; margin: 1.2rem 0 0.35rem 0; }
    .hl-muted { color: #b3b3b3; font-size: 0.86rem; line-height: 1.55; }
    .hl-bar-row { display: grid; grid-template-columns: 150px 1fr 44px; gap: 0.8rem; align-items: center; margin: 0.5rem 0; font-size: 0.83rem; color: #b3b3b3; }
    .hl-bar-track { height: 4px; border-radius: 2px; background: #2a2a2a; overflow: hidden; }
    .hl-bar-fill { height: 100%; background: #ffffff; }
    .hl-bar-row strong { color: #ffffff; font-weight: 500; text-align: right; font-variant-numeric: tabular-nums; }
    .hl-seq { display: grid; grid-template-columns: 28px 1fr auto; gap: 1rem; align-items: center; padding: 0.6rem 0.6rem; border-radius: 4px; font-size: 0.92rem; }
    .hl-seq:hover { background: #1a1a1a; }
    .hl-seq-num { color: #b3b3b3; font-size: 0.9rem; text-align: right; }
    .hl-seq strong { font-weight: 500; color: #ffffff; }
    .hl-seq .hl-match { min-width: 44px; }

    .hl-empty { padding: 4.5rem 0 3rem 0; max-width: 520px; }
    .hl-empty-title { font-size: 2rem; font-weight: 800; letter-spacing: -0.03em; color: #ffffff; line-height: 1.15; }
    .hl-empty-sub { font-size: 0.92rem; color: #b3b3b3; margin-top: 0.8rem; line-height: 1.6; }
    .hl-footer { font-size: 0.76rem; color: #727272; padding: 2.4rem 0 0 0; border-top: 1px solid #232323; margin-top: 2.4rem; }
    @media (max-width: 900px) {
        .hl-list-head, .hl-row { grid-template-columns: 22px 48px minmax(140px, 1fr) 52px; }
        .hl-list-head .hl-col-meta, .hl-list-head .hl-col-preview, .hl-row .hl-meta, .hl-row .hl-preview { display: none; }
        .hl-seed { flex-direction: column; align-items: flex-start; }
        .hl-seed-title { font-size: 2.1rem; }
    }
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



def _artwork_html(track) -> str:
    """Square artwork, or a plain dark tile when there is none."""
    url = hi_res(track.artwork) or track.artwork
    if not url:
        return '<span class="hl-art-fallback"></span>'
    return f'<img src="{html.escape(url, quote=True)}" alt="" loading="lazy">'


def _audio_html(url: str | None) -> str:
    if not url:
        return '<span class="hl-no-preview">No preview</span>'
    return (
        f'<audio controls preload="none" src="{html.escape(url, quote=True)}"></audio>'
    )


def _camelot(feat: dict) -> str:
    try:
        return similarity.camelot_code(feat)
    except Exception:
        return "—"


def _harmonic(seed_feat: dict, feat: dict) -> str:
    try:
        return similarity.harmonic_relation(seed_feat, feat)
    except Exception:
        return ""


def _breakdown_html(comps: dict, weights: dict) -> str:
    """Component closeness as plain bars, with weight and distance share."""
    breakdown = similarity.score_breakdown(comps, weights)
    rows = []
    for comp_key, comp_label, _ in COMPONENTS:
        part = breakdown[comp_key]
        rows.append(
            f'<div class="hl-bar-row"><span>{comp_label}</span>'
            f'<div class="hl-bar-track"><div class="hl-bar-fill" '
            f'style="width:{_clamp01(part["closeness"]):.1%}"></div></div>'
            f'<strong>{part["closeness"]:.0%}</strong></div>'
            f'<div class="hl-muted" style="font-size:0.76rem;margin:-0.2rem 0 0.4rem 0">'
            f'{part["weight"]:.0%} of the score · '
            f'{part["share_of_distance"]:.0%} of the distance from the seed</div>'
        )
    return "".join(rows)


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
        f'<line x1="58" x2="848" y1="{y}" y2="{y}" stroke="#232323"/>'
        for y in (54, 114, 173, 233, 292)
    )
    dots = []
    for feat, score, _ in points[1:]:
        dots.append(
            f'<circle cx="{x_pos(float(feat["tempo"])):.1f}" '
            f'cy="{y_pos(float(feat["brightness"])):.1f}" r="{4 + score / 22:.1f}" '
            f'fill="rgba(179,179,179,{0.35 + score / 200:.2f})" '
            '/>'
        )
    seed = points[0][0]
    sx, sy = x_pos(float(seed["tempo"])), y_pos(float(seed["brightness"]))
    dots.append(
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="8" fill="#1ed760" '
        f'stroke="#121212" stroke-width="2"/><text x="{sx + 15:.1f}" y="{sy + 4:.1f}" '
        'fill="#ffffff" font-size="13" font-weight="600">seed</text>'
    )
    return (
        '<svg viewBox="0 0 900 340" width="100%" role="img" '
        'aria-label="Tempo and brightness scatter plot">'
        + grid + "".join(dots)
        + f'<text x="58" y="322" fill="#b3b3b3" font-size="12">{2 ** x0:.0f} BPM</text>'
        + f'<text x="790" y="322" fill="#b3b3b3" font-size="12">{2 ** x1:.0f} BPM</text>'
        + f'<text x="58" y="28" fill="#b3b3b3" font-size="12">brightness {y1:,.0f} Hz</text>'
        + '<text x="400" y="322" fill="#727272" font-size="11">tempo (log scale) →</text></svg>'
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
    st.markdown(
        '<div class="hl-wordmark">hearlike</div>'
        '<div class="hl-wordmark-sub">Songs matched on the audio itself.</div>',
        unsafe_allow_html=True,
    )
    st.selectbox(
        "Example",
        ["Pick an example", *PRESETS],
        key="hl_preset",
        on_change=_apply_preset,
    )
    title = st.text_input("Song", key="hl_title")
    artist = st.text_input("Artist", key="hl_artist")
    go = st.button("Find similar", type="primary", use_container_width=True)
    st.divider()
    with st.expander("Search options"):
        extra = st.text_input(
            "Extra searches",
            key="hl_extra",
            help="Comma separated. Widens the pool of candidates.",
        )
        limit = st.slider("Matches to show", 3, 20, 10, key="hl_limit")
    with st.expander("Ranking settings"):
        st.caption("Re-ranks the analyzed pool instantly. No previews are downloaded again.")
        preset = st.selectbox("Preset", list(similarity.WEIGHT_PRESETS), key="hl_weight_preset")
        diversity = st.slider(
            "Diversity", 0.0, 0.8, 0.0, 0.05, key="hl_diversity",
            help="Maximal marginal relevance: higher values avoid near-duplicate matches.",
        )
        max_per_artist = st.slider("Max songs per artist", 1, 10, 10, key="hl_max_artist")
        use_custom = st.checkbox("Custom weights", key="hl_custom")
        if use_custom:
            custom_weights = {
                name: st.slider(name.title(), 0, 50, int(similarity.WEIGHTS[name] * 100), key=f"hl_w_{name}")
                for name in similarity.COMPONENT_NAMES
            }
        else:
            custom_weights = {
                name: st.session_state.get(f"hl_w_{name}", int(similarity.WEIGHTS[name] * 100))
                for name in similarity.COMPONENT_NAMES
            }
    try:
        active_weights = similarity.normalize_weights(
            custom_weights if use_custom else similarity.WEIGHT_PRESETS[preset]
        )
    except ValueError:
        active_weights = dict(similarity.WEIGHTS)
        st.caption("Custom weights were all zero, so Balanced is active.")
    with st.expander("How it works"):
        st.markdown(
            "hearlike listens to each song's 30-second preview and measures its "
            "tempo, key, energy, brightness, and timbre (MFCC texture), then ranks "
            "the pool by how close those measurements land. No genre tags, no "
            "collaborative filtering. First runs are slower while previews are "
            "analyzed; results are cached afterwards."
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

    # --- Seed header -------------------------------------------------------
    measurements = [
        _fmt_bpm(seed_feat),
        str(seed_feat.get("key") or "—"),
        f"energy {_fmt_energy(seed_feat)}",
    ]
    brightness = _finite(seed_feat.get("brightness"))
    if brightness is not None:
        measurements.append(f"{brightness:,.0f} Hz")
    album_bits = [b for b in (seed.album, seed.genre) if b]
    st.markdown(
        '<div class="hl-seed">'
        + _artwork_html(seed)
        + '<div><div class="hl-seed-kind">Seed track</div>'
        + f'<div class="hl-seed-title">{html.escape(seed.title or "Unknown title")}</div>'
        + f'<div class="hl-seed-sub">{html.escape(seed.artist or "Unknown artist")}'
        + (f' <span>· {html.escape(" · ".join(album_bits))}</span>' if album_bits else "")
        + '</div>'
        + f'<div class="hl-seed-meta">{html.escape(" · ".join(measurements))}</div>'
        + _audio_html(seed.preview_url)
        + '</div></div>',
        unsafe_allow_html=True,
    )

    matches_tab, profile_tab, playlist_tab = st.tabs(
        ["Closest matches", "Sound profile", "Playlist & export"]
    )
    with matches_tab:
        ranked = list(ranked_base)
        with st.expander("Sort and filter"):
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
                f"{len(ranked)} songs · best {max(scores):.0f}% · "
                f"average {sum(scores) / len(scores):.0f}%"
            )
        if st.session_state.get("hl_search_key") not in (
            None,
            (title.strip(), artist.strip(), extra),
        ):
            st.caption("Search settings changed. Press **Find similar** to refresh these results.")

        if not ranked:
            if min_match:
                st.info(
                    f"No matches at {min_match}% or above. Lower the minimum match "
                    "or widen the extra searches."
                )
            else:
                st.info("No candidates were found for that search. Try widening the extra searches.")
        else:
            st.markdown(
                '<div class="hl-list-head"><span style="text-align:right">#</span><span></span>'
                '<span>Title</span><span class="hl-col-meta">Details</span>'
                '<span style="text-align:right">Match</span>'
                '<span class="hl-col-preview">Preview</span></div>',
                unsafe_allow_html=True,
            )

        for rank, (track, feat, score, comps) in enumerate(ranked, start=1):
            score = _finite(score, 0.0)
            try:
                reasons = similarity.explain(seed_feat, feat, comps)
            except Exception:
                reasons = ["closest overall match in the pool"]
            detail_bits = [
                _fmt_bpm(feat),
                str(feat.get("key") or "—"),
                _camelot(feat),
            ]
            second_line = " · ".join(
                b for b in (f"energy {_fmt_energy(feat)}", _harmonic(seed_feat, feat)) if b
            )
            reason_text = ", ".join(reasons)
            why = html.escape(reason_text[:1].upper() + reason_text[1:])
            if track.album:
                why += f'. Album: {html.escape(track.album)}'
            link = (
                f'<p><a href="{html.escape(track.store_url, quote=True)}" '
                'target="_blank" rel="noopener">Open in Apple Music</a></p>'
                if track.store_url else ""
            )
            st.markdown(
                '<div class="hl-row">'
                f'<span class="hl-rank">{rank}</span>'
                + _artwork_html(track)
                + f'<div><div class="hl-track-title">{html.escape(track.title or "Unknown title")}</div>'
                f'<div class="hl-track-artist">{html.escape(track.artist or "Unknown artist")}</div></div>'
                f'<div class="hl-meta"><div>{html.escape(" · ".join(detail_bits))}</div>'
                f'<div>{html.escape(second_line)}</div></div>'
                f'<span class="hl-match">{score:.0f}%</span>'
                f'<span class="hl-preview">{_audio_html(track.preview_url)}</span>'
                '</div>'
                '<details class="hl-why"><summary>Why this match</summary>'
                f'<div class="hl-why-body"><p>{why}.</p>'
                + _breakdown_html(comps, active_weights)
                + link
                + '</div></details>',
                unsafe_allow_html=True,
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
            st.markdown(_scatter_svg(seed_feat, ranked_base), unsafe_allow_html=True)
            st.caption("Shown matches only. Larger points score closer; the green point is the seed.")
            left, right = st.columns(2)
            with left:
                st.markdown('<div class="hl-section">Average closeness</div>', unsafe_allow_html=True)
                st.markdown(_bars(profile.component_averages(ranked_base)), unsafe_allow_html=True)
            with right:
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
        rows = []
        for i, (track, feat, score, _) in enumerate(sequenced, 1):
            rows.append(
                f'<div class="hl-seq"><div class="hl-seq-num">{i}</div>'
                f'<div><strong>{html.escape(track.title)}</strong> '
                f'<span class="hl-muted">— {html.escape(track.artist)}</span><br>'
                f'<span class="hl-muted">{_fmt_bpm(feat)} · {html.escape(str(feat.get("key")))} · '
                f'{_camelot(feat)}</span></div>'
                f'<span class="hl-match">{_finite(score, 0.0):.0f}%</span></div>'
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
    st.markdown(
        """
        <div class="hl-empty">
            <div class="hl-empty-title">Find songs that sound alike</div>
            <div class="hl-empty-sub">
                Search for a song on the left. hearlike measures tempo, key,
                energy, brightness and timbre from 30-second previews, then
                ranks other songs by how close they actually sound.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="hl-footer">hearlike · features measured from 30-second iTunes previews · audio analysis by librosa</div>',
    unsafe_allow_html=True,
)
