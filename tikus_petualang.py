import random

import streamlit as st

# ---------------------------------------------------------------
# 🐭 TIKUS PETUALANG: Misi Makan Kepala (versi kartun, tanpa darah 😋)
# Jalankan: streamlit run tikus_petualang.py
# ---------------------------------------------------------------

st.set_page_config(page_title="Tikus Petualang", page_icon="🐭", layout="centered")

st.markdown(
    """
    <style>
    .stApp {background: radial-gradient(circle at top, #2b1d0e 0%, #120d07 75%);}
    h1, h2, h3, p, label, span, div, li {color: #fff3d6;}
    .map {display:grid; gap:4px; max-width:470px; margin:10px auto;}
    .cell {aspect-ratio:1; display:flex; align-items:center; justify-content:center;
           font-size:clamp(1.3rem,6vw,2.1rem); background:#3d2812;
           border:1px solid #6b4423; border-radius:10px;}
    .hud {display:flex; justify-content:space-around; text-align:center;
          background:#00000066; border:1px solid #a8743a; border-radius:14px;
          padding:8px; margin-bottom:6px; font-size:1.05rem;}
    .hud b {color:#ffd166;}
    .stButton > button {height:3.4rem; font-size:1.6rem; border-radius:16px;
          background:linear-gradient(180deg,#6b4423,#3d2812); border:2px solid #a8743a;}
    .stButton > button:hover {border-color:#ffd166;}
    .story {background:#00000066; border-left:5px solid #ffd166; padding:12px 16px;
            border-radius:10px; font-size:1.05rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------ DATA ---------------------------
VICTIMS = [
    ("👨‍🍳", "Koki Bakso"), ("👮", "Pak Polisi"), ("🤡", "Badut Ulang Tahun"),
    ("🧔", "Pak Jenggot"), ("👴", "Kakek Warung"), ("👩‍🎤", "Penyanyi Dangdut"),
    ("🧑‍🌾", "Pak Tani"), ("👷", "Mandor Proyek"), ("🧙", "Dukun Sakti"),
]

LEVELS = [
    dict(name="Pasar Pagi", size=6, target=4, steps=26, cats=1, traps=3, cheese=2,
         story="Perut Si Tikus keroncongan. Di Pasar Pagi, para manusia lengah. "
               "Misimu: **gasak 4 kepala** sebelum langkahmu habis!"),
    dict(name="Kampung Bakso", size=7, target=6, steps=32, cats=2, traps=5, cheese=3,
         story="Bau bakso bikin kepala-kepala makin menggoda. Tapi kucing penjaga kampung "
               "mulai berkeliaran. Misimu: **makan 6 kepala**."),
    dict(name="Istana Raja Manusia", size=8, target=8, steps=38, cats=3, traps=7, cheese=3,
         boss=True,
         story="Ini dia markas besar! Perangkap di mana-mana, kucing istana siaga. "
               "Makan **8 kepala** termasuk **🤴 Raja Manusia** untuk jadi Raja Tikus!"),
]

DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


# ------------------------------ STATE --------------------------
def init():
    d = {"phase": "menu", "lvl": 0, "score": 0, "hp": 3, "steps": 0, "eaten": 0,
         "pos": (0, 0), "heads": {}, "cats": [], "traps": set(), "cheese": set(),
         "log": [], "high": 0}
    for k, v in d.items():
        st.session_state.setdefault(k, v)


def free_cells(n, taken):
    cells = [(x, y) for x in range(n) for y in range(n) if (x, y) not in taken]
    random.shuffle(cells)
    return cells


def load_level(i):
    s = st.session_state
    cfg = LEVELS[i]
    n = cfg["size"]
    s.lvl, s.steps, s.eaten, s.pos = i, cfg["steps"], 0, (0, 0)
    taken = {(0, 0), (1, 0), (0, 1)}  # area start dibiarkan aman
    cells = free_cells(n, taken)
    pick = lambda k: [cells.pop() for _ in range(k)]

    heads = {}
    for p in pick(cfg["target"] + 2):  # 2 kepala ekstra buat bonus
        e, nm = random.choice(VICTIMS)
        heads[p] = (e, nm, 100)
    if cfg.get("boss"):
        p = next(iter(heads))
        heads[p] = ("🤴", "Raja Manusia", 400)
    s.heads = heads
    s.cats = pick(cfg["cats"])
    s.traps = set(pick(cfg["traps"]))
    s.cheese = set(pick(cfg["cheese"]))
    s.log = [f"📍 Tiba di **{cfg['name']}**. Gas!"]
    s.phase = "intro"


def new_game():
    st.session_state.score = 0
    st.session_state.hp = 3
    load_level(0)


# ----------------------------- LOGIC ---------------------------
def cat_hit(cat_idx, n):
    s = st.session_state
    s.hp -= 1
    s.log.append("😾 Dicakar kucing! -1 ❤️")
    far = [c for c in free_cells(n, set()) if abs(c[0]-s.pos[0]) + abs(c[1]-s.pos[1]) >= 4]
    s.cats[cat_idx] = far[0] if far else (n - 1, n - 1)


def move(d):
    s = st.session_state
    cfg = LEVELS[s.lvl]
    n = cfg["size"]
    dx, dy = DIRS[d]
    x, y = s.pos[0] + dx, s.pos[1] + dy
    if not (0 <= x < n and 0 <= y < n):
        return
    s.pos = (x, y)
    s.steps -= 1
    s.log = []

    if s.pos in s.heads:
        e, nm, pts = s.heads.pop(s.pos)
        s.eaten += 1
        s.score += pts
        s.log.append(f"😋 NYAM! Kepala **{nm}** {e} habis dilahap! +{pts}")
    if s.pos in s.cheese:
        s.cheese.discard(s.pos)
        s.steps += 6
        s.log.append("🧀 Keju! Tenaga nambah, +6 langkah")
    if s.pos in s.traps:
        s.traps.discard(s.pos)
        s.hp -= 1
        s.log.append("🪤 KLEK! Kena perangkap, -1 ❤️")
    if s.pos in s.cats:
        cat_hit(s.cats.index(s.pos), n)

    # menang level?
    if s.eaten >= cfg["target"]:
        bonus = max(0, s.steps) * 5
        s.score += bonus
        s.log.append(f"🏆 Misi selesai! Bonus sisa langkah +{bonus}")
        s.phase = "end" if s.lvl == len(LEVELS) - 1 else "levelwin"
        s.high = max(s.high, s.score)
        return

    # kucing gerak (mengejar dengan 60% peluang)
    for i, (cx, cy) in enumerate(s.cats):
        if random.random() < 0.6:
            ddx, ddy = s.pos[0] - cx, s.pos[1] - cy
            if abs(ddx) >= abs(ddy):
                cx += (ddx > 0) - (ddx < 0)
            else:
                cy += (ddy > 0) - (ddy < 0)
        else:
            rx, ry = random.choice(list(DIRS.values()))
            cx, cy = min(max(cx + rx, 0), n - 1), min(max(cy + ry, 0), n - 1)
        s.cats[i] = (cx, cy)
        if s.cats[i] == s.pos:
            cat_hit(i, n)

    if s.hp <= 0 or s.steps <= 0:
        s.phase = "lose"
        s.high = max(s.high, s.score)
        s.log.append("💀 Si Tikus tumbang..." if s.hp <= 0 else "😮‍💨 Kehabisan tenaga...")


# ------------------------------ VIEW ---------------------------
def render_map():
    s = st.session_state
    n = LEVELS[s.lvl]["size"]
    cells = []
    for y in range(n):
        for x in range(n):
            p = (x, y)
            if p == s.pos:
                c = "🐭"
            elif p in s.cats:
                c = "🐱"
            elif p in s.heads:
                c = s.heads[p][0]
            elif p in s.traps:
                c = "🪤"
            elif p in s.cheese:
                c = "🧀"
            else:
                c = ""
            cells.append(f"<div class='cell'>{c}</div>")
    st.markdown(
        f"<div class='map' style='grid-template-columns:repeat({n},1fr)'>{''.join(cells)}</div>",
        unsafe_allow_html=True,
    )


def hud():
    s = st.session_state
    cfg = LEVELS[s.lvl]
    st.markdown(
        f"""<div class='hud'>
        <div>🎯<br><b>{s.eaten}/{cfg['target']}</b></div>
        <div>❤️<br><b>{s.hp}</b></div>
        <div>👣<br><b>{s.steps}</b></div>
        <div>⭐<br><b>{s.score}</b></div></div>""",
        unsafe_allow_html=True,
    )


def dpad():
    _, c, _ = st.columns([1, 1, 1])
    c.button("⬆️", key="u", on_click=move, args=("up",), use_container_width=True)
    l, d, r = st.columns(3)
    l.button("⬅️", key="l", on_click=move, args=("left",), use_container_width=True)
    d.button("⬇️", key="d", on_click=move, args=("down",), use_container_width=True)
    r.button("➡️", key="r", on_click=move, args=("right",), use_container_width=True)


# ------------------------------ APP ----------------------------
init()
s = st.session_state
st.title("🐭 Tikus Petualang")

if s.phase == "menu":
    st.markdown(
        "<div class='story'>Kamu adalah <b>Si Tikus Mutan</b> yang kelaparan. "
        "Jelajahi 3 wilayah, <b>makan kepala para manusia</b> (versi kartun, aman 😄), "
        "kumpulkan 🧀 untuk tambah langkah, hindari 🪤 perangkap dan 🐱 kucing!</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    st.metric("🏆 Skor tertinggi", s.high)
    st.button("🔨 MULAI PETUALANGAN", on_click=new_game, type="primary", use_container_width=True)

elif s.phase == "intro":
    cfg = LEVELS[s.lvl]
    st.subheader(f"Misi {s.lvl + 1}: {cfg['name']}")
    st.markdown(f"<div class='story'>{cfg['story']}</div>", unsafe_allow_html=True)
    st.write("")
    st.button("▶️ Berangkat!", on_click=lambda: st.session_state.update(phase="play"),
              type="primary", use_container_width=True)

elif s.phase == "play":
    st.subheader(f"Misi {s.lvl + 1}: {LEVELS[s.lvl]['name']}")
    hud()
    render_map()
    for line in s.log:
        st.markdown(f"- {line}")
    dpad()
    st.caption("🐭 kamu  |  👨‍🍳🤡👮 kepala target  |  🧀 +6 langkah  |  🪤 -1 HP  |  🐱 -1 HP")

elif s.phase == "levelwin":
    st.balloons()
    st.success(f"Misi {s.lvl + 1} beres! Skor: {s.score}")
    for line in s.log:
        st.markdown(f"- {line}")
    st.button("➡️ Wilayah berikutnya", on_click=lambda: load_level(st.session_state.lvl + 1),
              type="primary", use_container_width=True)

elif s.phase == "end":
    st.balloons()
    st.success(f"👑 KAMU JADI RAJA TIKUS! Skor akhir: {s.score}")
    st.metric("🏆 Skor tertinggi", s.high)
    st.button("🔁 Main dari awal", on_click=new_game, type="primary", use_container_width=True)

elif s.phase == "lose":
    st.error(f"Misi gagal di {LEVELS[s.lvl]['name']}. Skor: {s.score}")
    for line in s.log:
        st.markdown(f"- {line}")
    st.metric("🏆 Skor tertinggi", s.high)
    c1, c2 = st.columns(2)
    c1.button("🔄 Ulang misi ini", on_click=lambda: (st.session_state.update(hp=3), load_level(st.session_state.lvl)),
              use_container_width=True)
    c2.button("🏠 Menu", on_click=lambda: st.session_state.update(phase="menu"), use_container_width=True)
