import hashlib

import psycopg2
import streamlit as st

import menu

# ---------------------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------------------
st.set_page_config(
    page_title="KasirPro — Point of Sale Modern",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# FUNGSI KONEKSI SUPABASE POSTGRESQL
# ---------------------------------------------------------
def get_db_connection():
    try:
        if "DATABASE_URL" in st.secrets:
            return psycopg2.connect(st.secrets["DATABASE_URL"])
        return psycopg2.connect(
            host=st.secrets.get("DB_HOST"),
            dbname=st.secrets.get("DB_NAME", "postgres"),
            user=st.secrets.get("DB_USER", "postgres"),
            password=st.secrets.get("DB_PASSWORD"),
            port=st.secrets.get("DB_PORT", 5432),
            sslmode="require",
        )
    except Exception as exc:
        st.error(f"Gagal terhubung ke database Supabase: {exc}")
        st.info("Pastikan DATABASE_URL atau konfigurasi DB_* tersedia di Streamlit Secrets.")
        return None


# ---------------------------------------------------------
# FUNGSI KEAMANAN (HASH PASSWORD)
# ---------------------------------------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ---------------------------------------------------------
# TEMA AESTETIK MODERN + ANIMASI TERANG & GELAP
# ---------------------------------------------------------
def inject_custom_css():
    dark_mode = st.session_state.get("dark_mode", False)
    if dark_mode:
        palette = """
            --bg-main: #070b14;
            --bg-grad: radial-gradient(circle at 12% 18%, rgba(99, 102, 241, 0.25) 0%, transparent 42%),
                       radial-gradient(circle at 88% 22%, rgba(236, 72, 153, 0.20) 0%, transparent 40%),
                       radial-gradient(circle at 50% 88%, rgba(6, 182, 212, 0.18) 0%, transparent 45%),
                       linear-gradient(135deg, #070b14 0%, #0f172a 55%, #1e1b4b 100%);
            --surface: rgba(17, 24, 39, 0.68);
            --surface-strong: rgba(24, 33, 54, 0.88);
            --sidebar-bg: linear-gradient(180deg, rgba(9, 13, 24, 0.96) 0%, rgba(23, 21, 59, 0.96) 100%);
            --ink: #f8fafc;
            --muted: #94a3b8;
            --line: rgba(255, 255, 255, 0.14);
            --input-bg: rgba(15, 23, 42, 0.78);
            --shadow: 0 18px 45px rgba(0, 0, 0, 0.45);
            --tab-bg: rgba(15, 23, 42, 0.65);
        """
    else:
        palette = """
            --bg-main: #f4f7ff;
            --bg-grad: radial-gradient(circle at 10% 15%, rgba(99, 102, 241, 0.16) 0%, transparent 42%),
                       radial-gradient(circle at 90% 20%, rgba(236, 72, 153, 0.14) 0%, transparent 40%),
                       radial-gradient(circle at 50% 90%, rgba(14, 165, 233, 0.15) 0%, transparent 45%),
                       linear-gradient(135deg, #f8faff 0%, #eef2ff 52%, #f0fdfa 100%);
            --surface: rgba(255, 255, 255, 0.78);
            --surface-strong: rgba(255, 255, 255, 0.94);
            --sidebar-bg: linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(238, 242, 255, 0.95) 100%);
            --ink: #0f172a;
            --muted: #64748b;
            --line: rgba(99, 102, 241, 0.16);
            --input-bg: rgba(255, 255, 255, 0.92);
            --shadow: 0 18px 45px rgba(79, 70, 229, 0.10);
            --tab-bg: rgba(226, 232, 240, 0.65);
        """

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        :root {{ {palette} }}

        /* Animasi Global */
        @keyframes fadeSlideUp {{
            0% {{ opacity: 0; transform: translateY(18px) scale(0.985); }}
            100% {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        @keyframes gradientShift {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}
        @keyframes themeMorph {{
            0% {{ transform: scale(0.85) rotate(-18deg); opacity: 0.4; }}
            60% {{ transform: scale(1.15) rotate(8deg); opacity: 1; }}
            100% {{ transform: scale(1) rotate(0deg); opacity: 1; }}
        }}
        @keyframes floatIcon {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-6px); }}
        }}

        .stApp {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            background: var(--bg-grad) !important;
            background-attachment: fixed !important;
            color: var(--ink) !important;
            transition: background 0.65s cubic-bezier(0.22, 1, 0.36, 1), color 0.45s ease !important;
        }}

        #MainMenu {{ visibility: hidden; }}
        footer {{ visibility: hidden; }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}
        [data-testid="stSidebar"] {{
            background: var(--sidebar-bg) !important;
            border-right: 1px solid var(--line) !important;
            backdrop-filter: blur(20px) !important;
            transition: background 0.6s ease, border-color 0.4s ease !important;
        }}

        /* Container Glassmorphism */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--surface) !important;
            backdrop-filter: blur(20px) !important;
            -webkit-backdrop-filter: blur(20px) !important;
            border: 1px solid var(--line) !important;
            border-radius: 22px !important;
            box-shadow: var(--shadow) !important;
            padding: 18px 20px !important;
            animation: fadeSlideUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
            transition: all 0.4s cubic-bezier(0.22, 1, 0.36, 1) !important;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: rgba(129, 140, 248, 0.45) !important;
        }}

        /* Hero Login Berwarna & Penuh Animasi */
        .login-hero {{
            position: relative;
            overflow: hidden;
            background: linear-gradient(125deg, #4f46e5, #7c3aed, #ec4899, #06b6d4);
            background-size: 260% 260%;
            animation: gradientShift 9s ease infinite, fadeSlideUp 0.6s ease both;
            color: #ffffff;
            border-radius: 24px;
            padding: 28px 28px 26px;
            margin-bottom: 18px;
            box-shadow: 0 20px 45px rgba(99, 102, 241, 0.32);
        }}
        .login-hero::after {{
            content: "";
            position: absolute;
            top: -50%;
            left: -70%;
            width: 60%;
            height: 200%;
            background: linear-gradient(115deg, transparent 20%, rgba(255,255,255,0.22) 50%, transparent 80%);
            transform: rotate(20deg);
            transition: left 0.8s ease;
            pointer-events: none;
        }}
        .login-hero:hover::after {{
            left: 130%;
        }}
        .login-hero-icon {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 54px;
            height: 54px;
            border-radius: 16px;
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(10px);
            font-size: 28px;
            margin-bottom: 12px;
            animation: floatIcon 3.2s ease-in-out infinite;
        }}
        .login-hero h2 {{
            color: #ffffff !important;
            font-size: 28px;
            font-weight: 800;
            margin: 0 0 6px;
            letter-spacing: -0.03em;
        }}
        .login-hero p {{
            color: rgba(255, 255, 255, 0.9) !important;
            margin: 0;
            font-size: 14px;
        }}

        /* Input & Tabs */
        .stTextInput input, .stNumberInput input, [data-baseweb="select"] > div {{
            border-radius: 12px !important;
            background: var(--input-bg) !important;
            color: var(--ink) !important;
            border: 1px solid var(--line) !important;
            transition: all 0.25s ease !important;
        }}
        .stTextInput input:focus, .stNumberInput input:focus {{
            border-color: #8b5cf6 !important;
            box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.25) !important;
        }}
        label, p, [data-testid="stMarkdownContainer"] {{
            color: var(--ink);
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background: var(--tab-bg) !important;
            padding: 6px;
            border-radius: 14px;
            border: 1px solid var(--line);
            backdrop-filter: blur(12px);
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 10px;
            color: var(--muted) !important;
            font-weight: 600;
            flex: 1;
            justify-content: center;
            transition: all 0.25s ease !important;
        }}
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(135deg, #6366f1, #ec4899) !important;
            color: #ffffff !important;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35);
        }}

        /* Tombol Glossy */
        .stButton > button {{
            border-radius: 12px !important;
            min-height: 44px;
            font-weight: 700 !important;
            border: 1px solid var(--line) !important;
            background: var(--surface-strong) !important;
            color: var(--ink) !important;
            transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1) !important;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            border-color: #818cf8 !important;
            box-shadow: 0 8px 22px rgba(99, 102, 241, 0.25) !important;
        }}
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%) !important;
            background-size: 200% 200% !important;
            border: none !important;
            color: #ffffff !important;
            box-shadow: 0 8px 24px rgba(139, 92, 246, 0.4) !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background-position: right center !important;
            box-shadow: 0 12px 30px rgba(236, 72, 153, 0.45) !important;
            transform: translateY(-2px) scale(1.01);
        }}

        /* Theme Badge Animasi */
        .theme-pill {{
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 12px;
            border-radius: 12px;
            background: var(--surface);
            border: 1px solid var(--line);
            font-size: 12px;
            font-weight: 600;
            color: var(--muted);
            margin-bottom: 8px;
            animation: fadeSlideUp 0.4s ease both;
        }}
        .theme-icon-anim {{
            display: inline-block;
            font-size: 16px;
            animation: themeMorph 0.55s cubic-bezier(0.22, 1, 0.36, 1);
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{ animation-duration: .01ms !important; transition-duration: .01ms !important; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# INISIALISASI SESSION STATE
# ---------------------------------------------------------
for key, default in (
    ("logged_in", False),
    ("user_id", None),
    ("nama", None),
    ("username", None),
    ("dark_mode", True),
    ("active_page", "Dashboard"),
    ("last_confirmed_order", None),
    ("history_print_order", None),
    ("auto_print_order", False),
):
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    dark_mode = st.session_state["dark_mode"]
    mode_icon = "🌙" if dark_mode else "☀️"
    mode_label = "Mode Gelap Aurora Aktif" if dark_mode else "Mode Terang Pearl Aktif"
    st.markdown(
        f'<div class="theme-pill"><span class="theme-icon-anim">{mode_icon}</span><span>{mode_label}</span></div>',
        unsafe_allow_html=True,
    )
    toggle_text = "☀️ Ganti ke Mode Terang" if dark_mode else "🌙 Ganti ke Mode Gelap"
    if st.button(toggle_text, key="theme_toggle", use_container_width=True):
        st.session_state["dark_mode"] = not dark_mode
        st.rerun()

inject_custom_css()

# ---------------------------------------------------------
# ALUR NAVIGASI UTAMA
# ---------------------------------------------------------
if st.session_state["logged_in"]:
    menu.render_app(get_db_connection)
else:
    _, center, _ = st.columns([1, 1.2, 1])
    with center:
        st.markdown(
            """
            <div class="login-hero">
                <div class="login-hero-icon">🛍️</div>
                <h2>KasirPro Cloud</h2>
                <p>Point of Sale modern penuh warna, cepat, dan terhubung langsung ke Supabase.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(["🔐 Masuk Akun", "✨ Buat Akun Baru"])

        with tab_login:
            with st.container(border=True):
                st.markdown("### Selamat datang kembali")
                st.caption("Masuk untuk mengakses dashboard kasir dan katalog produk.")
                login_username = st.text_input("Username", key="login_username_input", placeholder="Username Anda")
                login_password = st.text_input("Password", type="password", key="login_pass_input", placeholder="Password Anda")
                if st.button("🚀 Masuk ke KasirPro", key="btn_login_submit", type="primary", use_container_width=True):
                    if not login_username or not login_password:
                        st.warning("Mohon isi username dan password.")
                    else:
                        conn = get_db_connection()
                        if conn:
                            try:
                                with conn.cursor() as cursor:
                                    cursor.execute(
                                        "SELECT id, nama, username FROM users WHERE username = %s AND password = %s",
                                        (login_username.strip(), hash_password(login_password)),
                                    )
                                    user_data = cursor.fetchone()
                                if user_data:
                                    st.session_state.update({
                                        "logged_in": True,
                                        "user_id": user_data[0],
                                        "nama": user_data[1],
                                        "username": user_data[2],
                                    })
                                    st.rerun()
                                else:
                                    st.error("Username atau password salah. Silakan coba lagi.")
                            except Exception as exc:
                                st.error(f"Terjadi kesalahan saat verifikasi login: {exc}")
                            finally:
                                conn.close()

        with tab_register:
            with st.container(border=True):
                st.markdown("### Daftarkan kasir baru")
                st.caption("Buat akun kasir dalam hitungan detik.")
                reg_nama = st.text_input("Nama lengkap", key="reg_nama_input", placeholder="Nama Anda")
                reg_username = st.text_input("Username", key="reg_username_input", placeholder="Buat username")
                reg_password = st.text_input("Password", type="password", key="reg_pass_input", placeholder="Buat password")
                if st.button("✨ Buat Akun Kasir", key="btn_register_submit", type="primary", use_container_width=True):
                    if not reg_nama or not reg_username or not reg_password:
                        st.warning("Semua kolom wajib diisi.")
                    else:
                        conn = get_db_connection()
                        if conn:
                            try:
                                with conn.cursor() as cursor:
                                    cursor.execute("SELECT id FROM users WHERE username = %s", (reg_username.strip(),))
                                    if cursor.fetchone():
                                        st.error(f"Username '{reg_username.strip()}' sudah terdaftar.")
                                    else:
                                        cursor.execute(
                                            "INSERT INTO users (nama, username, password) VALUES (%s, %s, %s)",
                                            (reg_nama.strip(), reg_username.strip(), hash_password(reg_password)),
                                        )
                                        conn.commit()
                                        st.success("Akun berhasil dibuat! Silakan masuk melalui tab Masuk Akun.")
                            except Exception as exc:
                                conn.rollback()
                                st.error(f"Gagal melakukan pendaftaran: {exc}")
                            finally:
                                conn.close()
