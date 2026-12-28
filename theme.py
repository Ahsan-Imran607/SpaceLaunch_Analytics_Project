"""Dashboard appearance: dark/light mode, theme colour, font style and text size."""

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st


ACCENTS = {
    "Lime": "#B5E645",
    "Ocean": "#2F6FED",
    "Violet": "#7C3AED",
    "Rose": "#E8366F",
    "Sunset": "#FF7A3D",
    "Gold": "#EBB92D",
    "Forest": "#22C55E",
    "Teal": "#2DEEDC",
}

# name -> (CSS font stack, Google Fonts query or None)
FONTS = {
    "IBM Plex Sans": ("'IBM Plex Sans', sans-serif", "IBM+Plex+Sans"),
    "Space Grotesk": ("'Space Grotesk', sans-serif", "Space+Grotesk"),
    "Inter": ("'Inter', sans-serif", "Inter"),
    "Poppins": ("'Poppins', sans-serif", "Poppins"),
    "Nunito": ("'Nunito', sans-serif", "Nunito"),
    "Lexend": ("'Lexend', sans-serif", "Lexend"),
    "Lora (serif)": ("'Lora', serif", "Lora"),
    "DM Mono": ("'DM Mono', monospace", "DM+Mono"),
    "System": ("system-ui, 'Segoe UI', sans-serif", None),
}

# label -> root font size in pixels
TEXT_SIZES = {"S": 14, "M": 16, "L": 18, "XL": 20}

MODES = {
    "dark": {
        "bg": "#0A1020", "surface": "#131C33", "surface_alt": "#0E1629",
        "border": "#24304F", "text": "#E8ECF5", "muted": "#8B97B5",
        "grid": "#1E2A47",
    },
    "light": {
        "bg": "#F4F6FB", "surface": "#FFFFFF", "surface_alt": "#EAEEF7",
        "border": "#D5DBEA", "text": "#141B2D", "muted": "#58637F",
        "grid": "#E3E7F1",
    },
}

DEFAULTS = {
    "mode": "dark",
    "accent": "Sunset",
    "custom_color": ACCENTS["Sunset"],
    "font": "IBM Plex Sans",
    "text_size": "M",
}


# ---------- Button callbacks ----------

def _toggle_mode():
    st.session_state.mode = "light" if st.session_state.mode == "dark" else "dark"


def _pick_accent(name):
    st.session_state.accent = name
    st.session_state.custom_color = ACCENTS[name]


def _pick_custom():
    st.session_state.accent = "Custom"


def _set(key, value):
    st.session_state[key] = value


def _slug(name):
    return "".join(c for c in name if c.isalnum())


