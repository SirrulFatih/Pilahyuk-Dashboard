import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from urllib.parse import quote

st.set_page_config(
    page_title="♻️ Sampah Daur Ulang Explorer",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Constants ────────────────────────────────────────────────────────────────
GITHUB_RAW = "https://raw.githubusercontent.com/DBSDicoding2026-UNTIRTA/Wranglingling/main"
CSV_URL = f"{GITHUB_RAW}/clean_sampah_metadata_updated.csv"
IMG_BASE = f"{GITHUB_RAW}/images"

ITEMS_PER_PAGE = 12
COLS = 4

CLASS_COLORS = {
    "Clothes": "#FF6B6B",
    "Kaca":    "#4ECDC4",
    "Kardus":  "#F4A261",
    "Kertas":  "#96CEB4",
    "Logam":   "#B0C4DE",
    "Organik": "#57CC99",
    "Plastik": "#5DADE2",
    "Residu":  "#F7DC6F",
}

CLASS_EMOJI = {
    "Clothes": "👕",
    "Kaca":    "🪟",
    "Kardus":  "📦",
    "Kertas":  "📄",
    "Logam":   "⚙️",
    "Organik": "🌿",
    "Plastik": "🧴",
    "Residu":  "🗑️",
}


# ─── CSS ──────────────────────────────────────────────────────────────────────
def inject_css() -> None:
    st.markdown(
        """
<style>
/* ── Global ── */
[data-testid="stAppViewContainer"] { background: #F0F2F6; }
[data-testid="stHeader"]           { background: transparent; }

/* ── Sidebar ── */
[data-testid="stSidebar"]          { background: #1A1D23 !important; }
[data-testid="stSidebar"] *        { color: #CBD5E1 !important; }
[data-testid="stSidebar"] h2       { color: #FFFFFF !important; font-size: 1.2rem !important; }
[data-testid="stSidebar"] .stRadio > label          { color: #94A3B8 !important; font-size: 13px; }
[data-testid="stSidebar"] .stRadio [role="radio"]   { accent-color: #5DADE2; }
[data-testid="stSidebar"] input    { background: #2D3748 !important; color: #E2E8F0 !important; border: 1px solid #4A5568 !important; border-radius: 8px !important; }
[data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] { background: #2D3748 !important; }

/* ── Metric cards ── */
[data-testid="metric-container"] {
    background: white;
    border-radius: 12px;
    padding: 14px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    border: 1px solid #E2E8F0;
}

/* ── Hero banner ── */
.hero {
    background: linear-gradient(135deg, #1A1D23 0%, #2D3748 100%);
    border-radius: 16px;
    padding: 28px 36px;
    margin-bottom: 24px;
}
.hero-title { color: white !important; font-size: 1.8rem; font-weight: 700; margin: 0 0 6px; }
.hero-sub   { color: #94A3B8; font-size: 0.9rem; margin: 0; }

/* ── Stat cards ── */
.stat-card {
    border-radius: 10px;
    padding: 10px 8px;
    text-align: center;
    cursor: default;
    transition: transform .15s ease, box-shadow .15s ease;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.12); }

/* ── Image cards ── */
.img-card {
    background: white;
    border-radius: 10px;
    padding: 8px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    margin-bottom: 8px;
    transition: transform .15s ease, box-shadow .15s ease;
}
.img-card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,0,0,0.12); }
.img-card img   { width: 100%; border-radius: 6px; aspect-ratio: 1; object-fit: cover; display: block; }

/* ── Badge & meta ── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    margin-bottom: 4px;
}
.meta { color: #64748B; font-size: 11px; line-height: 1.7; margin: 0; }

/* ── Pagination ── */
.page-info { text-align: center; color: #64748B; font-size: 13px; padding: 8px 0; }

/* ── Section titles ── */
.section-title { font-size: 1.05rem; font-weight: 700; color: #1E293B; margin-bottom: 10px; }

/* ── Insight cards ── */
.insight {
    background: white;
    border-left: 4px solid #5DADE2;
    border-radius: 0 8px 8px 0;
    padding: 10px 14px;
    margin-bottom: 8px;
    font-size: 13px;
    color: #334155;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

/* ── Class list (about) ── */
.cls-row {
    border-radius: 0 8px 8px 0;
    padding: 8px 14px;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 10px;
}
</style>
""",
        unsafe_allow_html=True,
    )


# ─── Data helpers ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def load_data() -> pd.DataFrame:
    return pd.read_csv(CSV_URL)


def img_url(cls: str, fname: str) -> str:
    return f"{IMG_BASE}/{quote(cls, safe='')}/{quote(fname, safe='._-')}"


# ─── Build insights ───────────────────────────────────────────────────────────
def build_insights(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["Data kosong — tidak ada insight yang bisa ditampilkan."]

    dist = df["class_label"].value_counts()
    total = dist.sum()
    ratio = dist.max() / max(dist.min(), 1)

    insights: list[str] = [
        f"Imbalance ratio kelas terbesar vs terkecil: <b>{ratio:.1f}x</b> "
        f"({dist.idxmax()}: {dist.max():,} vs {dist.idxmin()}: {dist.min():,}).",
    ]

    under15 = dist[dist / total * 100 < 15].index.tolist()
    if under15:
        insights.append(
            f"Kelas dengan porsi &lt;15%: <b>{', '.join(under15)}</b> — prioritas augmentasi data."
        )

    med = df["file_size_kb"].median()
    grouped = df.groupby("class_label")["file_size_kb"].median()
    deviant = grouped[(((grouped - med).abs() / med) >= 0.2)].index.tolist()
    if deviant:
        insights.append(
            f"Deviasi ukuran file ≥20% dari median keseluruhan ({med:.1f} KB): <b>{', '.join(deviant)}</b>."
        )

    corr_val = df[["pixels", "file_size_kb"]].corr().iloc[0, 1]
    strength = "positif kuat" if corr_val > 0.7 else "positif sedang" if corr_val > 0.4 else "lemah"
    insights.append(f"Korelasi piksel–ukuran file: <b>{corr_val:.2f}</b> ({strength}).")

    return insights


# ─── PAGE: Gallery ────────────────────────────────────────────────────────────
def page_gallery(fdf: pd.DataFrame) -> None:
    st.markdown(
        """
<div class="hero">
  <div class="hero-title">🖼️ Galeri Gambar Sampah</div>
  <div class="hero-sub">Jelajahi koleksi 13.324 gambar sampah daur ulang dari berbagai kategori</div>
</div>""",
        unsafe_allow_html=True,
    )

    if fdf.empty:
        st.warning("Tidak ada data yang cocok dengan filter yang dipilih.")
        return

    # ── Class stat mini-cards ─────────────────────────────────────────────────
    classes = sorted(fdf["class_label"].unique())
    n = min(len(classes), 8)
    scols = st.columns(n)
    for i, cls in enumerate(classes[:n]):
        cnt = int((fdf["class_label"] == cls).sum())
        clr = CLASS_COLORS.get(cls, "#888")
        with scols[i]:
            st.markdown(
                f"""
<div class="stat-card" style="background:{clr}18; border:1px solid {clr}50">
  <div style="font-size:22px">{CLASS_EMOJI.get(cls,'📁')}</div>
  <div style="font-size:11px; font-weight:700; color:{clr}; margin:2px 0">{cls}</div>
  <div style="font-size:16px; font-weight:800; color:#1E293B">{cnt:,}</div>
</div>""",
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ── Pagination ────────────────────────────────────────────────────────────
    total = len(fdf)
    total_pages = max(1, (total + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)

    if "gpage" not in st.session_state:
        st.session_state.gpage = 0
    if st.session_state.gpage >= total_pages:
        st.session_state.gpage = 0

    col_p, col_i, col_n = st.columns([1, 5, 1])
    with col_p:
        if st.button("◀ Prev", use_container_width=True, disabled=st.session_state.gpage == 0):
            st.session_state.gpage -= 1
            st.rerun()
    with col_i:
        st.markdown(
            f"<div class='page-info'>"
            f"Halaman <b>{st.session_state.gpage + 1}</b> / {total_pages}"
            f" &nbsp;·&nbsp; <b>{total:,}</b> gambar ditemukan</div>",
            unsafe_allow_html=True,
        )
    with col_n:
        if st.button(
            "Next ▶",
            use_container_width=True,
            disabled=st.session_state.gpage >= total_pages - 1,
        ):
            st.session_state.gpage += 1
            st.rerun()

    # ── Image grid ────────────────────────────────────────────────────────────
    start = st.session_state.gpage * ITEMS_PER_PAGE
    page_df = fdf.iloc[start : start + ITEMS_PER_PAGE]

    for ri in range(0, len(page_df), COLS):
        cols = st.columns(COLS)
        for ci in range(COLS):
            idx = ri + ci
            if idx >= len(page_df):
                break
            row = page_df.iloc[idx]
            clr = CLASS_COLORS.get(row["class_label"], "#888")
            url = img_url(row["class_label"], row["file_name"])
            with cols[ci]:
                st.markdown(
                    f"""
<div class="img-card">
  <img src="{url}" loading="lazy" alt="{row['class_label']}">
  <div style="margin-top:6px">
    <span class="badge" style="background:{clr}25; color:{clr}; border:1px solid {clr}60">
      {CLASS_EMOJI.get(row['class_label'],'')} {row['class_label']}
    </span>
    <p class="meta">
      📁 {row['file_name']}<br>
      📐 {row['width']}×{row['height']} px &nbsp;·&nbsp; 💾 {row['file_size_kb']:.1f} KB
    </p>
  </div>
</div>""",
                    unsafe_allow_html=True,
                )


# ─── PAGE: Analytics ──────────────────────────────────────────────────────────
def page_analytics(df: pd.DataFrame, fdf: pd.DataFrame) -> None:
    st.markdown(
        """
<div class="hero">
  <div class="hero-title">📊 Analisis Dataset</div>
  <div class="hero-sub">Eksplorasi statistik, distribusi, dan korelasi dataset sampah daur ulang</div>
</div>""",
        unsafe_allow_html=True,
    )

    if fdf.empty:
        st.warning("Tidak ada data untuk dianalisis.")
        return

    # ── Key metrics ───────────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Gambar", f"{len(fdf):,}")
    m2.metric("Jumlah Kelas", fdf["class_label"].nunique())
    m3.metric("Rata-rata Ukuran", f"{fdf['file_size_kb'].mean():.1f} KB")
    m4.metric("Median Piksel", f"{int(fdf['pixels'].median()):,}")

    st.markdown("---")

    # ── Row 1: Distribution ───────────────────────────────────────────────────
    dist = fdf["class_label"].value_counts().reset_index()
    dist.columns = ["kategori", "jumlah"]
    dist["persen"] = (dist["jumlah"] / dist["jumlah"].sum() * 100).round(1)
    colors = [CLASS_COLORS.get(c, "#888") for c in dist["kategori"]]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">📊 Distribusi Kategori</div>', unsafe_allow_html=True)
        fig = px.bar(
            dist,
            x="kategori",
            y="jumlah",
            text=dist["persen"].map(lambda x: f"{x}%"),
            color="kategori",
            color_discrete_sequence=colors,
            labels={"kategori": "", "jumlah": "Jumlah Gambar"},
        )
        fig.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">🥧 Proporsi Kategori</div>', unsafe_allow_html=True)
        fig2 = px.pie(
            dist,
            values="jumlah",
            names="kategori",
            hole=0.45,
            color="kategori",
            color_discrete_sequence=colors,
        )
        fig2.update_layout(margin=dict(t=10, b=10, l=0, r=0))
        fig2.update_traces(textinfo="percent+label", textposition="inside")
        st.plotly_chart(fig2, use_container_width=True)

    # ── Row 2: File size ──────────────────────────────────────────────────────
    col3, col4 = st.columns(2)
    with col3:
        st.markdown('<div class="section-title">📊 Distribusi Ukuran File</div>', unsafe_allow_html=True)
        fig3 = px.histogram(
            fdf,
            x="file_size_kb",
            nbins=60,
            color_discrete_sequence=["#5DADE2"],
            labels={"file_size_kb": "Ukuran File (KB)"},
        )
        fig3.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-title">📦 Ukuran File per Kategori</div>', unsafe_allow_html=True)
        fig4 = px.box(
            fdf,
            x="class_label",
            y="file_size_kb",
            color="class_label",
            color_discrete_map=CLASS_COLORS,
            labels={"class_label": "", "file_size_kb": "Ukuran File (KB)"},
        )
        fig4.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        st.plotly_chart(fig4, use_container_width=True)

    # ── Row 3: Scatter + Heatmap ──────────────────────────────────────────────
    col5, col6 = st.columns(2)
    with col5:
        st.markdown('<div class="section-title">🔵 Piksel vs Ukuran File</div>', unsafe_allow_html=True)
        sample = fdf.sample(min(800, len(fdf)), random_state=42)
        fig5 = px.scatter(
            sample,
            x="pixels",
            y="file_size_kb",
            color="class_label",
            color_discrete_map=CLASS_COLORS,
            opacity=0.55,
            labels={
                "pixels": "Jumlah Piksel",
                "file_size_kb": "Ukuran File (KB)",
                "class_label": "Kelas",
            },
        )
        fig5.update_layout(
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis=dict(gridcolor="#F1F5F9"),
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        st.plotly_chart(fig5, use_container_width=True)

    with col6:
        st.markdown('<div class="section-title">🌡️ Heatmap Korelasi</div>', unsafe_allow_html=True)
        num_cols = ["width", "height", "aspect_ratio", "pixels", "file_size_kb"]
        corr = fdf[num_cols].corr().round(2)
        fig6 = go.Figure(
            go.Heatmap(
                z=corr.values,
                x=corr.columns.tolist(),
                y=corr.index.tolist(),
                colorscale="RdBu_r",
                zmid=0,
                zmin=-1,
                zmax=1,
                text=corr.values.round(2),
                texttemplate="%{text}",
                showscale=True,
            )
        )
        fig6.update_layout(margin=dict(t=10, b=10, l=0, r=0), height=330)
        st.plotly_chart(fig6, use_container_width=True)

    # ── Row 4: Aspect ratio distribution ─────────────────────────────────────
    st.markdown("---")
    col7, col8 = st.columns(2)
    with col7:
        st.markdown('<div class="section-title">📐 Distribusi Rasio Aspek per Kelas</div>', unsafe_allow_html=True)
        fig7 = px.violin(
            fdf,
            x="class_label",
            y="aspect_ratio",
            color="class_label",
            color_discrete_map=CLASS_COLORS,
            box=True,
            labels={"class_label": "", "aspect_ratio": "Rasio Aspek"},
        )
        fig7.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        st.plotly_chart(fig7, use_container_width=True)

    with col8:
        st.markdown('<div class="section-title">🎨 Distribusi Mode Warna</div>', unsafe_allow_html=True)
        mode_dist = fdf["color_mode"].value_counts().reset_index()
        mode_dist.columns = ["mode", "jumlah"]
        fig8 = px.bar(
            mode_dist,
            x="mode",
            y="jumlah",
            color="mode",
            color_discrete_sequence=["#5DADE2", "#F4A261", "#96CEB4"],
            labels={"mode": "Mode Warna", "jumlah": "Jumlah"},
            text="jumlah",
        )
        fig8.update_layout(
            showlegend=False,
            margin=dict(t=10, b=10, l=0, r=0),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#F1F5F9"),
        )
        fig8.update_traces(textposition="outside")
        st.plotly_chart(fig8, use_container_width=True)

    # ── Insights ──────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-title">💡 Insights Otomatis</div>', unsafe_allow_html=True)
    for ins in build_insights(fdf):
        st.markdown(f'<div class="insight">💡 {ins}</div>', unsafe_allow_html=True)

    # ── Descriptive stats table ───────────────────────────────────────────────
    with st.expander("📋 Lihat Tabel Statistik Deskriptif"):
        st.dataframe(
            fdf[["width", "height", "aspect_ratio", "pixels", "file_size_kb"]].describe().T,
            use_container_width=True,
        )


# ─── PAGE: About ──────────────────────────────────────────────────────────────
def page_about() -> None:
    st.markdown(
        """
<div class="hero">
  <div class="hero-title">ℹ️ Tentang Proyek</div>
  <div class="hero-sub">Dataset dan proyek klasifikasi sampah daur ulang — DBSDicoding 2026 · UNTIRTA</div>
</div>""",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("📌 Deskripsi Proyek")
        st.markdown(
            """
Proyek ini merupakan hasil **data wrangling** dataset gambar sampah daur ulang yang bersumber dari Kaggle,
dikembangkan oleh mahasiswa **Universitas Sultan Ageng Tirtayasa (UNTIRTA)** — DBSDicoding 2026.

**Tahapan yang dilakukan:**

1. 📥 **Gathering** — pengumpulan dari dataset publik Kaggle
2. 🔍 **Assessing** — cek kualitas, duplikasi, struktur, kelengkapan
3. 🧹 **Cleaning** — standarisasi kolom, isi missing value, hapus duplikat
4. 📊 **EDA & Explanatory Analysis** — distribusi, korelasi, outlier
5. 🖥️ **Dashboard Interaktif** — Streamlit
"""
        )

        st.subheader("📊 Statistik Dataset")
        stats = pd.DataFrame(
            {
                "Atribut": ["Total Gambar", "Jumlah Kelas", "Format File", "Kolom Metadata", "Missing Values"],
                "Nilai": ["13.324", "8", ".jpg", "9", "0"],
            }
        )
        st.dataframe(stats, hide_index=True, use_container_width=True)

        st.subheader("🗂️ Kolom Metadata")
        cols_df = pd.DataFrame(
            {
                "Kolom": [
                    "class_label", "file_name", "file_ext",
                    "width", "height", "aspect_ratio",
                    "pixels", "file_size_kb", "color_mode",
                ],
                "Tipe": [
                    "object", "object", "object",
                    "int64", "int64", "float64",
                    "int64", "float64", "object",
                ],
                "Deskripsi": [
                    "Label kelas sampah (target klasifikasi)",
                    "Nama file gambar asli",
                    "Ekstensi file (.jpg)",
                    "Lebar gambar (px)",
                    "Tinggi gambar (px)",
                    "Rasio width/height",
                    "Total piksel (width × height)",
                    "Ukuran file dalam KB",
                    "Mode warna gambar (RGB/P/L)",
                ],
            }
        )
        st.dataframe(cols_df, hide_index=True, use_container_width=True)

    with col2:
        st.subheader("🏷️ Kategori Sampah")
        for cls, clr in CLASS_COLORS.items():
            emoji = CLASS_EMOJI.get(cls, "")
            st.markdown(
                f"""
<div class="cls-row" style="background:{clr}15; border-left:4px solid {clr}">
  <span style="font-size:20px">{emoji}</span>
  <span style="font-weight:600; color:{clr}">{cls}</span>
</div>""",
                unsafe_allow_html=True,
            )

        st.subheader("🔗 Sumber")
        st.markdown(
            """
- 📦 **Repository**: [DBSDicoding2026-UNTIRTA/Wranglingling](https://github.com/DBSDicoding2026-UNTIRTA/Wranglingling)
- 📓 **Notebook**: `Analisis Data Tahap 1.ipynb`
- 📄 **Metadata**: `clean_sampah_metadata_updated.csv`
- 🖼️ **Dataset**: Kaggle — Recyclable Waste Images
"""
        )

        st.subheader("🚀 Cara Deploy")
        st.markdown(
            """
1. Push `app.py` + `requirements.txt` ke GitHub
2. Buka [share.streamlit.io](https://share.streamlit.io)
3. Sign in dengan GitHub → **New app**
4. Pilih repo, branch `main`, file `app.py`
5. **Deploy!** 🎉
"""
        )


# ─── Main ─────────────────────────────────────────────────────────────────────
def main() -> None:
    inject_css()

    with st.spinner("⏳ Memuat dataset dari GitHub..."):
        df = load_data()

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("## ♻️ Sampah Explorer")
        st.markdown(
            "<div style='color:#475569; font-size:12px; margin:-6px 0 16px'>DBSDicoding 2026 · UNTIRTA</div>",
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigasi",
            ["🖼️ Gallery", "📊 Analytics", "ℹ️ About"],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("**🔍 Filters**")

        all_classes = sorted(df["class_label"].unique())
        selected_classes = st.multiselect(
            "Kategori",
            options=all_classes,
            default=all_classes,
            format_func=lambda x: f"{CLASS_EMOJI.get(x, '')} {x}",
        )

        search = st.text_input("Cari nama file", placeholder="Contoh: R_3850.jpg")

        sz_min = float(df["file_size_kb"].min())
        sz_max = float(df["file_size_kb"].max())
        size_range = st.slider("Ukuran File (KB)", sz_min, sz_max, (sz_min, sz_max), step=0.5)

        px_min = int(df["pixels"].min())
        px_max = int(df["pixels"].max())
        px_range = st.slider("Jumlah Piksel", px_min, px_max, (px_min, px_max))

        all_modes = sorted(df["color_mode"].unique())
        sel_modes = st.multiselect("Mode Warna", all_modes, default=all_modes)

        sort_by = st.selectbox(
            "Urutkan berdasarkan",
            ["class_label", "file_size_kb", "pixels", "aspect_ratio"],
            format_func=lambda x: {
                "class_label":  "Kategori",
                "file_size_kb": "Ukuran File",
                "pixels":       "Jumlah Piksel",
                "aspect_ratio": "Rasio Aspek",
            }[x],
        )
        sort_asc = st.checkbox("Ascending", value=True)

        st.divider()
        if st.button("🔄 Reset Filter", use_container_width=True):
            st.session_state.gpage = 0
            st.rerun()

        st.markdown(
            "<div style='color:#475569; font-size:11px; margin-top:8px; text-align:center'>"
            "Data loaded from GitHub · 13,324 images</div>",
            unsafe_allow_html=True,
        )

    # ── Apply filters ─────────────────────────────────────────────────────────
    fdf = df.copy()

    if selected_classes:
        fdf = fdf[fdf["class_label"].isin(selected_classes)]
    else:
        fdf = fdf.iloc[0:0]

    if search.strip():
        fdf = fdf[fdf["file_name"].str.contains(search.strip(), case=False, na=False)]

    fdf = fdf[
        fdf["file_size_kb"].between(*size_range)
        & fdf["pixels"].between(*px_range)
    ]

    if sel_modes:
        fdf = fdf[fdf["color_mode"].isin(sel_modes)]

    fdf = fdf.sort_values(sort_by, ascending=sort_asc).reset_index(drop=True)

    # ── Route ─────────────────────────────────────────────────────────────────
    if "Gallery" in page:
        page_gallery(fdf)
    elif "Analytics" in page:
        page_analytics(df, fdf)
    else:
        page_about()


if __name__ == "__main__":
    main()
