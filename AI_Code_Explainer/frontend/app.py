import base64
import os
from html import escape

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
HERO_ILLUSTRATION_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "assets",
    "developer_tool_icons.svg",
)

st.set_page_config(
    page_title="AI Code Explainer",
    page_icon="</>",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(
    """
    <style>
    :root {
        --canvas: #171b24;
        --panel: #1f2430;
        --panel-raised: #272d39;
        --stroke: rgba(190, 196, 211, .14);
        --muted: #aeb5c2;
        --text: #edf0f5;
        --violet: #827892;
        --violet-bright: #b7acc9;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 72% -12%, rgba(133, 120, 161, .12), transparent 40%),
            radial-gradient(ellipse at 0% 40%, rgba(79, 92, 116, .08), transparent 38%),
            var(--canvas);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(23, 27, 36, .88); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #202530 0%, #1b202a 100%);
        border-right: 1px solid var(--stroke);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.25rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: .22rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 10px;
        padding: .18rem .55rem;
        transition: background .18s ease, border-color .18s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(148, 136, 172, .12);
        border-color: var(--stroke);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(100deg, rgba(131, 119, 153, .24), rgba(131, 119, 153, .09));
        border-color: rgba(183, 172, 201, .24);
    }
    .block-container { max-width: 1480px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: var(--text); letter-spacing: -.025em; }
    h1 { font-weight: 720; }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(36, 41, 53, .98), rgba(29, 34, 45, .98));
        border: 1px solid var(--stroke);
        border-radius: 16px;
        padding: 17px 19px;
        box-shadow: 0 14px 36px rgba(0, 0, 0, .13);
    }
    [data-testid="stMetricLabel"] { color: var(--muted); }
    [data-testid="stMetricValue"] { color: var(--text); }
    .stButton > button {
        min-height: 42px;
        border-radius: 10px;
        border: 1px solid var(--stroke);
        background: #272d38;
        color: var(--text);
        transition: transform .16s ease, border-color .16s ease, background .16s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: rgba(183, 172, 201, .42);
        color: #fff;
    }
    .stButton > button[kind="primary"] {
        border: 1px solid rgba(190, 181, 207, .32);
        background: linear-gradient(115deg, #6e667f, #827892 58%, #8a809c);
        box-shadow: 0 7px 22px rgba(92, 83, 112, .2);
        color: white;
        font-weight: 650;
    }
    .stTextInput input, .stTextArea textarea {
        background: #202631;
        border-color: var(--stroke);
        border-radius: 10px;
        color: var(--text);
    }
    [data-baseweb="select"] > div {
        background: #242a35;
        border-color: var(--stroke);
        border-radius: 10px;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(35, 40, 52, .78);
        border: 1px dashed rgba(183, 172, 201, .3);
        border-radius: 12px;
    }
    [data-testid="stForm"] {
        background: rgba(31, 36, 48, .9);
        border: 1px solid var(--stroke);
        border-radius: 16px;
        padding: 1.25rem;
    }
    .brand-lockup { display:flex; align-items:center; gap:11px; padding:8px 4px 18px; }
    .brand-mark {
        display:flex; align-items:center; justify-content:center;
        width:38px; height:38px; border-radius:12px;
        color:white; font-size:19px; font-weight:800;
        background:linear-gradient(145deg,#8f84a6,#756d8d 68%,#625f78);
        box-shadow:0 6px 18px rgba(103,94,126,.25);
    }
    .brand-name { color:#edf0f5; font-size:15px; font-weight:750; letter-spacing:-.02em; }
    .brand-subtitle { color:#a0a7b5; font-size:10px; letter-spacing:.12em; text-transform:uppercase; margin-top:3px; }
    .sidebar-user {
        display:flex; align-items:center; gap:10px; margin:0 0 12px;
        padding:12px; border:1px solid var(--stroke); border-radius:12px;
        background:rgba(255,255,255,.035);
    }
    .user-avatar {
        display:flex; align-items:center; justify-content:center;
        width:32px; height:32px; border-radius:50%;
        background:linear-gradient(145deg,#817792,#66677d);
        color:#fff; font-size:13px; font-weight:700;
    }
    .user-name { color:#e4e7ed; font-size:12px; font-weight:650; }
    .user-caption { color:#a0a7b5; font-size:10px; margin-top:2px; }
    .page-heading { margin:0 0 22px; }
    .page-eyebrow {
        color:#b7acc9; font-size:10px; font-weight:700;
        letter-spacing:.16em; text-transform:uppercase; margin-bottom:8px;
    }
    .page-heading h1 { font-size:30px; margin:0; }
    .page-heading p { color:var(--muted); margin:7px 0 0; font-size:14px; }
    .st-key-dashboard-welcome {
        padding:22px; margin-bottom:22px;
        border:1px solid rgba(184,174,201,.2); border-radius:20px;
        background:
            radial-gradient(ellipse at 92% 8%,rgba(133,120,161,.13),transparent 30%),
            linear-gradient(112deg,#202530 0%,#252631 55%,#292833 100%);
        box-shadow:0 18px 50px rgba(5,8,14,.2);
    }
    .st-key-dashboard-welcome [data-testid="stHorizontalBlock"] {
        align-items:center;
    }
    .dashboard-welcome-copy { display:flex; align-items:center; gap:18px; min-width:0; }
    .dashboard-welcome-text { min-width:0; }
    .dashboard-welcome-title {
        color:#fff; font-size:clamp(21px,2.1vw,27px); font-weight:720;
        letter-spacing:-.04em; line-height:1.16; margin:0;
    }
    .dashboard-welcome-copy p { color:#c2bdd2; margin:8px 0 0; font-size:13px; }
    .dashboard-welcome-art {
        position:relative; flex:0 0 132px; height:92px;
        display:flex; align-items:center; justify-content:center;
    }
    .dashboard-art-glow {
        position:absolute; inset:6px 9px;
        background:radial-gradient(ellipse,rgba(139,92,246,.48),rgba(56,189,248,.12) 48%,transparent 74%);
        filter:blur(8px);
    }
    .dashboard-art-window {
        position:relative; z-index:1; width:108px; height:68px; padding:8px 9px;
        border:1px solid rgba(139,92,246,.44); border-radius:9px;
        background:linear-gradient(145deg,rgba(21,27,56,.98),rgba(8,13,32,.96));
        box-shadow:0 8px 24px rgba(109,40,217,.25),inset 0 1px rgba(255,255,255,.07);
        transform:perspective(220px) rotateY(-9deg) rotateX(2deg);
    }
    .dashboard-art-window-top {
        display:flex; gap:4px; padding-bottom:6px;
        border-bottom:1px solid rgba(165,180,204,.14);
    }
    .dashboard-art-window-top i {
        width:4px; height:4px; border-radius:50%; background:#8B5CF6;
    }
    .dashboard-art-window-top i:nth-child(2) { background:#38BDF8; }
    .dashboard-art-window-top i:nth-child(3) { background:#A5B4CC; }
    .dashboard-art-code {
        display:grid; gap:4px; margin-top:7px;
        color:#A5B4CC; font:7px/1.2 Consolas,monospace;
    }
    .dashboard-art-code b { color:#38BDF8; font-weight:600; }
    .dashboard-art-code span:last-child { color:#A78BFA; }
    .dashboard-art-base {
        position:absolute; z-index:2; bottom:9px; width:124px; height:7px;
        border:1px solid rgba(165,180,204,.3); border-radius:2px 2px 7px 7px;
        background:linear-gradient(90deg,rgba(109,40,217,.85),rgba(56,189,248,.52),rgba(109,40,217,.8));
        clip-path:polygon(5% 0,95% 0,100% 100%,0 100%);
    }
    .welcome-api-status {
        display:inline-flex; align-items:center; gap:8px; padding:7px 10px;
        border-radius:999px; font-size:11px; font-weight:650; white-space:nowrap;
    }
    .welcome-api-status.online {
        color:#b0d7c6; background:rgba(90,139,116,.13);
        border:1px solid rgba(127,171,149,.18);
    }
    .welcome-api-status.offline {
        color:#dfb7bd; background:rgba(151,93,105,.14);
        border:1px solid rgba(185,126,137,.2);
    }
    .welcome-api-dot { width:7px; height:7px; border-radius:50%; }
    .welcome-api-status.online .welcome-api-dot { background:#78b398; }
    .welcome-api-status.offline .welcome-api-dot { background:#c77d88; }
    .section-heading { display:flex; align-items:center; justify-content:space-between; margin:8px 0 12px; }
    .section-heading h3 { margin:0; font-size:16px; }
    .section-heading span { color:var(--muted); font-size:11px; }
    .editor-panel {
        border:1px solid var(--stroke); border-radius:16px; padding:16px 18px;
        background:linear-gradient(145deg,rgba(36,41,53,.94),rgba(29,34,45,.96));
    }
    .editor-label { color:#e7e4f2; font-size:12px; font-weight:650; margin-bottom:8px; }
    .result-panel {
        border:1px solid var(--stroke); border-radius:16px; padding:20px;
        background:linear-gradient(145deg,rgba(36,41,53,.94),rgba(29,34,45,.96));
    }
    .action-hint { color:var(--muted); font-size:12px; margin:2px 0 10px; }
    @media (max-width: 760px) {
        .page-heading h1 { font-size:25px; }
        .block-container { padding-top:1.2rem; }
    }
    :root {
        --canvas: #171b24;
        --panel: #1f2430;
        --panel-raised: #272d39;
        --stroke: rgba(190, 196, 211, .14);
        --muted: #aeb5c2;
        --text: #edf0f5;
    }
    html { scroll-behavior: smooth; }
    .stApp {
        background:
            radial-gradient(ellipse at 72% -12%, rgba(133, 120, 161, .12), transparent 40%),
            radial-gradient(ellipse at 0% 40%, rgba(79, 92, 116, .08), transparent 38%),
            var(--canvas);
    }
    .block-container { max-width: 1420px; padding-top: 1.5rem; }
    [data-testid="stHeader"] { background: rgba(23, 27, 36, .88); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #202530 0%, #1b202a 100%);
        border-right: 1px solid rgba(190, 196, 211, .13);
    }
    section[data-testid="stSidebar"][aria-expanded="true"] {
        width:17rem !important;
        min-width:17rem !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 11px;
        padding: .3rem .65rem;
        transition: background .18s ease, border-color .18s ease, transform .18s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(148, 136, 172, .12);
        transform: translateX(2px);
    }
    .stButton > button {
        min-height: 44px;
        border-radius: 11px;
        border-color: rgba(179, 168, 225, .17);
        background: rgba(39, 45, 56, .92);
        font-weight: 600;
        transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        border-color: rgba(183, 172, 201, .38);
        box-shadow: 0 8px 24px rgba(5, 8, 14, .2);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(115deg, #6e667f, #827892 58%, #8a809c);
        border-color: rgba(190, 181, 207, .32);
        box-shadow: 0 8px 24px rgba(92, 83, 112, .2);
    }
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 10px 28px rgba(92, 83, 112, .26);
    }
    .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
        background: rgba(36, 42, 53, .96);
        border-color: rgba(190, 196, 211, .17);
        border-radius: 11px;
        transition: border-color .18s ease, box-shadow .18s ease;
    }
    .stTextInput [data-baseweb="input"] {
        background: rgba(36, 42, 53, .96);
        border: 1px solid rgba(190, 196, 211, .17);
        border-radius: 11px;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: rgba(183, 172, 201, .6);
        box-shadow: 0 0 0 3px rgba(143, 132, 166, .16);
    }
    .stTextInput [data-baseweb="input"]:focus-within {
        border-color: rgba(183, 172, 201, .6);
        box-shadow: 0 0 0 3px rgba(143, 132, 166, .16);
    }
    input[type="radio"], input[type="checkbox"] { accent-color: #aaa0bd; }
    [data-testid="stForm"] {
        background: linear-gradient(145deg, rgba(34, 39, 51, .96), rgba(29, 34, 45, .96));
        border-color: rgba(190, 196, 211, .15);
        border-radius: 18px;
        box-shadow: 0 22px 65px rgba(0, 0, 0, .22);
    }
    [data-testid="stMetric"], .editor-panel, .result-panel {
        background: linear-gradient(145deg, rgba(36, 41, 53, .94), rgba(29, 34, 45, .96));
        border-color: rgba(190, 196, 211, .14);
    }
    .public-nav {
        display:flex; align-items:center; justify-content:space-between; gap:1rem;
        position:sticky; top:.75rem; z-index:20;
        margin:0 0 2.4rem; padding:13px 17px;
        border:1px solid rgba(190,196,211,.14); border-radius:16px;
        background:rgba(31,36,48,.84); backdrop-filter:blur(18px);
        box-shadow:0 8px 30px rgba(5,8,14,.18);
    }
    .public-brand { display:flex; align-items:center; gap:10px; white-space:nowrap; }
    .public-brand-mark {
        display:flex; align-items:center; justify-content:center; width:36px; height:36px;
        border-radius:11px; color:#fff; font-weight:800;
        background:linear-gradient(145deg,#8f84a6,#756d8d 68%,#625f78);
        box-shadow:0 5px 16px rgba(103,94,126,.23);
    }
    .public-brand-name { color:#edf0f5; font-weight:750; font-size:14px; letter-spacing:-.02em; }
    .public-links { display:flex; gap:22px; justify-content:center; }
    .public-links a { color:#b8bbcc; text-decoration:none; font-size:12px; transition:color .18s ease; }
    .public-links a:hover { color:#fff; }
    .landing-hero {
        position:relative; overflow:hidden; min-height:460px; display:flex; align-items:center;
        padding:56px 58px; margin-bottom:5rem; border:1px solid rgba(190,196,211,.14);
        border-radius:26px;
        background:radial-gradient(ellipse at 82% 48%,rgba(133,120,161,.12),transparent 32%),
                   linear-gradient(120deg,rgba(32,37,48,.98),rgba(36,38,49,.95));
        box-shadow:0 28px 90px rgba(0,0,0,.25);
    }
    .landing-copy { position:relative; z-index:2; width:58%; }
    .landing-eyebrow {
        display:inline-flex; padding:7px 11px; border-radius:999px; margin-bottom:19px;
        color:#d0c6dc; border:1px solid rgba(183,172,201,.2);
        background:rgba(135,123,157,.14); font-size:11px; letter-spacing:.08em;
        text-transform:uppercase;
    }
    .landing-hero h1 { max-width:720px; margin:0; color:#edf0f5; font-size:clamp(38px,5vw,66px); line-height:1.04; letter-spacing:-.055em; }
    .landing-hero h1 span { color:#b7acc9; }
    .landing-hero p { max-width:580px; color:#b8bfcc; font-size:16px; line-height:1.75; margin:20px 0 25px; }
    .stMarkdown a.landing-secondary-button, .stMarkdown a.landing-secondary-button:visited {
        display:flex; align-items:center; justify-content:center; min-height:44px;
        padding:0 12px; border:1px solid rgba(179,168,225,.2); border-radius:11px;
        background:rgba(39,45,57,.88); color:#e3e6ed !important; font-size:14px; font-weight:600;
        text-decoration:none !important; transition:transform .18s ease,border-color .18s ease;
    }
    .stMarkdown a.landing-secondary-button:hover {
        transform:translateY(-2px); border-color:rgba(183,172,201,.32); color:#fff !important;
    }
    .hero-visual {
        position:absolute; z-index:1; right:3%; top:50%; transform:translateY(-50%);
        width:390px; height:310px; display:flex; align-items:center; justify-content:center;
    }
    .hero-tool-icons {
        display:block; width:100%; height:auto; max-height:100%;
        object-fit:contain;
    }
    .landing-section { padding:1.5rem 0 4.5rem; scroll-margin-top:2rem; }
    .landing-section-title { max-width:680px; margin:0 auto 2rem; text-align:center; }
    .landing-section-title small { color:#b7acc9; text-transform:uppercase; font-weight:700; letter-spacing:.14em; }
    .landing-section-title h2 { color:#edf0f5; font-size:clamp(27px,3vw,38px); letter-spacing:-.04em; margin:10px 0; }
    .landing-section-title p { color:#a5a9bd; line-height:1.7; margin:0; }
    .feature-card {
        min-height:185px; height:100%; padding:21px; border-radius:17px;
        border:1px solid rgba(190,196,211,.13);
        background:linear-gradient(145deg,rgba(35,40,52,.94),rgba(29,34,45,.94));
        transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;
    }
    .feature-card:hover { transform:translateY(-3px); border-color:rgba(183,172,201,.25); box-shadow:0 14px 34px rgba(5,8,14,.2); }
    .feature-icon {
        display:flex; align-items:center; justify-content:center; width:39px; height:39px;
        margin-bottom:15px; border-radius:12px; color:#d0c6dc;
        border:1px solid rgba(183,172,201,.17); background:rgba(143,132,166,.13); font-size:17px;
    }
    .feature-card h3 { font-size:15px; margin:0 0 8px; color:#e8ebf1; }
    .feature-card p { color:#adb4c1; font-size:12px; line-height:1.65; margin:0; }
    .step-card {
        display:flex; gap:15px; height:100%; padding:20px; border:1px solid rgba(190,196,211,.13);
        border-radius:16px; background:rgba(35,40,52,.78);
    }
    .step-number {
        flex:0 0 34px; display:flex; align-items:center; justify-content:center; height:34px;
        border-radius:11px; color:#d0c6dc; background:rgba(143,132,166,.16); font-size:13px; font-weight:750;
    }
    .step-card h3 { color:#e8ebf1; font-size:14px; margin:2px 0 7px; }
    .step-card p { color:#adb4c1; font-size:12px; line-height:1.65; margin:0; }
    .benefit-panel {
        padding:30px; border:1px solid rgba(190,196,211,.14); border-radius:20px;
        background:radial-gradient(ellipse at 90% 10%,rgba(133,120,161,.1),transparent 38%),rgba(32,37,48,.94);
    }
    .benefit-line { color:#d6d8e6; line-height:1.7; padding:10px 0; border-bottom:1px solid rgba(255,255,255,.06); }
    .benefit-line:last-child { border-bottom:0; }
    .benefit-check { color:#b7acc9; margin-right:10px; }
    .landing-cta {
        text-align:center; padding:42px 25px; border:1px solid rgba(190,196,211,.15);
        border-radius:22px; background:radial-gradient(ellipse at 50% 0%,rgba(133,120,161,.12),transparent 58%),rgba(32,37,48,.96);
    }
    .landing-cta h2 { color:#edf0f5; font-size:30px; letter-spacing:-.04em; margin:0 0 10px; }
    .landing-cta p { color:#b0b7c5; margin:0 0 20px; }
    .landing-footer { padding:30px 0 10px; color:#8e92a7; font-size:11px; border-top:1px solid rgba(255,255,255,.07); }
    .auth-shell {
        max-width:500px; margin:0 auto; padding:32px;
        border:1px solid rgba(190,196,211,.15); border-radius:21px;
        background:linear-gradient(145deg,rgba(36,41,53,.98),rgba(29,34,45,.99));
        box-shadow:0 24px 64px rgba(5,8,14,.28),0 0 48px rgba(133,120,161,.06);
    }
    .auth-intro { text-align:center; margin-bottom:20px; }
    .auth-intro h1 { color:#edf0f5; font-size:27px; letter-spacing:-.04em; margin:0 0 7px; }
    .auth-intro p { color:#b0b7c5; font-size:13px; margin:0; }
    .stApp:has(.auth-intro), .stApp:has(.landing-hero) {
        background:
            radial-gradient(ellipse at 72% -12%, rgba(133,120,161,.12), transparent 40%),
            radial-gradient(ellipse at 0% 40%, rgba(79,92,116,.08), transparent 38%),
            var(--canvas);
        color:var(--text);
    }
    .stApp:has(.auth-intro) [data-testid="stHeader"],
    .stApp:has(.landing-hero) [data-testid="stHeader"] {
        background:rgba(23,27,36,.88);
    }
    .stApp:has(.auth-intro) .public-nav,
    .stApp:has(.landing-hero) .public-nav {
        background:rgba(31,36,48,.84); border-color:rgba(190,196,211,.14);
        box-shadow:0 8px 30px rgba(5,8,14,.18);
    }
    .stApp:has(.auth-intro) .public-brand-name,
    .stApp:has(.landing-hero) .public-brand-name { color:#edf0f5; }
    .stApp:has(.auth-intro) .public-links a,
    .stApp:has(.landing-hero) .public-links a { color:#c0c5d0; }
    .stApp:has(.auth-intro) [data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-auth-card) {
        background:linear-gradient(145deg,#242a35,#1e232e);
        border-color:rgba(190,196,211,.16);
        box-shadow:0 20px 55px rgba(5,8,14,.24);
    }
    .stApp:has(.auth-intro) .auth-intro h1 { color:#edf0f5; }
    .stApp:has(.auth-intro) .auth-intro p { color:#b0b7c5; }
    .stApp:has(.auth-intro) [role="radiogroup"] p { color:#c4c9d4; }
    .stApp:has(.auth-intro) [role="radiogroup"] label:has(input:checked) {
        background:rgba(135,123,157,.18); border-color:rgba(183,172,201,.3); color:#e4deec;
    }
    .stApp:has(.auth-intro) [data-testid="stWidgetLabel"] { color:#c4c9d4; }
    .stApp:has(.auth-intro) .stTextInput input {
        background:transparent; color:#edf0f5; border-color:transparent;
    }
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"] {
        background:#272d39; border:1px solid rgba(190,196,211,.2); border-radius:11px;
    }
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"] > div {
        background:#272d39;
    }
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"]:focus-within {
        border-color:rgba(183,172,201,.55); box-shadow:0 0 0 3px rgba(143,132,166,.14);
    }
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"] button {
        background:#272d39; color:#c0c5d0; border-radius:0 10px 10px 0;
    }
    .stApp:has(.auth-intro) .stTextInput input:focus { border-color:transparent; box-shadow:none; }
    .stApp:has(.auth-intro) .stButton > button {
        background:#292f3b; color:#e3e6ed; border-color:rgba(190,196,211,.18);
    }
    .stApp:has(.auth-intro) .stButton > button[kind="primary"],
    .stApp:has(.auth-intro) [data-testid="stFormSubmitButton"] button {
        min-height:44px;
        background:linear-gradient(115deg,#6e667f,#827892 58%,#8a809c);
        border:1px solid rgba(190,181,207,.32); color:#fff;
        box-shadow:0 8px 24px rgba(92,83,112,.2);
    }
    .stApp:has(.auth-intro) [data-testid="stFormSubmitButton"] button:hover {
        background:linear-gradient(115deg,#7a718d,#9187a4);
        border-color:rgba(199,189,215,.42);
        box-shadow:0 10px 26px rgba(92,83,112,.24);
    }
    .stApp:has(.auth-intro) [data-testid="stForm"] {
        background:transparent; border:0; box-shadow:none; padding:0;
    }
    .stApp:has(.landing-hero) .landing-hero {
        border-color:rgba(190,196,211,.16);
        background:
            radial-gradient(ellipse at 82% 48%,rgba(133,120,161,.16),transparent 34%),
            linear-gradient(120deg,#202530,#242531);
        box-shadow:0 24px 70px rgba(5,8,14,.22);
    }
    .stApp:has(.landing-hero) .landing-eyebrow {
        color:#d0c6dc; border-color:rgba(183,172,201,.2); background:rgba(135,123,157,.14);
    }
    .stApp:has(.landing-hero) .landing-hero h1 { color:#edf0f5; }
    .stApp:has(.landing-hero) .landing-hero h1 span { color:#b7acc9; }
    .stApp:has(.landing-hero) .landing-hero p { color:#b8bfcc; }
    .stApp:has(.landing-hero) .landing-section-title small { color:#b7acc9; }
    .stApp:has(.landing-hero) .landing-section-title h2 { color:#edf0f5; }
    .stApp:has(.landing-hero) .landing-section-title p { color:#aeb5c2; }
    .stApp:has(.landing-hero) .feature-card, .stApp:has(.landing-hero) .step-card {
        background:linear-gradient(145deg,#232934,#1d222d);
        border-color:rgba(190,196,211,.14); box-shadow:0 10px 28px rgba(5,8,14,.16);
    }
    .stApp:has(.landing-hero) .feature-card:hover {
        border-color:rgba(183,172,201,.3); box-shadow:0 14px 34px rgba(5,8,14,.22);
    }
    .stApp:has(.landing-hero) .feature-icon, .stApp:has(.landing-hero) .step-number {
        color:#d0c6dc; border-color:rgba(183,172,201,.2); background:rgba(135,123,157,.14);
    }
    .stApp:has(.landing-hero) .feature-card h3,
    .stApp:has(.landing-hero) .step-card h3 { color:#e8ebf1; }
    .stApp:has(.landing-hero) .feature-card p,
    .stApp:has(.landing-hero) .step-card p { color:#adb4c1; }
    .stApp:has(.landing-hero) .benefit-panel {
        border-color:rgba(190,196,211,.14);
        background:radial-gradient(ellipse at 90% 10%,rgba(133,120,161,.11),transparent 38%),#202530;
    }
    .stApp:has(.landing-hero) .benefit-line { color:#c8cdd7; border-color:rgba(190,196,211,.08); }
    .stApp:has(.landing-hero) .benefit-check { color:#b7acc9; }
    .stApp:has(.landing-hero) .landing-cta {
        border-color:rgba(190,196,211,.16);
        background:radial-gradient(ellipse at 50% 0%,rgba(133,120,161,.13),transparent 58%),#202530;
    }
    .stApp:has(.landing-hero) .landing-cta h2 { color:#edf0f5; }
    .stApp:has(.landing-hero) .landing-cta p { color:#b0b7c5; }
    .stApp:has(.landing-hero) .landing-footer { color:#a0a7b5; border-color:rgba(190,196,211,.1); }
    .stApp:has(.landing-hero) .stButton > button {
        background:#292f3b; color:#e3e6ed; border-color:rgba(190,196,211,.18);
    }
    .stApp:has(.landing-hero) .stButton > button[kind="primary"] {
        background:linear-gradient(115deg,#6e667f,#827892 58%,#8a809c);
        border-color:rgba(190,181,207,.32); color:#fff;
        box-shadow:0 8px 24px rgba(92,83,112,.2);
    }
    .stApp:has(.landing-hero) .stMarkdown a.landing-secondary-button,
    .stApp:has(.landing-hero) .stMarkdown a.landing-secondary-button:visited {
        background:#292f3b; border-color:rgba(190,196,211,.18); color:#e3e6ed !important;
    }
    .workspace-toolbar {
        display:flex; align-items:center; justify-content:space-between; gap:12px;
        margin:0 0 18px; padding:10px 14px; border:1px solid var(--stroke);
        border-radius:13px; background:rgba(31,36,48,.84);
    }
    .workspace-toolbar-label { color:#b2b8c5; font-size:11px; }
    .workspace-toolbar-label strong { color:#e3e6ed; font-weight:650; }
    .workspace-toolbar-label svg { vertical-align:middle; }
    .sidebar-nav-icon {
        display:flex; align-items:center; justify-content:center; height:42px;
        color:#9ca3b1; transition:color .18s ease, transform .18s ease;
    }
    .sidebar-nav-icon.active { color:#c2b8d2; }
    .sidebar-nav-icon svg { display:block; }
    [data-testid="stSidebar"] .stButton > button {
        justify-content:flex-start; text-align:left; padding-left:12px;
        border-color:transparent; background:transparent; color:#bcc2ce;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background:rgba(143,132,166,.12); border-color:rgba(190,196,211,.13);
        color:#eef0f5; transform:translateX(2px);
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        border-color:rgba(183,172,201,.24);
        background:linear-gradient(100deg,rgba(131,119,153,.22),rgba(131,119,153,.08));
        color:#eeebf3; box-shadow:inset 2px 0 #aaa0bd;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background:linear-gradient(100deg,rgba(131,119,153,.28),rgba(131,119,153,.12));
    }
    .sidebar-logout-icon {
        display:flex; justify-content:center; align-items:center; height:42px;
        color:#b9afca;
    }
    .dashboard-stat-card {
        display:flex; align-items:center; gap:14px; min-height:104px;
        padding:18px; border:1px solid rgba(190,196,211,.14); border-radius:16px;
        background:linear-gradient(145deg,rgba(36,41,53,.98),rgba(29,34,45,.98));
        box-shadow:0 12px 30px rgba(5,8,14,.18);
        transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease;
    }
    .dashboard-stat-card:hover {
        transform:translateY(-2px); border-color:rgba(183,172,201,.26);
        box-shadow:0 14px 34px rgba(5,8,14,.22);
    }
    .stat-icon {
        display:flex; flex:0 0 42px; align-items:center; justify-content:center;
        width:42px; height:42px; border-radius:13px;
        color:#c9bfd8; border:1px solid rgba(183,172,201,.18);
        background:linear-gradient(145deg,rgba(143,132,166,.17),rgba(107,103,129,.1));
    }
    .stat-label { color:#b2b8c5; font-size:11px; line-height:1.4; }
    .stat-value { color:#edf0f5; font-size:25px; font-weight:720; letter-spacing:-.04em; margin-top:4px; }
    .stat-trend { font-size:10px; line-height:1.4; margin-top:5px; }
    .stat-trend.positive { color:#9bc9b2; }
    .stat-trend.negative { color:#d5a0a6; }
    .stat-trend.neutral { color:#aab1bf; }
    .quick-action-content { min-height:95px; }
    .quick-action-heading { display:flex; align-items:center; gap:10px; margin-bottom:9px; }
    .quick-action-icon {
        display:flex; align-items:center; justify-content:center; width:36px; height:36px;
        flex:0 0 36px; border-radius:11px; color:#c9bfd8;
        border:1px solid rgba(183,172,201,.17); background:rgba(143,132,166,.13);
    }
    .quick-action-title { color:#e8ebf1; font-size:14px; font-weight:680; }
    .quick-action-description { color:#adb4c1; font-size:11px; line-height:1.55; margin:0; }
    [data-testid="stVerticalBlockBorderWrapper"]:has(.quick-action-content),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.system-status-content),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.activity-card-content) {
        border-color:rgba(190,196,211,.13);
        background:linear-gradient(145deg,rgba(36,41,53,.94),rgba(29,34,45,.96));
        border-radius:16px; box-shadow:0 10px 28px rgba(5,8,14,.17);
        transition:border-color .18s ease,transform .18s ease,box-shadow .18s ease;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:has(.quick-action-content):hover,
    [data-testid="stVerticalBlockBorderWrapper"]:has(.activity-card-content):hover {
        border-color:rgba(183,172,201,.24); transform:translateY(-2px);
        box-shadow:0 14px 34px rgba(5,8,14,.22);
    }
    .system-status-content { display:flex; align-items:center; gap:13px; }
    .system-status-icon {
        display:flex; align-items:center; justify-content:center; width:38px; height:38px;
        border-radius:12px; color:#c9bfd8; background:rgba(143,132,166,.13);
    }
    .system-status-title { color:#e5e8ee; font-size:13px; font-weight:650; }
    .system-status-detail { color:#adb4c1; font-size:11px; margin-top:4px; }
    .system-status-badge {
        display:inline-flex; align-items:center; gap:7px; margin-top:12px;
        padding:6px 9px; border-radius:999px; font-size:10px; font-weight:650;
    }
    .system-status-badge.online { color:#b0d7c6; background:rgba(90,139,116,.13); border:1px solid rgba(127,171,149,.18); }
    .system-status-badge.offline { color:#dfb7bd; background:rgba(151,93,105,.14); border:1px solid rgba(185,126,137,.2); }
    .status-dot { width:6px; height:6px; border-radius:50%; }
    .online .status-dot { background:#78b398; }
    .offline .status-dot { background:#c77d88; }
    .activity-card-content { display:flex; align-items:center; gap:10px; min-width:0; }
    .activity-type { color:#e5e8ee; font-size:13px; font-weight:650; overflow-wrap:anywhere; }
    .activity-language { color:#adb4c1; font-size:11px; margin-top:4px; }
    .activity-date { color:#a2aab8; font-size:11px; overflow-wrap:anywhere; }
    .dashboard-empty {
        padding:22px; border:1px dashed rgba(190,196,211,.2); border-radius:15px;
        background:rgba(255,255,255,.025); text-align:center;
    }
    .dashboard-empty-title { color:#e5e8ee; font-size:13px; font-weight:650; }
    .dashboard-empty-copy { color:#adb4c1; font-size:11px; margin-top:5px; }
    @media (max-width: 850px) {
        .public-links { display:none; }
        .landing-hero { padding:38px 32px; min-height:410px; }
        .landing-copy { width:75%; }
        .hero-visual { right:-8%; opacity:.42; transform:translateY(-50%) scale(.84); }
    }
    @media (max-width: 600px) {
        .block-container { padding:1rem 1rem 2rem; }
        .public-nav { margin-bottom:1.2rem; padding:10px; }
        .public-brand-name { font-size:12px; }
        .public-tagline { display:none; }
        .landing-hero { min-height:390px; padding:30px 23px; margin-bottom:2.5rem; }
        .landing-copy { width:100%; }
        .landing-hero h1 { font-size:39px; }
        .landing-hero p { font-size:14px; }
        .hero-visual { right:-35%; opacity:.17; }
        .landing-section { padding-bottom:2.8rem; }
        .auth-shell { padding:22px 18px; }
        .workspace-toolbar { align-items:flex-start; flex-direction:column; }
    }
    @media (max-width: 760px) {
        .st-key-dashboard-welcome { padding:17px; }
        .dashboard-welcome-title { font-size:22px; }
        .dashboard-welcome-art { flex-basis:112px; }
        .dashboard-stat-card { min-height:86px; padding:13px; gap:10px; }
        .stat-value { font-size:22px; }
        .quick-action-content { min-height:unset; }
        .activity-date { text-align:left; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration:.01ms !important; scroll-behavior:auto !important; transition-duration:.01ms !important; }
    }
    :root {
        --canvas:#080D20;
        --panel:#151B38;
        --panel-raised:#1B2345;
        --stroke:rgba(165,180,204,.16);
        --muted:#A5B4CC;
        --text:#F8FAFC;
        --violet:#8B5CF6;
        --violet-bright:#8B5CF6;
        --blue:#38BDF8;
    }
    .stApp,
    .stApp:has(.auth-intro),
    .stApp:has(.landing-hero) {
        background:
            radial-gradient(ellipse at 75% -10%,rgba(109,40,217,.15),transparent 40%),
            radial-gradient(ellipse at 4% 44%,rgba(56,189,248,.06),transparent 34%),
            var(--canvas) !important;
        color:var(--text);
    }
    [data-testid="stHeader"] { background:rgba(8,13,32,.9) !important; }
    [data-testid="stSidebar"] {
        background:linear-gradient(180deg,#0D1330 0%,#0A1029 100%) !important;
        border-color:rgba(165,180,204,.12) !important;
    }
    h1, h2, h3, .brand-name, .public-brand-name, .user-name,
    .dashboard-welcome-title, .section-heading h3,
    .editor-label, .stat-value, .quick-action-title, .system-status-title,
    .activity-type, .dashboard-empty-title, .auth-intro h1,
    .landing-hero h1, .landing-section-title h2, .landing-cta h2,
    .feature-card h3, .step-card h3 {
        color:var(--text) !important;
    }
    .page-heading p, .workspace-toolbar-label, .workspace-toolbar-label strong,
    .brand-subtitle, .user-caption, .dashboard-welcome-copy p,
    .section-heading span, .action-hint,
    .stat-label, .quick-action-description, .system-status-detail,
    .activity-language, .activity-date, .dashboard-empty-copy,
    .public-links a, .landing-hero p, .landing-section-title p,
    .feature-card p, .step-card p, .benefit-line, .landing-cta p,
    .landing-footer, .auth-intro p {
        color:var(--muted) !important;
    }
    .public-nav, .workspace-toolbar, .st-key-dashboard-welcome,
    .dashboard-stat-card,
    .editor-panel, .result-panel, [data-testid="stMetric"],
    [data-testid="stForm"] {
        background:linear-gradient(145deg,#151B38 0%,#11182F 100%) !important;
        border-color:var(--stroke) !important;
    }
    .st-key-dashboard-welcome {
        background:
            radial-gradient(ellipse at 90% 8%,rgba(109,40,217,.18),transparent 34%),
            linear-gradient(120deg,#0D1330,#151B38) !important;
    }
    .dashboard-stat-card,
    [data-testid="stVerticalBlockBorderWrapper"]:has(.quick-action-content),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.system-status-content),
    [data-testid="stVerticalBlockBorderWrapper"]:has(.activity-card-content),
    .feature-card, .step-card, .benefit-panel, .landing-cta,
    .auth-shell, .stApp:has(.auth-intro) [data-testid="stVerticalBlockBorderWrapper"]:has(> div > .st-key-auth-card) {
        background:linear-gradient(145deg,#151B38 0%,#11182F 100%) !important;
        border-color:var(--stroke) !important;
    }
    .public-nav {
        background:rgba(13,19,48,.9) !important;
        box-shadow:0 10px 32px rgba(0,0,0,.24) !important;
        min-height:64px;
        padding:12px 20px;
        margin-bottom:2rem;
        border-radius:16px;
    }
    .public-brand { gap:12px; flex:0 0 auto; }
    .public-brand-mark {
        width:40px;
        height:40px;
        border-radius:12px;
        background:linear-gradient(135deg,#6D28D9,#8B5CF6);
        box-shadow:0 7px 18px rgba(109,40,217,.25);
        font-size:15px;
    }
    .public-brand-name {
        color:#F8FAFC !important;
        font-size:15px;
        letter-spacing:-.025em;
    }
    .public-links {
        flex:1 1 auto;
        gap:5px;
    }
    .public-links a {
        display:inline-flex;
        align-items:center;
        min-height:38px;
        padding:0 12px;
        border-radius:9px;
        color:#A5B4CC !important;
        font-size:13px;
        font-weight:550;
        transition:background .18s ease,color .18s ease;
    }
    .public-links a:hover,
    .public-links a:focus-visible {
        background:rgba(139,92,246,.13);
        color:#F8FAFC !important;
    }
    .public-links a:focus-visible {
        outline:2px solid rgba(56,189,248,.65);
        outline-offset:2px;
    }
    .public-tagline {
        color:#A5B4CC !important;
        font-size:12px !important;
        white-space:nowrap;
    }
    @media (max-width: 600px) {
        .public-nav { min-height:56px; padding:9px 12px; gap:.5rem; }
        .public-brand { gap:9px; }
        .public-brand-mark { width:35px; height:35px; }
        .public-brand-name { font-size:13px; }
        .public-tagline { display:none !important; }
    }
    .landing-hero, .stApp:has(.landing-hero) .landing-hero {
        border-color:rgba(139,92,246,.24) !important;
        background:
            radial-gradient(ellipse at 82% 45%,rgba(109,40,217,.22),transparent 34%),
            linear-gradient(120deg,#0D1330,#121936) !important;
    }

    .feature-icon, .step-number, .stat-icon, .quick-action-icon,
    .system-status-icon, .landing-eyebrow {
        color:#C4B5FD !important;
        background:rgba(139,92,246,.13) !important;
        border-color:rgba(139,92,246,.22) !important;
    }
    .stat-icon-braces, .action-icon-code-documentation {
        color:#38BDF8 !important;
        background:rgba(56,189,248,.12) !important;
        border-color:rgba(56,189,248,.24) !important;
    }
    .stat-icon-layers, .action-icon-code-optimizer {
        color:#A78BFA !important;
        background:rgba(167,139,250,.13) !important;
        border-color:rgba(167,139,250,.24) !important;
    }
    .action-icon-code-debugger {
        color:#FDA4AF !important;
        background:rgba(251,113,133,.12) !important;
        border-color:rgba(251,113,133,.24) !important;
    }
    .page-eyebrow, .sidebar-nav-icon.active, .sidebar-logout-icon,
    .benefit-check, .landing-section-title small {
        color:#A78BFA !important;
    }
    .code-blue { color:var(--blue) !important; }
    .code-green { color:#86D3B0 !important; }
    [data-testid="stSidebar"] .stButton > button {
        color:var(--muted) !important;
        background:transparent !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        color:var(--text) !important;
        background:linear-gradient(100deg,rgba(109,40,217,.28),rgba(139,92,246,.1)) !important;
        border-color:rgba(139,92,246,.3) !important;
        box-shadow:inset 2px 0 #8B5CF6 !important;
    }
    .stButton > button:not([kind="primary"]),
    .stApp:has(.landing-hero) .stMarkdown a.landing-secondary-button,
    .stApp:has(.landing-hero) .stMarkdown a.landing-secondary-button:visited {
        background:#151B38 !important;
        color:var(--text) !important;
        border-color:var(--stroke) !important;
    }
    .stButton > button[kind="primary"],
    .stApp:has(.auth-intro) [data-testid="stFormSubmitButton"] button,
    .stApp:has(.landing-hero) .stButton > button[kind="primary"] {
        background:linear-gradient(115deg,#6D28D9,#8B5CF6) !important;
        color:#fff !important;
        border-color:rgba(167,139,250,.55) !important;
        box-shadow:0 8px 24px rgba(109,40,217,.28) !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stApp:has(.auth-intro) [data-testid="stFormSubmitButton"] button:hover {
        background:linear-gradient(115deg,#7C3AED,#9B6DFA) !important;
        box-shadow:0 10px 28px rgba(109,40,217,.34) !important;
    }
    .stTextInput [data-baseweb="input"],
    .stTextInput [data-baseweb="input"] > div,
    .stTextArea textarea, [data-baseweb="select"] > div,
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"],
    .stApp:has(.auth-intro) .stTextInput [data-baseweb="input"] > div {
        background:#151B38 !important;
        border-color:rgba(165,180,204,.2) !important;
        color:var(--text) !important;
    }
    .stTextInput input, .stTextArea textarea { color:var(--text) !important; }
    .stTextInput [data-baseweb="input"]:focus-within,
    .stTextArea textarea:focus {
        border-color:rgba(56,189,248,.55) !important;
        box-shadow:0 0 0 3px rgba(56,189,248,.12) !important;
    }
    input[type="radio"], input[type="checkbox"] { accent-color:#8B5CF6 !important; }
    [data-testid="stFileUploaderDropzone"] {
        background:rgba(21,27,56,.82) !important;
        border-color:rgba(56,189,248,.28) !important;
    }
    .dashboard-empty {
        background:rgba(21,27,56,.55) !important;
        border-color:rgba(165,180,204,.24) !important;
    }
    .st-key-dashboard-welcome {
        min-height:142px;
        padding:18px 22px;
    }
    .st-key-dashboard-welcome .welcome-api-status {
        margin:0 0 10px auto;
    }
    .st-key-dashboard-welcome .stButton > button {
        min-height:40px;
        white-space:nowrap;
    }
    .dashboard-stat-card {
        min-height:96px;
        padding:16px;
        border-radius:15px;
    }
    .dashboard-stat-card:hover {
        border-color:rgba(139,92,246,.34);
        box-shadow:0 14px 34px rgba(109,40,217,.16);
    }
    .quick-action-content { min-height:74px; }
    [data-testid="stVerticalBlockBorderWrapper"]:has(.quick-action-content) {
        padding:12px !important;
        border-radius:13px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:has(.quick-action-content) .stButton > button {
        min-height:32px;
        font-size:11px;
    }
    .st-key-dashboard-language-card {
        padding:12px 14px 6px;
        border:1px solid rgba(165,180,204,.16) !important;
        border-radius:15px;
        background:linear-gradient(145deg,#151B38,#10172F) !important;
        box-shadow:0 12px 28px rgba(0,0,0,.18);
    }
    .dashboard-chart-heading {
        margin:6px 0;
        color:#F8FAFC;
        font-size:14px;
        font-weight:650;
        line-height:1.35;
        letter-spacing:-.02em;
        white-space:nowrap;
    }
    .st-key-dashboard_view_all_history .stButton > button {
        min-height:30px;
        margin-top:3px;
        padding:0 8px;
        border-color:transparent !important;
        background:transparent !important;
        color:#A78BFA !important;
        box-shadow:none !important;
        font-size:10px;
        white-space:nowrap;
    }
    .st-key-dashboard_view_all_history .stButton > button:hover {
        background:rgba(139,92,246,.12) !important;
        color:#C4B5FD !important;
    }
    @media (max-width: 600px) {
        .st-key-dashboard-welcome { padding:14px; }
        .st-key-dashboard-language-card { padding:10px 10px 4px; }
        .dashboard-chart-heading { font-size:12px; }
        .dashboard-welcome-copy { gap:8px; }
        .dashboard-welcome-art {
            flex-basis:84px;
            height:72px;
            transform:scale(.78);
            margin:0 -8px;
        }
        .dashboard-welcome-title { font-size:19px; }
        .dashboard-welcome-copy p { font-size:12px; }
        .st-key-dashboard-welcome .stButton > button { white-space:normal; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


NAV_ITEMS = [
    "Dashboard",
    "Code Explainer",
    "Code Debugger",
    "Code Optimizer",
    "Code Documentation",
    "GitHub Repository Analyzer",
    "AI Code Chat",
    "Analysis History",
]
NAV_ICONS = {
    "Dashboard": "layout-dashboard",
    "Code Explainer": "code-xml",
    "Code Debugger": "bug",
    "Code Optimizer": "zap",
    "Code Documentation": "file-text",
    "GitHub Repository Analyzer": "git-branch",
    "AI Code Chat": "message-circle",
    "Analysis History": "clock",
}
LUCIDE_PATHS = {
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "bug": '<path d="m8 2 1.88 1.88"/><path d="M14.12 3.88 16 2"/><path d="M9 7.13V6a3 3 0 0 1 6 0v1.13"/><path d="M12 20v-6"/><path d="M5 10H2"/><path d="M22 10h-3"/><path d="M5 14H2"/><path d="M22 14h-3"/><path d="M6 18H4"/><path d="M20 18h-2"/><path d="M6 10a6 6 0 0 0 12 0"/>',
    "chart": '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "code-xml": '<path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/>',
    "file-text": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7z"/><path d="M14 2v6h6"/><path d="M8 13h8"/><path d="M8 17h8"/>',
    "git-branch": '<circle cx="6" cy="3" r="2"/><circle cx="6" cy="15" r="2"/><circle cx="18" cy="6" r="2"/><path d="M6 5v8"/><path d="M18 8a6 6 0 0 1-6 6H8"/>',
    "layout-dashboard": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    "log-out": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    "message-circle": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "sparkles": '<path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3Z"/><path d="m19 14 1 2.5 2.5 1-2.5 1L19 21l-1-2.5-2.5-1 2.5-1L19 14Z"/>',
    "layers": '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    "braces": '<path d="M8 3H5a2 2 0 0 0-2 2v4a2 2 0 0 1-2 2 2 2 0 0 1 2 2v4a2 2 0 0 0 2 2h3"/><path d="M16 3h3a2 2 0 0 1 2 2v4a2 2 0 0 0 2 2 2 2 0 0 0-2 2v4a2 2 0 0 1-2 2h-3"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-11.2a.5.5 0 0 1 .86.46l-1.68 6.87A1 1 0 0 0 13.27 10H20a1 1 0 0 1 .78 1.63l-9.9 11.2a.5.5 0 0 1-.86-.46l1.68-6.87A1 1 0 0 0 10.73 14Z"/>',
}


def lucide_icon(name, size=18):
    paths = LUCIDE_PATHS[name]
    return (
        f'<svg aria-hidden="true" focusable="false" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )


def render_dashboard_stat(icon, label, value, trend=None):
    trend_markup = ""
    if trend is not None:
        trend_class = "positive" if trend > 0 else "negative" if trend < 0 else "neutral"
        trend_label = (
            f"{trend:+d} vs previous 30 days"
            if trend
            else "No change vs previous 30 days"
        )
        trend_markup = (
            f'<div class="stat-trend {trend_class}">{escape(trend_label)}</div>'
        )
    st.markdown(
        f'<div class="dashboard-stat-card">'
        f'<div class="stat-icon stat-icon-{icon}">{lucide_icon(icon, 20)}</div>'
        f'<div><div class="stat-label">{escape(label)}</div>'
        f'<div class="stat-value">{escape(str(value))}</div>'
        f'{trend_markup}</div></div>',
        unsafe_allow_html=True,
    )


def parse_analysis_title(title):
    title = str(title or "")
    if " - " in title:
        analysis_type, language = title.split(" - ", 1)
        return analysis_type, language
    return title or "Analysis", "Unknown"


def dashboard_period_trends(history_rows):
    now = pd.Timestamp.now(tz="UTC")
    current_period_start = now - pd.Timedelta(days=30)
    previous_period_start = now - pd.Timedelta(days=60)
    periods = [
        {"analyses": 0, "languages": set(), "types": set()},
        {"analyses": 0, "languages": set(), "types": set()},
    ]
    has_recent_history = False

    for item in history_rows:
        created_at = pd.to_datetime(item.get("created_at"), errors="coerce", utc=True)
        if pd.isna(created_at) or created_at < previous_period_start or created_at > now:
            continue
        has_recent_history = True
        period_index = 0 if created_at >= current_period_start else 1
        period = periods[period_index]
        analysis_type, language = parse_analysis_title(item.get("title"))
        period["analyses"] += 1
        period["types"].add(analysis_type.casefold())
        if language != "Unknown":
            period["languages"].add(language.casefold())

    if not has_recent_history:
        return None

    current, previous = periods
    return {
        "analyses": current["analyses"] - previous["analyses"],
        "languages": len(current["languages"]) - len(previous["languages"]),
        "types": len(current["types"]) - len(previous["types"]),
    }


def render_page_header(title, subtitle, icon):
    st.markdown(
        f"""
        <div class="page-heading">
            <div class="page-eyebrow">{lucide_icon(icon, 14)} &nbsp; AI CODE EXPLAINER / WORKSPACE</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def navigate_to(page_name):
    st.session_state.navigation = page_name


def api_headers():
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_post(path, json=None, files=None, timeout=30):
    try:
        request_timeout = httpx.Timeout(timeout, connect=10)
        with httpx.Client(timeout=request_timeout) as client:
            response = client.post(f"{BACKEND_URL}{path}", json=json, files=files, headers=api_headers())
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            st.error(detail)
            return None
        return response.json()
    except httpx.TimeoutException:
        st.error(f"Request to {path} timed out after {timeout} seconds. Check the backend terminal; it may still be processing.")
        return None
    except httpx.RequestError as exc:
        st.error(f"Cannot reach the backend at {BACKEND_URL}. {exc}")
        return None


def api_get(path):
    try:
        with httpx.Client(timeout=30) as client:
            response = client.get(f"{BACKEND_URL}{path}", headers=api_headers())
        if response.status_code >= 400:
            st.error(response.json().get("detail", response.text))
            return None
        return response.json()
    except httpx.RequestError as exc:
        st.error(f"Cannot reach the backend at {BACKEND_URL}. {exc}")
        return None


def render_public_navigation():
    st.markdown(
        """
        <div class="public-nav">
            <div class="public-brand">
                <div class="public-brand-mark">&lt;/&gt;</div>
                <div class="public-brand-name">AI Code Explainer</div>
            </div>
            <div class="public-links">
                <a href="#home">Home</a><a href="#features">Features</a>
                <a href="#how-it-works">How it works</a><a href="#about">About</a>
            </div>
            <div class="public-tagline" style="color:#9094a9;font-size:11px">AI-powered developer workspace</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_landing_page():
    render_public_navigation()
    _, sign_col, start_col = st.columns([6, 1, 1.2])
    with sign_col:
        if st.button("Sign in", use_container_width=True, key="landing_sign_in"):
            st.session_state.public_view = "auth"
            st.session_state.auth_tab = "Sign in"
            st.rerun()
    with start_col:
        if st.button("Get started", type="primary", use_container_width=True, key="landing_nav_start"):
            st.session_state.public_view = "auth"
            st.session_state.auth_tab = "Create account"
            st.rerun()
    with open(HERO_ILLUSTRATION_PATH, "rb") as image_file:
        hero_illustration = base64.b64encode(image_file.read()).decode("ascii")
    st.markdown(
        f'<section class="landing-hero" id="home">'
        '<div class="landing-copy">'
        '<div class="landing-eyebrow">✦ &nbsp; Your AI pair programmer</div>'
        '<h1>Understand Code.<br>Debug Smarter.<br><span>Build Faster.</span></h1>'
        '<p>Move from confusing code to confident decisions. Get clear explanations, practical debugging help, and thoughtful improvements with an AI workspace built for developers.</p>'
        '</div>'
        '<div class="hero-visual" aria-hidden="true">'
        f'<img class="hero-tool-icons" src="data:image/svg+xml;base64,{hero_illustration}" alt="">'
        '</div>'
        '</section>',
        unsafe_allow_html=True,
    )
    _, action_col, _ = st.columns([1, 1.2, 1])
    with action_col:
        primary, secondary = st.columns(2)
        if primary.button("Get started free", type="primary", use_container_width=True, key="landing_get_started"):
            st.session_state.public_view = "auth"
            st.session_state.auth_tab = "Create account"
            st.rerun()
        secondary.markdown(
            '<a class="landing-secondary-button" href="#features">Explore features</a>',
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <section class="landing-section" id="features">
            <div class="landing-section-title">
                <small>Built for your workflow</small>
                <h2>More clarity at every step</h2>
                <p>Thoughtful AI tools to help you understand what your code does and decide what to do next.</p>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    features = [
        ("⌘", "AI code explanation", "Understand unfamiliar code with clear, structured explanations tailored to your experience."),
        ("⌕", "Debug with direction", "Find likely issues, understand their causes, and review practical ways to fix them."),
        ("↗", "Smarter optimization", "Explore improvements to readability and efficiency while keeping your intent in view."),
        ("▤", "Documentation support", "Generate useful documentation and make important code easier to maintain."),
        ("&lt;/&gt;", "Multiple languages", "Work with popular programming languages in one consistent developer workspace."),
        ("✦", "Codebase assistance", "Ask questions grounded in indexed repository files, with source references when available."),
    ]
    for row_start in range(0, len(features), 3):
        columns = st.columns(3, gap="medium")
        for column, (icon, title, description) in zip(columns, features[row_start:row_start + 3]):
            with column:
                st.markdown(
                    f'<div class="feature-card"><div class="feature-icon">{icon}</div>'
                    f'<h3>{title}</h3><p>{description}</p></div>',
                    unsafe_allow_html=True,
                )

    st.markdown(
        """
        <section class="landing-section" id="how-it-works">
            <div class="landing-section-title">
                <small>Simple by design</small>
                <h2>From code to clarity in three steps</h2>
                <p>Keep your workflow simple: share code, choose what you need, and review a useful response.</p>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    step_columns = st.columns(3, gap="medium")
    steps = [
        ("1", "Share your code", "Paste code into the editor or upload a supported source file."),
        ("2", "Let AI analyze it", "Choose explain, debug, optimize, or documentation and submit your request."),
        ("3", "Use the insights", "Review the AI response and apply the suggestions that fit your project."),
    ]
    for column, (number, title, description) in zip(step_columns, steps):
        with column:
            st.markdown(
                f'<div class="step-card"><div class="step-number">{number}</div>'
                f'<div><h3>{title}</h3><p>{description}</p></div></div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <section class="landing-section" id="about">
            <div class="landing-section-title">
                <small>Made to support developers</small>
                <h2>Useful AI, with you in control</h2>
                <p>Get a clear starting point for understanding and improving code, then make the final call yourself.</p>
            </div>
            <div class="benefit-panel">
                <div class="benefit-line"><span class="benefit-check">✓</span>Understand unfamiliar code without losing the technical details.</div>
                <div class="benefit-line"><span class="benefit-check">✓</span>Keep explain, debug, optimize, and documentation tools together.</div>
                <div class="benefit-line"><span class="benefit-check">✓</span>Ask questions about indexed GitHub repositories with source references.</div>
                <div class="benefit-line"><span class="benefit-check">✓</span>Review AI suggestions before applying them to your code.</div>
            </div>
        </section>
        <section class="landing-cta">
            <h2>Ready to make code clearer?</h2>
            <p>Create an account and start exploring your code with AI assistance.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    _, cta_col, _ = st.columns([1, 1.2, 1])
    with cta_col:
        if st.button("Create your free account", type="primary", use_container_width=True, key="landing_bottom_cta"):
            st.session_state.public_view = "auth"
            st.session_state.auth_tab = "Create account"
            st.rerun()
    st.markdown(
        '<footer class="landing-footer">AI Code Explainer'
        '<span style="float:right">Built for clearer, more confident coding.</span></footer>',
        unsafe_allow_html=True,
    )


def auth_gate():
    if st.session_state.get("token"):
        user = st.session_state.get("user")
        if isinstance(user, dict) and isinstance(user.get("name"), str):
            return True

        st.session_state.pop("token", None)
        st.session_state.pop("user", None)
        st.session_state.public_view = "auth"
        st.session_state.auth_tab = "Sign in"

    if st.session_state.get("public_view", "landing") == "landing":
        render_landing_page()
        return False

    render_public_navigation()
    _, auth_content, _ = st.columns([1, 1.1, 1])
    with auth_content:
        if st.button("← Back to home", key="auth_back_home"):
            st.session_state.public_view = "landing"
            st.rerun()
        with st.container(border=True, key="auth-card"):
            auth_tab_value = st.session_state.get("auth_tab", "Sign in")
            auth_title = "Welcome back" if auth_tab_value == "Sign in" else "Create your account"
            auth_subtitle = (
                "Sign in to continue to your AI coding workspace."
                if auth_tab_value == "Sign in"
                else "Set up your account and start exploring your code."
            )
            st.markdown(
                '<div class="auth-intro">'
                '<div class="public-brand-mark" style="margin:0 auto 15px">&lt;/&gt;</div>'
                f'<h1>{auth_title}</h1>'
                f'<p>{auth_subtitle}</p></div>',
                unsafe_allow_html=True,
            )
            auth_tab = st.radio(
                "Account access",
                ["Sign in", "Create account"],
                horizontal=True,
                key="auth_tab",
                label_visibility="collapsed",
            )
            if auth_tab == "Sign in":
                with st.form("login"):
                    email = st.text_input("✉ Email address", placeholder="you@example.com")
                    password = st.text_input(
                        "Password", type="password", placeholder="Enter your password",
                    )
                    submitted = st.form_submit_button("Sign in", use_container_width=True, type="primary")
                if submitted:
                    if not email.strip() or not password:
                        st.error("Enter your email and password to sign in.")
                    else:
                        with st.spinner("Signing you in..."):
                            result = api_post("/auth/login", {"email": email.strip(), "password": password})
                        if result:
                            st.session_state.token = result["access_token"]
                            st.session_state.user = result["user"]
                            st.rerun()
            else:
                with st.form("register"):
                    name = st.text_input("Full name", placeholder="Your name")
                    email = st.text_input("✉ Email address", placeholder="you@example.com", key="register_email")
                    password = st.text_input(
                        "Password", type="password", placeholder="Create a password",
                        key="register_password",
                    )
                    submitted = st.form_submit_button("Create account", use_container_width=True, type="primary")
                if submitted:
                    if not name.strip() or not email.strip() or not password:
                        st.error("Complete your name, email, and password to create an account.")
                    else:
                        with st.spinner("Creating your account..."):
                            result = api_post(
                                "/auth/register",
                                {"name": name.strip(), "email": email.strip(), "password": password},
                            )
                        if result:
                            st.session_state.token = result["access_token"]
                            st.session_state.user = result["user"]
                            st.rerun()
    return False


if not auth_gate():
    st.stop()


with st.sidebar:
    st.markdown(
        f"""
        <div class="brand-lockup">
            <div class="brand-mark">{lucide_icon("code-xml", 20)}</div>
            <div>
                <div class="brand-name">AI Code Explainer</div>
                <div class="brand-subtitle">Developer workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    user_name = escape(st.session_state.user["name"])
    st.markdown(
        f"""
        <div class="sidebar-user">
            <div class="user-avatar">{user_name[:1].upper()}</div>
            <div>
                <div class="user-name">{user_name}</div>
                <div class="user-caption">Personal workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("WORKSPACE")
    if st.session_state.get("navigation") not in NAV_ITEMS:
        st.session_state.navigation = "Dashboard"
    selected_page = st.session_state.navigation
    for item in NAV_ITEMS:
        icon_col, label_col = st.columns([0.16, 0.84], gap="small")
        with icon_col:
            active_class = " active" if item == selected_page else ""
            st.markdown(
                f'<div class="sidebar-nav-icon{active_class}">{lucide_icon(NAV_ICONS[item])}</div>',
                unsafe_allow_html=True,
            )
        with label_col:
            st.button(
                item,
                key=f"navigate_{item.lower().replace(' ', '_')}",
                type="primary" if item == selected_page else "secondary",
                use_container_width=True,
                on_click=navigate_to,
                args=(item,),
            )
    st.divider()
    logout_icon_col, logout_button_col = st.columns([0.16, 0.84], gap="small")
    with logout_icon_col:
        st.markdown(
            f'<div class="sidebar-logout-icon">{lucide_icon("log-out")}</div>',
            unsafe_allow_html=True,
        )
    with logout_button_col:
        if st.button("Log out", key="sidebar_logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

page = st.session_state.navigation
st.markdown(
    f"""
    <div class="workspace-toolbar">
        <span class="workspace-toolbar-label"><strong>{lucide_icon(NAV_ICONS[page], 16)} &nbsp; {escape(page)}</strong></span>
        <span class="workspace-toolbar-label">AI-assisted workspace &nbsp;·&nbsp; {escape(st.session_state.user["name"])}</span>
    </div>
    """,
    unsafe_allow_html=True,
)


def code_workspace(operation):
    operation_details = {
        "Code Explainer": ("Understand your code", "Clear, beginner-friendly explanations with execution flow and examples.", "code-xml"),
        "Code Debugger": ("Find the hidden bugs", "Spot likely errors, understand why they happen, and review suggested fixes.", "bug"),
        "Code Optimizer": ("Make it more efficient", "Explore performance opportunities and compare a refined implementation.", "zap"),
        "Code Documentation": ("Document with confidence", "Create useful docstrings, API notes, and project documentation.", "file-text"),
    }
    title, subtitle, icon = operation_details[operation]
    render_page_header(title, subtitle, icon)
    col_editor, col_options = st.columns([2.35, 1], gap="large")
    with col_editor:
        st.markdown('<div class="editor-label">SOURCE CODE</div>', unsafe_allow_html=True)
        code = st.text_area(
            "Source code",
            height=390,
            key=f"{operation}_code",
            label_visibility="collapsed",
            placeholder="Paste your code here, or upload a source file below...",
        )
        uploaded = st.file_uploader(
            "Upload source file",
            type=["py", "js", "jsx", "ts", "tsx", "java", "c", "cpp", "h", "cs", "go", "rs", "php", "rb", "swift", "kt", "sql", "html", "css"],
            key=f"{operation}_upload",
        )
        if uploaded:
            try:
                code = uploaded.getvalue().decode("utf-8")
                st.code(code[:5000], language="text")
            except UnicodeDecodeError:
                st.error("Upload a UTF-8 text source file.")
    with col_options:
        st.markdown("#### Analysis settings")
        st.caption("Tune the output for your code and experience level.")
        language = st.selectbox(
            "Programming language",
            ["auto", "python", "javascript", "java", "cpp", "go", "html", "sql", "text"],
            key=f"{operation}_language",
        )
        if operation == "Code Explainer":
            depth = st.select_slider(
                "Explanation depth",
                ["beginner", "intermediate", "advanced"],
                value="beginner",
                help="Choose how much technical detail to include.",
            )
        else:
            depth = "beginner"
        run_label = {
            "Code Explainer": "Explain code",
            "Code Debugger": "Find issues",
            "Code Optimizer": "Optimize code",
            "Code Documentation": "Generate docs",
        }[operation]
        st.markdown('<div class="action-hint">Your code is analyzed securely and is never executed.</div>', unsafe_allow_html=True)
        run = st.button(run_label, type="primary", use_container_width=True)

    if run:
        if not code.strip():
            st.error("Enter or upload source code first.")
        elif len(code) > 100_000:
            st.error("Please keep source code under 100,000 characters.")
        else:
            endpoint = {
                "Code Explainer": "/code/explain",
                "Code Debugger": "/code/debug",
                "Code Optimizer": "/code/optimize",
                "Code Documentation": "/code/documentation",
            }[operation]
            payload = {
                "code": code,
                "language": None if language == "auto" else language,
                "depth": depth,
            }
            with st.spinner("Analyzing source code..."):
                result = api_post(endpoint, payload, timeout=60)
            if result:
                st.success(f"{result['operation'].title()} completed")
                st.markdown('<div class="section-heading"><h3>Analysis result</h3><span>AI-generated · review before applying</span></div>', unsafe_allow_html=True)
                with st.container(border=True):
                    st.markdown(result["result"])


if page == "Dashboard":
    history_response = api_get("/history")
    history_loaded = isinstance(history_response, list)
    history = history_response if history_loaded else []
    history_rows = [item for item in history if isinstance(item, dict)]
    health = api_get("/health")
    api_connected = isinstance(health, dict) and health.get("status") == "healthy"
    status_class = "online" if api_connected else "offline"
    status_label = "API Online" if api_connected else "API Offline"
    user_first_name = escape(st.session_state.user["name"].split()[0])

    with st.container(key="dashboard-welcome"):
        welcome_copy_col, welcome_action_col = st.columns([5, 1.5], gap="medium")
        with welcome_copy_col:
            st.markdown(
                f'<div class="dashboard-welcome-copy">'
                '<div class="dashboard-welcome-art" aria-hidden="true">'
                '<div class="dashboard-art-glow"></div>'
                '<div class="dashboard-art-window">'
                '<div class="dashboard-art-window-top"><i></i><i></i><i></i></div>'
                '<div class="dashboard-art-code"><span>const code =</span>'
                '<span><b>explain</b>(source);</span><span>return clarity;</span></div>'
                '</div><div class="dashboard-art-base"></div></div>'
                '<div class="dashboard-welcome-text">'
                f'<h1 class="dashboard-welcome-title">Welcome back, {user_first_name}!</h1>'
                '<p>Your intelligent coding workspace is ready.</p></div></div>',
                unsafe_allow_html=True,
            )
        with welcome_action_col:
            st.markdown(
                f'<div class="welcome-api-status {status_class}">'
                f'<span class="welcome-api-dot"></span>{status_label}</div>',
                unsafe_allow_html=True,
            )
            st.button(
                "Start Coding →",
                type="primary",
                use_container_width=True,
                key="dashboard_start_coding",
                on_click=navigate_to,
                args=("Code Explainer",),
            )

    language_counts = {}
    operation_types = set()
    for item in history_rows:
        analysis_type, language = parse_analysis_title(item.get("title"))
        operation_types.add(analysis_type)
        if language != "Unknown":
            language_counts[language] = language_counts.get(language, 0) + 1

    stat_columns = st.columns(3, gap="medium")
    stat_values = (
        len(history_rows),
        len(language_counts),
        len(operation_types),
    ) if history_loaded else ("—", "—", "—")
    trend_values = dashboard_period_trends(history_rows) if history_loaded else None
    stat_data = [
        ("code-xml", "Total Code Analyses", stat_values[0], trend_values["analyses"] if trend_values else None),
        ("braces", "Languages Used", stat_values[1], trend_values["languages"] if trend_values else None),
        ("layers", "Analysis Types", stat_values[2], trend_values["types"] if trend_values else None),
    ]
    for column, (icon, label, value, trend) in zip(stat_columns, stat_data):
        with column:
            render_dashboard_stat(icon, label, value, trend)

    actions_col, analytics_col = st.columns([1.2, 1], gap="large")
    with actions_col:
        st.markdown(
            '<div class="section-heading"><h3>Quick Actions</h3>'
            '<span>Choose a tool to get started</span></div>',
            unsafe_allow_html=True,
        )
        quick_actions = [
            ("code-xml", "Explain Code", "Understand logic, structure, and execution flow.", "Code Explainer"),
            ("bug", "Debug Code", "Find likely issues and review practical fixes.", "Code Debugger"),
            ("zap", "Optimize Code", "Explore improvements to clarity and efficiency.", "Code Optimizer"),
            ("file-text", "Generate Documentation", "Create useful docs and clear code references.", "Code Documentation"),
        ]
        for row_start in range(0, len(quick_actions), 2):
            action_columns = st.columns(2, gap="medium")
            for column, (icon, title, description, target_page) in zip(
                action_columns, quick_actions[row_start:row_start + 2]
            ):
                with column:
                    with st.container(border=True):
                        action_icon_class = target_page.lower().replace(" ", "-")
                        st.markdown(
                            f'<div class="quick-action-content">'
                            f'<div class="quick-action-heading">'
                            f'<div class="quick-action-icon action-icon-{action_icon_class}">{lucide_icon(icon, 18)}</div>'
                            f'<div class="quick-action-title">{escape(title)}</div></div>'
                            f'<p class="quick-action-description">{escape(description)}</p></div>',
                            unsafe_allow_html=True,
                        )
                        st.button(
                            f"Open {title}",
                            key=f"dashboard_action_{target_page.lower().replace(' ', '_')}",
                            use_container_width=True,
                            on_click=navigate_to,
                            args=(target_page,),
                        )

    with analytics_col:
        with st.container(border=True, key="dashboard-language-card"):
            chart_heading_col, view_all_col = st.columns([1, .38], gap="small")
            with chart_heading_col:
                st.markdown(
                    '<div class="dashboard-chart-heading">Programming Language Usage</div>',
                    unsafe_allow_html=True,
                )
            with view_all_col:
                st.button(
                    "View All →",
                    key="dashboard_view_all_history",
                    on_click=navigate_to,
                    args=("Analysis History",),
                )
            if not history_loaded:
                st.warning("Analysis history could not be loaded. Check the API connection and try again.")
            elif language_counts:
                ranked_languages = sorted(
                    language_counts.items(),
                    key=lambda item: (-item[1], item[0].casefold()),
                )
                if len(ranked_languages) > 5:
                    ranked_languages = ranked_languages[:4] + [
                        ("Others", sum(count for _, count in ranked_languages[4:]))
                    ]
                chart_data = pd.DataFrame(
                    {"Language": [item[0] for item in ranked_languages],
                     "Analyses": [item[1] for item in ranked_languages]}
                )
                max_analyses = max(count for _, count in ranked_languages)
                chart = px.bar(
                    chart_data,
                    x="Language",
                    y="Analyses",
                    text="Analyses",
                )
                chart.update_traces(
                    marker_color="#8B5CF6",
                    marker_line_color="rgba(167,139,250,.42)",
                    marker_line_width=1,
                    width=.55,
                    textposition="outside",
                    textfont=dict(color="#F8FAFC", size=10),
                    hovertemplate="<b>%{x}</b><br>Saved analyses: %{y}<extra></extra>",
                )
                chart.update_layout(
                    height=215,
                    margin=dict(l=6, r=8, t=10, b=4),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#A5B4CC",
                    showlegend=False,
                    xaxis_title=None,
                    yaxis_title=None,
                    hoverlabel=dict(bgcolor="#151B38", bordercolor="#8B5CF6", font_color="#F8FAFC"),
                    bargap=.48,
                )
                chart.update_xaxes(
                    showgrid=False,
                    linecolor="rgba(165,180,204,.16)",
                    tickfont=dict(color="#A5B4CC", size=10),
                )
                chart.update_yaxes(
                    showgrid=True,
                    gridcolor="rgba(165,180,204,.1)",
                    zeroline=False,
                    dtick=1,
                    range=[0, max_analyses + 1],
                    tickfont=dict(color="#A5B4CC", size=10),
                )
                st.plotly_chart(
                    chart,
                    use_container_width=True,
                    config={"displayModeBar": False, "responsive": True},
                )
            else:
                st.markdown(
                    '<div class="dashboard-empty">'
                    f'<div class="quick-action-icon" style="margin:0 auto 12px">{lucide_icon("chart", 19)}</div>'
                    '<div class="dashboard-empty-title">Your language insights will appear here</div>'
                    '<div class="dashboard-empty-copy">Complete an analysis to start building your usage chart.</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )

        st.markdown(
            '<div class="section-heading"><h3>System Status</h3>'
            '<span>Live connection check</span></div>',
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            st.markdown(
                f'<div class="system-status-content">'
                f'<div class="system-status-icon">{lucide_icon("activity", 19)}</div>'
                f'<div><div class="system-status-title">AI Code Explainer API</div>'
                f'<div class="system-status-detail">'
                f'{"Backend health check succeeded." if api_connected else "Backend health check did not succeed."}'
                f'</div></div></div>'
                f'<div class="system-status-badge {status_class}">'
                f'<span class="status-dot"></span>{status_label}</div>',
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="section-heading"><h3>Recent Activity</h3>'
        '<span>Your latest saved analyses</span></div>',
        unsafe_allow_html=True,
    )
    if not history_loaded:
        st.warning("Recent activity could not be loaded from the API.")
    elif not history_rows:
        st.markdown(
            '<div class="dashboard-empty">'
            f'<div class="quick-action-icon" style="margin:0 auto 12px">{lucide_icon("clock", 19)}</div>'
            '<div class="dashboard-empty-title">No analysis activity yet</div>'
            '<div class="dashboard-empty-copy">Your saved explanations, debugging, and optimization work will show up here.</div>'
            '</div>',
            unsafe_allow_html=True,
        )
    else:
        for item in history_rows[:6]:
            analysis_type, language = parse_analysis_title(item.get("title"))
            raw_date = str(item.get("created_at", ""))
            parsed_date = pd.to_datetime(raw_date, errors="coerce", utc=True)
            date_label = (
                parsed_date.strftime("%b %d, %Y · %I:%M %p UTC")
                if not pd.isna(parsed_date)
                else raw_date or "Date unavailable"
            )
            history_id = item.get("id")
            with st.container(border=True):
                activity_columns = st.columns([1.25, 1, 1.6, .65], gap="small")
                with activity_columns[0]:
                    st.markdown(
                        f'<div class="activity-card-content">'
                        f'<div class="quick-action-icon">{lucide_icon("code-xml", 17)}</div>'
                        f'<div><div class="activity-type">{escape(analysis_type.title())}</div>'
                        f'<div class="activity-language">Code analysis</div></div></div>',
                        unsafe_allow_html=True,
                    )
                with activity_columns[1]:
                    st.markdown(
                        f'<div class="activity-date">LANGUAGE<br>'
                        f'<strong>{escape(language.title())}</strong></div>',
                        unsafe_allow_html=True,
                    )
                with activity_columns[2]:
                    st.markdown(
                        f'<div class="activity-date">DATE<br>'
                        f'<strong>{escape(date_label)}</strong></div>',
                        unsafe_allow_html=True,
                    )
                with activity_columns[3]:
                    open_analysis = st.button(
                        "View",
                        key=f"dashboard_view_{history_id}",
                        use_container_width=True,
                        disabled=history_id is None,
                    )
                if open_analysis and history_id is not None:
                    detail = api_get(f"/history/{history_id}")
                    if detail:
                        with st.expander("Analysis details", expanded=True):
                            st.markdown(detail["result"])
                            st.code(detail.get("source_code") or "", language="text")

elif page in {"Code Explainer", "Code Debugger", "Code Optimizer", "Code Documentation"}:
    code_workspace(page)

elif page == "GitHub Repository Analyzer":
    render_page_header(
        "Explore a GitHub repository",
        "Map the project structure and understand its important modules.",
        NAV_ICONS["GitHub Repository Analyzer"],
    )
    with st.container(border=True):
        st.markdown("#### Connect a public repository")
        st.caption("We’ll inspect supported source files and index them for follow-up questions.")
        repo_url = st.text_input("Repository URL", placeholder="https://github.com/owner/repository")
        if st.button("Analyze repository", type="primary"):
            result = api_post("/github/analyze", {"repository_url": repo_url}, timeout=300)
            if result:
                st.success(f"Indexed {result['file_count']} source files")
                st.markdown(result["result"])

elif page == "AI Code Chat":
    render_page_header(
        "Ask your codebase",
        "Ask questions grounded in code you’ve indexed, with file and line references.",
        NAV_ICONS["AI Code Chat"],
    )
    with st.container(border=True):
        project_id = st.number_input("Project ID", min_value=1, value=1, step=1)
        question = st.text_input("Your question", placeholder="Where is the database connection created?")
        if st.button("Ask AI", type="primary"):
            if question:
                with st.spinner("Searching indexed code..."):
                    result = api_post("/rag/chat", {"project_id": int(project_id), "question": question}, timeout=300)
                if result:
                    st.markdown("#### Answer")
                    st.markdown(result["answer"])
                    if result["sources"]:
                        st.caption("Sources: " + ", ".join(result["sources"]))

elif page == "Analysis History":
    render_page_header(
        "Your analysis history",
        "Revisit previous explanations, fixes, and documentation.",
        NAV_ICONS["Analysis History"],
    )
    search = st.text_input("Search history")
    history = api_get("/history" + (f"?search={search}" if search else "")) or []
    if history:
        for item in history:
            with st.container(border=True):
                col1, col2, col3 = st.columns([4, 1, 1])
                col1.markdown(f"**{item['title']}**")
                col1.caption(item["created_at"])
            if col2.button("Open", key=f"open_{item['id']}"):
                detail = api_get(f"/history/{item['id']}")
                if detail:
                    with st.container(border=True):
                        st.markdown(detail["result"])
                        st.code(detail["source_code"] or "")
            if col3.button("Delete", key=f"delete_{item['id']}"):
                try:
                    with httpx.Client(timeout=30) as client:
                        response = client.delete(f"{BACKEND_URL}/history/{item['id']}", headers=api_headers())
                    if response.status_code == 204:
                        st.success("Deleted")
                        st.rerun()
                except httpx.RequestError:
                    st.error("Could not delete history")
    else:
        st.info("No history matches your query.")