def _mix(color_a, color_b, amount):
    """Blend two hex colours; amount is the share of color_b."""
    a = [int(color_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(color_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * amount):02X}" for x, y in zip(a, b))


def _on_color(color):
    """Black or white text, whichever reads better on the colour."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#10131C" if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else "#FFFFFF"


# ---------- Toolbar ----------

def render_toolbar():
    """Top-right buttons: Theme & font, light/dark mode, refresh data."""
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)
    state = st.session_state

    with st.container(key="toolbar", horizontal=True, horizontal_alignment="right"):
        with st.popover("🎨 Theme & font"):
            st.markdown("**Theme color**")
            columns = st.columns(2)
            for index, name in enumerate(ACCENTS):
                columns[index % 2].button(
                    name,
                    key=f"accent_{name}",
                    type="primary" if state.accent == name else "secondary",
                    on_click=_pick_accent,
                    args=(name,),
                    width="stretch",
                )
            st.color_picker("Custom color", key="custom_color", on_change=_pick_custom)

            st.markdown("**Font style**")
            columns = st.columns(2)
            for index, name in enumerate(FONTS):
                columns[index % 2].button(
                    name,
                    key=f"font_{_slug(name)}",
                    type="primary" if state.font == name else "secondary",
                    on_click=_set,
                    args=("font", name),
                    width="stretch",
                )

            st.markdown("**Text size**")
            columns = st.columns(len(TEXT_SIZES))
            for column, name in zip(columns, TEXT_SIZES):
                column.button(
                    name,
                    key=f"size_{name}",
                    type="primary" if state.text_size == name else "secondary",
                    on_click=_set,
                    args=("text_size", name),
                    width="stretch",
                )

        st.button(
            "☀️ Light mode" if state.mode == "dark" else "🌙 Dark mode",
            key="mode_button",
            on_click=_toggle_mode,
        )
        st.button("↻ Refresh data", key="refresh_button", on_click=st.cache_data.clear)


# ---------- Theme ----------

def apply_theme():
    """Draw the toolbar, inject CSS, set the chart template, return the colours."""
    render_toolbar()
    state = st.session_state

    c = dict(MODES[state.mode])
    light = state.mode == "light"
    c["accent"] = (
        state.custom_color if state.accent == "Custom" else ACCENTS[state.accent]
    )
    c["on_accent"] = _on_color(c["accent"])
    # Darker accent for small text so pale colours stay readable on white
    c["accent_text"] = _mix(c["accent"], "#000000", 0.4) if light else c["accent"]
    c["accent_soft"] = _mix(c["surface"], c["accent"], 0.16)

    font, _ = FONTS[state.font]
    root_px = TEXT_SIZES[state.text_size]

    _set_chart_template(c, font, root_px)
    _inject_css(c, font, root_px, light)

    c["heatmap"] = [
        [0.0, c["surface"]],
        [0.5, _mix(c["surface"], c["accent"], 0.5)],
        [1.0, c["accent"]],
    ]
    return c


def _set_chart_template(c, font, root_px):
    axis = dict(
        gridcolor=c["grid"],
        zerolinecolor=c["border"],
        linecolor=c["border"],
        tickfont=dict(color=c["muted"]),
        title=dict(font=dict(color=c["muted"], size=root_px - 4)),
        automargin=True,
    )
    pio.templates["space"] = go.layout.Template(
        layout=go.Layout(
            font=dict(family=font, color=c["text"], size=root_px - 3),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            colorway=[c["accent"], "#4CC9F0", "#9D7BFF", "#3DDC97", "#FFB454", "#FF5C6C"],
            title=dict(font=dict(size=root_px + 1, color=c["text"]), x=0.01, xanchor="left"),
            margin=dict(l=16, r=36, t=64, b=24),
            xaxis=axis,
            yaxis=axis,
            legend=dict(
                orientation="h", yanchor="top", y=-0.22, x=0, title_text="",
                font=dict(color=c["muted"], size=root_px - 4),
            ),
            hoverlabel=dict(
                bgcolor=c["surface_alt"],
                bordercolor=c["accent"],
                font=dict(family=font, color=c["text"]),
            ),
            coloraxis=dict(colorbar=dict(outlinewidth=0, tickfont=dict(color=c["muted"]))),
        )
    )
    pio.templates.default = "space"


def _inject_css(c, font, root_px, light):
    families = "&".join(
        f"family={query}:wght@400;500" for _, query in FONTS.values() if query
    )
    swatches = "".join(
        f".st-key-accent_{name} button p::before {{ content: '●'; color: {color};"
        " margin-right: 0.5rem; }"
        for name, color in ACCENTS.items()
    )
    font_previews = "".join(
        f".st-key-font_{_slug(name)} button p {{ font-family: {stack} !important; }}"
        for name, (stack, _) in FONTS.items()
    )
    # The table is drawn on a canvas, which CSS colours cannot reach,
    # so light mode inverts the dark table instead.
    table_filter = "invert(0.93) hue-rotate(180deg)" if light else "none"

    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?{families}&display=swap');

html {{ font-size: {root_px}px; color-scheme: {"light" if light else "dark"}; }}

html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp button,
.stApp h1, .stApp h2, .stApp h3, [data-testid="stPopoverBody"] *:not([data-testid="stIconMaterial"]),
[data-testid="stMetricValue"] {{
    font-family: {font} !important;
}}

.stApp {{ background: {c["bg"]}; color: {c["text"]}; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stHeader"] * {{ color: {c["text"]}; }}
.block-container {{ max-width: 1440px; padding: 3.5rem 3rem 4rem 3rem; }}

h1, h2, h3, h4 {{ color: {c["text"]} !important; }}
h1 {{ font-size: 2.6rem !important; font-weight: 700 !important; }}
h2 {{
    font-size: 1.6rem !important;
    margin: 2.5rem 0 0.75rem 0 !important;
    padding: 0 0 0 0.9rem !important;
    border-left: 4px solid {c["accent"]};
    line-height: 1.2;
}}
h3 {{
    font-size: 1.05rem !important;
    font-weight: 500 !important;
    color: {c["muted"]} !important;
    padding-top: 0 !important;
}}
.stApp p, .stApp li, .stApp label, [data-testid="stMarkdownContainer"] {{ color: {c["text"]}; }}
[data-testid="stCaptionContainer"] {{ opacity: 1; }}
[data-testid="stCaptionContainer"] p {{ color: {c["muted"]}; }}
[data-testid="stMultiSelectDropdown"] * {{ color: {c["text"]}; }}
code {{ color: {c["accent_text"]} !important; background: {c["accent_soft"]} !important; }}

/* Sidebar */
[data-testid="stSidebar"] {{ background: {c["surface_alt"]}; border-right: 1px solid {c["border"]}; }}
[data-testid="stSidebar"] * {{ color: {c["text"]}; }}
[data-testid="stSidebar"] h2 {{ font-size: 1.2rem !important; margin-top: 0 !important; }}

/* Filters */
[data-baseweb="select"] > div, [data-testid="stMultiSelect"] [role="group"] {{
    background: {c["surface"]} !important;
    border-color: {c["border"]} !important;
}}
[data-baseweb="tag"], [data-testid="stMultiSelect"] [data-tag] {{
    background: {c["accent_soft"]} !important;
    border: 1px solid {c["accent"]};
    color: {c["text"]} !important;
}}
[data-baseweb="tag"] *, [data-testid="stMultiSelect"] [data-tag] * {{ color: {c["text"]} !important; }}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li,
[data-testid="stMultiSelectDropdown"], [role="listbox"] {{
    background: {c["surface"]} !important;
    color: {c["text"]} !important;
}}

/* Cards, charts, tables, alerts */
[data-testid="stMetric"] {{
    background: {c["surface"]};
    border: 1px solid {c["border"]};
    border-top: 3px solid {c["accent"]};
    border-radius: 14px;
    padding: 1.15rem 1.3rem;
}}
[data-testid="stMetricLabel"] p {{ color: {c["muted"]} !important; }}
[data-testid="stMetricValue"] * {{ color: {c["text"]}; }}
[data-testid="stPlotlyChart"] {{
    background: {c["surface"]};
    border: 1px solid {c["border"]};
    border-radius: 14px;
    padding: 0.5rem 0.75rem;
    overflow: hidden;
}}
[data-testid="stDataFrame"] {{ filter: {table_filter}; }}
[data-testid="stAlertContainer"] {{ background: {c["surface"]}; border: 1px solid {c["border"]}; }}
[data-testid="stAlertContainer"] * {{ color: {c["text"]} !important; }}

/* Buttons (toolbar, popover, download) */
.stButton button, .stPopover button, .stDownloadButton button {{
    background: {c["surface"]};
    color: {c["text"]};
    border: 1px solid {c["border"]};
    border-radius: 10px;
}}
.stButton button:hover, .stPopover button:hover {{ border-color: {c["accent"]}; color: {c["text"]}; }}
.stButton button[data-testid="stBaseButton-primary"] {{
    background: {c["accent_soft"]};
    border-color: {c["accent"]};
}}
.st-key-refresh_button button, .stDownloadButton button {{
    background: {c["accent"]};
    border-color: {c["accent"]};
}}
.st-key-refresh_button button p, .stDownloadButton button p {{ color: {c["on_accent"]} !important; }}

[data-testid="stPopoverBody"] {{
    background: {c["surface"]};
    border: 1px solid {c["border"]};
    color: {c["text"]};
    width: 22rem;
    max-height: 70vh;
    overflow-y: auto;
}}
{swatches}
{font_previews}

@media (max-width: 900px) {{
    .block-container {{ padding: 3.5rem 1rem 3rem 1rem; }}
    h1 {{ font-size: 1.9rem !important; }}
}}
</style>
""",
        unsafe_allow_html=True,
    )
