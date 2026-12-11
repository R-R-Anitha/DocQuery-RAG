"""theme.py - colour palettes, font family and font size controls for DocQuery.

Usage in app.py:
    import streamlit as st
    from theme import apply_theme, appearance_controls

    st.set_page_config(page_title="DocQuery", layout="wide")
    apply_theme()            # call once, right after set_page_config

    # inside your Settings page:
    appearance_controls()
"""
import streamlit as st

PALETTES = {
    "Ocean":    dict(bg="#F0F7FF", surface="#FFFFFF", sidebar="#DCEBFF", text="#0F2A43",
                     muted="#4A6580", accent="#1E6FD9", accent_text="#FFFFFF", border="#B9D3F2"),
    "Forest":   dict(bg="#F1F8F3", surface="#FFFFFF", sidebar="#DDEFE2", text="#13301F",
                     muted="#4C6B57", accent="#2E8B57", accent_text="#FFFFFF", border="#B8DAC4"),
    "Sunset":   dict(bg="#FFF6EF", surface="#FFFFFF", sidebar="#FFE3D0", text="#3B1E10",
                     muted="#7A5644", accent="#E8590C", accent_text="#FFFFFF", border="#F5CBB0"),
    "Violet":   dict(bg="#F7F3FF", surface="#FFFFFF", sidebar="#E8DEFF", text="#27164A",
                     muted="#62528A", accent="#7C3AED", accent_text="#FFFFFF", border="#D4C4F7"),
    "Rose":     dict(bg="#FFF2F6", surface="#FFFFFF", sidebar="#FFDCE7", text="#4A1226",
                     muted="#85505F", accent="#D6336C", accent_text="#FFFFFF", border="#F7C2D3"),
    "Midnight": dict(bg="#0F1724", surface="#182234", sidebar="#0B1220", text="#E8EEF7",
                     muted="#9FB0C8", accent="#38BDF8", accent_text="#06202E", border="#2A3A55"),
}

FONT_SIZES = {"Small": 14, "Medium": 16, "Large": 18, "Extra large": 21}

FONTS = {
    "Inter":       ("Inter", "Inter:wght@400;500;600;700"),
    "Poppins":     ("Poppins", "Poppins:wght@400;500;600;700"),
    "Nunito":      ("Nunito", "Nunito:wght@400;600;700"),
    "Merriweather": ("Merriweather", "Merriweather:wght@400;700"),
    "System":      ("system-ui", None),
}

DEFAULTS = {"theme_palette": "Ocean", "theme_size": "Medium", "theme_font": "Inter"}


def _get(key):
    return st.session_state.get(key, DEFAULTS[key])


def _css(p, px, family, gfont):
    imp = (f"@import url('https://fonts.googleapis.com/css2?family={gfont}&display=swap');"
           if gfont else "")
    return f"""
<style>
{imp}
html {{ font-size: {px}px; }}
html, body, .stApp, .stApp * {{ font-family: '{family}', sans-serif; }}
.stApp {{ background: {p['bg']}; color: {p['text']}; }}
h1, h2, h3, h4, h5, h6, .stMarkdown, p, li, span, label, div {{ color: {p['text']}; }}
[data-testid="stCaptionContainer"], small {{ color: {p['muted']} !important; }}
h1, h2, h3 {{ font-weight: 700; letter-spacing: -0.01em; }}
h1 {{ border-bottom: 3px solid {p['accent']}; padding-bottom: .3rem; display: inline-block; }}

/* labels were too faint: make them clear and bold */
[data-testid="stWidgetLabel"] p, label p {{ color: {p['text']} !important; font-weight: 600; opacity: 1 !important; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: {p['sidebar']}; border-right: 1px solid {p['border']}; }}

/* inputs, selects, text areas */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, textarea {{
  background: {p['surface']} !important; color: {p['text']} !important;
  border-radius: 10px !important; border: 1px solid {p['border']} !important; }}
input, textarea, [data-baseweb="select"] * {{ color: {p['text']} !important; }}

/* buttons */
.stButton > button, .stDownloadButton > button {{
  background: {p['surface']}; color: {p['text']}; border: 1px solid {p['accent']};
  border-radius: 10px; font-weight: 600; padding: .5rem 1.1rem; transition: all .15s ease; }}
.stButton > button:hover, .stDownloadButton > button:hover {{
  background: {p['accent']}; color: {p['accent_text']}; transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0,0,0,.15); }}
.stButton > button[kind="primary"] {{ background: {p['accent']}; color: {p['accent_text']}; }}

/* chat bubbles */
[data-testid="stChatMessage"] {{
  background: {p['surface']}; border: 1px solid {p['border']};
  border-radius: 14px; padding: .9rem 1rem; margin-bottom: .6rem; }}
[data-testid="stChatInput"] {{ border-radius: 14px; border: 2px solid {p['accent']}; }}

/* sliders, radios, progress */
[data-baseweb="slider"] div[role="slider"] {{ background: {p['accent']} !important; }}
[data-testid="stSliderThumbValue"] {{ color: {p['accent']} !important; font-weight: 700; }}
[role="radiogroup"] label span {{ color: {p['text']} !important; }}
.stProgress > div > div > div > div {{ background: {p['accent']}; }}

/* expanders, metrics, file uploader, alerts */
[data-testid="stExpander"], [data-testid="stFileUploaderDropzone"], [data-testid="stMetric"] {{
  background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 12px; }}
[data-testid="stAlert"] {{ border-radius: 12px; }}
</style>
"""


def apply_theme():
    p = PALETTES[_get("theme_palette")]
    family, gfont = FONTS[_get("theme_font")]
    px = FONT_SIZES[_get("theme_size")]
    st.markdown(_css(p, px, family, gfont), unsafe_allow_html=True)


def _save(widget_key, store_key):
    st.session_state[store_key] = st.session_state[widget_key]


def appearance_controls():
    """Render the Appearance section (put it on the Settings page)."""
    st.subheader("Appearance")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.selectbox("Colour theme", list(PALETTES), key="_w_palette",
                     index=list(PALETTES).index(_get("theme_palette")),
                     on_change=_save, args=("_w_palette", "theme_palette"))
    with c2:
        st.selectbox("Font", list(FONTS), key="_w_font",
                     index=list(FONTS).index(_get("theme_font")),
                     on_change=_save, args=("_w_font", "theme_font"))
    with c3:
        st.select_slider("Text size", list(FONT_SIZES), key="_w_size",
                         value=_get("theme_size"),
                         on_change=_save, args=("_w_size", "theme_size"))
    # colour swatches preview
    p = PALETTES[_get("theme_palette")]
    st.markdown(
        "<div style='display:flex;gap:8px;margin-top:6px'>"
        + "".join(f"<div style='width:44px;height:26px;border-radius:6px;background:{p[k]};"
                  f"border:1px solid {p['border']}'></div>"
                  for k in ("bg", "sidebar", "surface", "accent"))
        + "</div>", unsafe_allow_html=True)
