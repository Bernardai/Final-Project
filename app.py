import random

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(page_title="GraphLab", page_icon="🔷", layout="wide")

BG = "#0B1220"
PANEL = "#111A2E"
BORDER = "#22304D"
TEXT = "#E6EDF7"
MUTED = "#8FA0BF"
CYAN = "#22D3EE"
VIOLET = "#8B5CF6"
CMAP = LinearSegmentedColormap.from_list("lab", [CYAN, VIOLET])

# ----------------------------------------------------------------------------
# STYLE
# ----------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    .stApp {{ background: {BG}; color: {TEXT}; }}
    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stSidebar"] {{
        background: {PANEL}; border-right: 1px solid {BORDER};
    }}
    .stApp p, .stApp label, .stApp span, .stApp li, .stApp h1, .stApp h2,
    .stApp h3, .stApp h4, [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {{ color: {TEXT}; }}

    .hero {{
        background: linear-gradient(120deg, {CYAN}22, {VIOLET}33);
        border: 1px solid {BORDER}; border-radius: 20px;
        padding: 1.6rem 2rem; margin-bottom: 1.4rem;
    }}
    .hero h1 {{ margin: 0; font-size: 2.1rem; letter-spacing: .5px; }}
    .hero p {{ margin: .4rem 0 0 0; color: {MUTED}; }}

    .brand {{ text-align: center; padding: .6rem 0 1rem 0; }}
    .brand .logo {{
        font-size: 2.2rem; background: linear-gradient(135deg,{CYAN},{VIOLET});
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-weight: 800;
    }}
    .brand .sub {{ color: {MUTED}; font-size: .85rem; }}

    .card {{
        background: {PANEL}; border: 1px solid {BORDER};
        border-radius: 16px; padding: 1.1rem 1.3rem; margin-bottom: 1rem;
    }}
    .stat {{
        background: {PANEL}; border: 1px solid {BORDER}; border-radius: 16px;
        padding: .9rem 1.1rem;
    }}
    .stat .label {{ color: {MUTED}; font-size: .8rem; text-transform: uppercase;
        letter-spacing: 1px; }}
    .stat .value {{ font-size: 1.8rem; font-weight: 800;
        background: linear-gradient(135deg,{CYAN},{VIOLET});
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}

    .stButton > button, .stDownloadButton > button {{
        background: linear-gradient(135deg, {CYAN}, {VIOLET});
        color: #0B1220; font-weight: 700; border: none;
        border-radius: 12px; padding: .65rem 1rem; width: 100%;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        filter: brightness(1.1); color: #0B1220;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px; background: {PANEL}; padding: 6px; border-radius: 14px;
        border: 1px solid {BORDER};
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 10px; padding: 8px 18px; color: {MUTED};
    }}
    .stTabs [aria-selected="true"] {{
        background: {BORDER}; color: {TEXT};
    }}
    .stTabs [data-baseweb="tab-highlight"] {{ display: none; }}
    .stTabs [data-baseweb="tab-border"] {{ display: none; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# DATA
# ----------------------------------------------------------------------------
# Kosong dulu. Isi nanti dengan format: ("Nama", "NIM"),
TEAM = []

# Jarak antar kota (km) adalah perkiraan kasar, untuk demonstrasi.
JAVA_EDGES = [
    ("Serang", "Jakarta", 90), ("Jakarta", "Bandung", 150),
    ("Jakarta", "Cirebon", 250), ("Bandung", "Cirebon", 130),
    ("Bandung", "Tasikmalaya", 110), ("Tasikmalaya", "Yogyakarta", 250),
    ("Cirebon", "Semarang", 250), ("Semarang", "Yogyakarta", 120),
    ("Semarang", "Surakarta", 100), ("Yogyakarta", "Surakarta", 65),
    ("Surakarta", "Madiun", 100), ("Madiun", "Surabaya", 170),
    ("Surakarta", "Surabaya", 260), ("Surabaya", "Malang", 90),
    ("Madiun", "Malang", 180), ("Surabaya", "Banyuwangi", 290),
    ("Malang", "Banyuwangi", 300),
]
JAVA_POS = {
    "Serang": (106.15, -6.12), "Jakarta": (106.85, -6.2),
    "Bandung": (107.6, -6.9), "Cirebon": (108.55, -6.73),
    "Tasikmalaya": (108.2, -7.33), "Semarang": (110.42, -6.97),
    "Yogyakarta": (110.37, -7.8), "Surakarta": (110.82, -7.57),
    "Madiun": (111.52, -7.63), "Surabaya": (112.75, -7.25),
    "Malang": (112.63, -7.98), "Banyuwangi": (114.37, -8.22),
}

# ----------------------------------------------------------------------------
# SIDEBAR
# ----------------------------------------------------------------------------
PAGES = ["📊 Graph Matrix", "🗺️ Java Route Finder", "👥 Team Profiles"]

with st.sidebar:
    st.markdown(
        "<div class='brand'><div class='logo'>🔷 GraphLab</div>"
        "<div class='sub'>Discrete Mathematics Final Project</div></div>",
        unsafe_allow_html=True,
    )
    page = st.radio("Menu", PAGES, label_visibility="collapsed")
    if TEAM:
        st.divider()
        st.caption("DEVELOPMENT TEAM")
        for name, nim in TEAM:
            st.write(f"{name} · {nim}")


# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------
def hero(title: str, subtitle: str):
    st.markdown(
        f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )


def stat(label: str, value):
    return (f"<div class='stat'><div class='label'>{label}</div>"
            f"<div class='value'>{value}</div></div>")


def get_pos(G, kind):
    if kind == "Circular":
        return nx.circular_layout(G)
    if kind == "Shell":
        return nx.shell_layout(G)
    return nx.spring_layout(G, seed=42)


def draw_graph(G, pos, color_by_degree=True, highlight_edges=None, weights=False):
    fig, ax = plt.subplots(figsize=(7, 5))
    fig.patch.set_facecolor(PANEL)
    ax.set_facecolor(PANEL)

    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#3B4A6B", width=2)
    if highlight_edges:
        nx.draw_networkx_edges(G, pos, edgelist=highlight_edges, ax=ax,
                               edge_color=CYAN, width=4)
    if color_by_degree:
        degs = [G.degree(v) for v in G.nodes()]
        top = max(degs) if max(degs) > 0 else 1
        colors = [CMAP(d / top) for d in degs]
    else:
        colors = VIOLET
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colors, node_size=750,
                           edgecolors=BG, linewidths=2)
    nx.draw_networkx_labels(G, pos, ax=ax, font_color="#0B1220",
                            font_weight="bold", font_size=9)
    if weights:
        nx.draw_networkx_edge_labels(
            G, pos, ax=ax, edge_labels=nx.get_edge_attributes(G, "weight"),
            font_size=8, font_color=TEXT,
            bbox=dict(facecolor=PANEL, edgecolor="none", pad=0.5),
        )
    ax.axis("off")
    fig.tight_layout()
    return fig


# ----------------------------------------------------------------------------
# PAGE: GRAPH MATRIX
# ----------------------------------------------------------------------------
def page_graph():
    hero("Graph Matrix Application",
         "Visualisasi graf, derajat node, dan matriks ketetanggaan (adjacency matrix).")

    if "graph" not in st.session_state:
        st.session_state.graph = None

    cfg, view = st.columns([1, 2], gap="large")

    with cfg:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("⚙️ Konfigurasi")
        n = st.slider("Number of Nodes", 2, 15, 6)
        max_edges = n * (n - 1) // 2
        m = st.slider("Number of Edges", 1, max_edges, min(8, max_edges))
        layout = st.selectbox("Layout", ["Spring", "Circular", "Shell"])
        if st.button("🎲 Generate Random Graph"):
            st.session_state.graph = nx.gnm_random_graph(
                n, m, seed=random.randint(0, 10_000))
        st.markdown("</div>", unsafe_allow_html=True)

    G = st.session_state.graph

    with view:
        if G is None:
            st.markdown(
                "<div class='card'>👈 Atur jumlah node dan edge, lalu klik "
                "<b>Generate Random Graph</b> untuk memulai.</div>",
                unsafe_allow_html=True,
            )
            return

        # Statistik ringkas
        s1, s2, s3, s4 = st.columns(4)
        s1.markdown(stat("Nodes", G.number_of_nodes()), unsafe_allow_html=True)
        s2.markdown(stat("Edges", G.number_of_edges()), unsafe_allow_html=True)
        s3.markdown(stat("Density", f"{nx.density(G):.2f}"), unsafe_allow_html=True)
        s4.markdown(stat("Connected", "Yes" if nx.is_connected(G) else "No"),
                    unsafe_allow_html=True)
        st.write("")

        tab1, tab2, tab3 = st.tabs(["🕸️ Graph", "📈 Node Degrees", "🔢 Adjacency Matrix"])

        with tab1:
            pos = get_pos(G, layout)
            st.pyplot(draw_graph(G, pos))
            st.caption("Warna node menunjukkan derajat: cyan = rendah, violet = tinggi.")

        with tab2:
            df = pd.DataFrame({"Node": list(G.nodes()),
                               "Degree": [G.degree(v) for v in G.nodes()]})
            c1, c2 = st.columns(2)
            with c1:
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.write(f"**Sum of degrees:** {df['Degree'].sum()} "
                         f"= 2 × {G.number_of_edges()} edges (Handshaking Lemma)")
                st.write(f"**Max:** {df['Degree'].max()} · **Min:** {df['Degree'].min()}")
            with c2:
                st.bar_chart(df.set_index("Node"))

        with tab3:
            nodes = list(G.nodes())
            A = nx.to_numpy_array(G, nodelist=nodes, dtype=int)
            dfm = pd.DataFrame(A, index=nodes, columns=nodes)
            st.dataframe(dfm, use_container_width=True)
            st.caption("A[i][j] = 1 jika ada edge antara node i dan j, selain itu 0. "
                       "Matriks simetris untuk graf tak berarah.")
            st.download_button("⬇️ Download CSV", dfm.to_csv().encode(),
                               "adjacency_matrix.csv", "text/csv")


# ----------------------------------------------------------------------------
# PAGE: JAVA ROUTE FINDER
# ----------------------------------------------------------------------------
def page_route():
    hero("Java Route Finder",
         "Rute terpendek antar kota di Pulau Jawa dengan algoritma Dijkstra "
         "(jarak bersifat perkiraan).")

    G = nx.Graph()
    G.add_weighted_edges_from(JAVA_EDGES)
    cities = sorted(G.nodes())

    c1, c2, c3 = st.columns([2, 2, 1.2])
    src = c1.selectbox("Kota asal", cities, index=cities.index("Jakarta"))
    dst = c2.selectbox("Kota tujuan", cities, index=cities.index("Surabaya"))
    c3.write("")
    c3.write("")
    go = c3.button("🔍 Cari Rute")

    edges = None
    if go:
        if src == dst:
            st.warning("Kota asal dan tujuan sama.")
        else:
            path = nx.dijkstra_path(G, src, dst, weight="weight")
            dist = nx.dijkstra_path_length(G, src, dst, weight="weight")
            edges = list(zip(path[:-1], path[1:]))
            a, b = st.columns([3, 1])
            a.markdown(f"<div class='card'><b>Rute:</b> {' → '.join(path)}</div>",
                       unsafe_allow_html=True)
            b.markdown(stat("Total km", dist), unsafe_allow_html=True)

    st.pyplot(draw_graph(G, JAVA_POS, color_by_degree=False,
                         highlight_edges=edges, weights=True))


# ----------------------------------------------------------------------------
# PAGE: TEAM PROFILES
# ----------------------------------------------------------------------------
def page_team():
    hero("Team Profiles", "Anggota tim pengembang proyek ini.")
    if not TEAM:
        st.markdown("<div class='card'>Profil tim belum diisi.</div>",
                    unsafe_allow_html=True)
        return
    cols = st.columns(3)
    for i, (name, nim) in enumerate(TEAM):
        with cols[i % 3]:
            st.markdown(
                f"<div class='card'><h3>{name}</h3><p>NIM: {nim}</p>"
                f"<p style='color:{MUTED}'>President University</p></div>",
                unsafe_allow_html=True,
            )


# ----------------------------------------------------------------------------
# ROUTER
# ----------------------------------------------------------------------------
{"📊 Graph Matrix": page_graph,
 "🗺️ Java Route Finder": page_route,
 "👥 Team Profiles": page_team}[page]()
