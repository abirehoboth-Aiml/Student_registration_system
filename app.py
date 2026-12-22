import html
import re
import sqlite3
from collections import Counter

import streamlit as st


st.set_page_config(
    page_title="Lumina · Student Success",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATABASE = "students.db"
COURSES = [
    ("✺", "Data Science"),
    ("◈", "Software Engineering"),
    ("✳", "UI/UX Design"),
    ("⌘", "AI & Machine Learning"),
]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #f7f6ff;
        --muted: #a4a4c4;
        --line: rgba(192, 190, 255, .13);
        --panel: rgba(20, 20, 51, .68);
        --violet: #9c7bff;
        --cyan: #66e4ff;
    }

    * { box-sizing: border-box; }
    .stApp {
        background:
            radial-gradient(ellipse at 9% 12%, rgba(106, 57, 214, .29), transparent 34%),
            radial-gradient(ellipse at 88% 17%, rgba(20, 135, 222, .20), transparent 31%),
            linear-gradient(135deg, #090a1b 0%, #11102a 48%, #080d21 100%);
        background-attachment: fixed;
        color: var(--ink);
        font-family: 'DM Sans', sans-serif;
    }
    .stApp::before, .stApp::after {
        content: "";
        position: fixed;
        z-index: 0;
        pointer-events: none;
        border-radius: 50%;
        filter: blur(1px);
    }
    .stApp::before {
        width: 310px; height: 310px; left: -110px; top: 34%;
        background: radial-gradient(circle, rgba(125, 80, 255, .16), transparent 70%);
        animation: drift 16s ease-in-out infinite alternate;
    }
    .stApp::after {
        width: 360px; height: 360px; right: -120px; bottom: 4%;
        background: radial-gradient(circle, rgba(44, 190, 255, .13), transparent 70%);
        animation: drift 19s ease-in-out infinite alternate-reverse;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMain"] { position: relative; z-index: 1; }
    .block-container {
        max-width: 1440px;
        padding: 2rem clamp(1rem, 4vw, 4rem) 4rem;
        isolation: isolate;
    }
    .book-scene {
        inset: 0;
        overflow: hidden;
        pointer-events: none;
        position: fixed;
        z-index: -1;
    }
    .bg-book {
        --cover: #8463ee;
        --spine: #5438b0;
        --glow: rgba(155, 119, 255, .36);
        animation: bg-book-drift 23s ease-in-out infinite;
        filter: drop-shadow(0 14px 22px rgba(2, 4, 20, .24))
            drop-shadow(0 0 16px var(--glow));
        left: var(--left);
        opacity: var(--opacity, .18);
        position: absolute;
        top: var(--top);
        transform-origin: center;
        width: var(--size);
        will-change: transform;
    }
    .bg-book svg { display: block; height: auto; overflow: visible; width: 100%; }
    .bg-book .book-pages { fill: #e6e5fa; }
    .bg-book .book-cover { fill: var(--cover); }
    .bg-book .book-spine { fill: var(--spine); }
    .bg-book .book-detail {
        fill: none;
        stroke: rgba(255,255,255,.62);
        stroke-linecap: round;
        stroke-width: 2;
    }
    .bg-book-1 {
        --cover: #9469f5; --spine: #5235a7; --glow: rgba(165, 119, 255, .42);
        --left: 5%; --top: 12%; --size: 68px; --opacity: .23;
        animation-duration: 21s;
    }
    .bg-book-2 {
        --cover: #438ce8; --spine: #2456a7; --glow: rgba(76, 158, 255, .38);
        --left: 42%; --top: 8%; --size: 49px; --opacity: .17;
        animation-duration: 27s; animation-delay: -12s;
    }
    .bg-book-3 {
        --cover: #36b9d1; --spine: #187b9a; --glow: rgba(65, 225, 238, .34);
        --left: 87%; --top: 31%; --size: 76px; --opacity: .19;
        animation-duration: 25s; animation-delay: -7s;
    }
    .bg-book-4 {
        --cover: #e47ab5; --spine: #a63d7f; --glow: rgba(255, 121, 199, .34);
        --left: 17%; --top: 54%; --size: 52px; --opacity: .16;
        animation-duration: 30s; animation-delay: -19s;
    }
    .bg-book-5 {
        --cover: #766cf0; --spine: #4540aa; --glow: rgba(125, 137, 255, .38);
        --left: 68%; --top: 68%; --size: 63px; --opacity: .2;
        animation-duration: 24s; animation-delay: -15s;
    }
    .bg-book-6 {
        --cover: #428ed1; --spine: #285d99; --glow: rgba(86, 194, 255, .3);
        --left: 93%; --top: 79%; --size: 42px; --opacity: .14;
        animation-duration: 32s; animation-delay: -4s;
    }
    h1, h2, h3, .brand, .hero-title, .metric-value {
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -.045em;
    }
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        margin-bottom: 2.2rem;
    }
    .brand {
        display: flex; align-items: center; gap: .7rem;
        color: #fff; font-size: 1.12rem; font-weight: 800; letter-spacing: -.03em;
    }
    .brand-mark {
        display: grid; place-items: center; width: 38px; height: 38px;
        border: 1px solid rgba(255,255,255,.2); border-radius: 13px;
        background: linear-gradient(145deg, #986bff, #4a9cff);
        box-shadow: 0 8px 26px rgba(111, 84, 255, .34);
        font-size: 1.2rem;
    }
    .topbar-note {
        color: #aaa9c7; font-size: .83rem; letter-spacing: .03em;
    }
    .eyebrow {
        color: #b6a6ff; font-size: .73rem; font-weight: 700;
        letter-spacing: .17em; text-transform: uppercase;
    }
    .hero {
        min-height: 570px; height: 100%; overflow: hidden; position: relative;
        padding: clamp(2rem, 4.5vw, 4rem);
        border: 1px solid rgba(177, 161, 255, .18);
        border-radius: 30px;
        background:
            radial-gradient(ellipse at 68% 65%, rgba(75, 96, 238, .34), transparent 40%),
            linear-gradient(150deg, rgba(54, 39, 111, .74), rgba(20, 28, 73, .72) 57%, rgba(16, 51, 82, .67));
        box-shadow: 0 28px 80px rgba(2, 4, 22, .34), inset 0 1px rgba(255,255,255,.08);
        animation: rise-in .8s cubic-bezier(.2,.8,.2,1) both;
    }
    .hero::before, .hero::after {
        content: ""; position: absolute; border-radius: 50%; pointer-events: none;
    }
    .hero::before {
        width: 310px; height: 310px; right: -100px; top: 14%;
        border: 1px solid rgba(177, 196, 255, .16);
        box-shadow: 0 0 0 32px rgba(177,196,255,.025), 0 0 0 64px rgba(177,196,255,.02);
    }
    .hero::after {
        width: 7px; height: 7px; right: 17%; top: 24%;
        background: #81ecff; box-shadow: 0 0 16px 5px rgba(83, 207, 255, .48);
        animation: twinkle 2.7s ease-in-out infinite;
    }
    .hero-copy { max-width: 420px; position: relative; z-index: 1; }
    .hero-title {
        color: #fff; font-size: clamp(2.6rem, 5vw, 4.65rem);
        font-weight: 800; line-height: 1.04; margin: 1rem 0 1.2rem;
    }
    .gradient-text {
        background: linear-gradient(95deg, #c7a8ff 8%, #8fcaff 65%, #7af0eb);
        -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .hero-description {
        max-width: 365px; color: #c4c6e4; font-size: 1rem; line-height: 1.75;
    }
    .hero-pills { display: flex; flex-wrap: wrap; gap: .6rem; margin-top: 1.6rem; }
    .hero-pill {
        border: 1px solid rgba(225, 228, 255, .18); border-radius: 100px;
        background: rgba(255,255,255,.055); color: #e5e5ff;
        padding: .5rem .75rem; font-size: .75rem;
    }
    .art-stage {
        position: absolute; right: 3%; bottom: 4%; width: min(52%, 420px);
        height: 51%; min-height: 245px;
    }
    .art-orbit {
        position: absolute; width: 83%; aspect-ratio: 1;
        left: 10%; top: 1%; border: 1px solid rgba(157, 202, 255, .25);
        border-radius: 50%; transform: rotate(-24deg) scaleY(.55);
        box-shadow: 0 0 44px rgba(99, 114, 255, .12);
    }
    .art-orbit::before {
        content: ""; position: absolute; inset: 12%;
        border: 1px dashed rgba(160, 191, 255, .2); border-radius: 50%;
    }
    .art-glow {
        position: absolute; width: 74%; aspect-ratio: 1; left: 14%; top: 12%;
        border-radius: 50%; background: radial-gradient(circle, rgba(89, 128, 255, .32), transparent 68%);
        filter: blur(8px);
    }
    .art-book {
        position: absolute; left: 28%; top: 17%; width: 47%; height: 61%;
        border: 1px solid rgba(255,255,255,.42); border-radius: 15px 20px 20px 14px;
        background: linear-gradient(135deg, rgba(147, 110, 255, .98), rgba(67, 117, 244, .92) 60%, rgba(60, 218, 234, .8));
        box-shadow: 18px 22px 42px rgba(1, 4, 28, .4), inset 5px 0 0 rgba(255,255,255,.18);
        transform: rotate(-12deg); animation: book-float 5s ease-in-out infinite;
    }
    .art-book::before {
        content: ""; position: absolute; left: 13%; top: 14%; bottom: 12%;
        width: 2px; background: rgba(255,255,255,.32);
    }
    .art-book::after {
        content: "✦"; position: absolute; right: 16%; top: 14%;
        color: rgba(255,255,255,.88); font-size: clamp(1.3rem, 3vw, 2.5rem);
        text-shadow: 0 0 22px rgba(255,255,255,.6);
    }
    .art-page {
        position: absolute; z-index: -1; right: -8%; top: 6%; width: 91%; height: 90%;
        border: 1px solid rgba(255,255,255,.24); border-radius: inherit;
        background: linear-gradient(130deg, rgba(102, 213, 255, .55), rgba(76, 91, 220, .8));
        transform: rotate(12deg);
    }
    .art-spark {
        position: absolute; color: #b2f3ff; font-size: 1.4rem;
        text-shadow: 0 0 15px rgba(133,231,255,.9);
        animation: twinkle 3s ease-in-out infinite;
    }
    .spark-one { left: 9%; top: 25%; }
    .spark-two { right: 6%; top: 54%; animation-delay: .9s; }
    .spark-three { left: 24%; bottom: 5%; animation-delay: 1.6s; }

    .form-heading { margin: .25rem 0 1.2rem; }
    .form-heading h2 {
        color: #fff; font-size: clamp(1.7rem, 3vw, 2.35rem);
        line-height: 1.15; margin: .45rem 0 .45rem; font-weight: 800;
    }
    .form-heading p { color: #a9aac7; font-size: .91rem; margin: 0; }
    div[data-testid="stForm"] {
        padding: clamp(1.25rem, 2.7vw, 2rem);
        border: 1px solid rgba(198, 195, 255, .2);
        border-radius: 26px;
        background: linear-gradient(145deg, rgba(35, 34, 72, .76), rgba(20, 25, 55, .72));
        box-shadow: 0 24px 70px rgba(2, 4, 22, .3), inset 0 1px rgba(255,255,255,.055);
        backdrop-filter: blur(22px);
        animation: rise-in .85s .08s cubic-bezier(.2,.8,.2,1) both;
    }
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] [data-testid="stWidgetLabel"] p {
        color: #e8e7ff !important; font-size: .82rem; font-weight: 600;
    }
    div[data-testid="stForm"] input {
        min-height: 3rem; padding-left: 1rem !important;
        color: #fff !important; caret-color: #84eaff;
        background: rgba(10, 14, 37, .42) !important;
    }
    div[data-testid="stForm"] [data-baseweb="input"] > div,
    div[data-testid="stForm"] [data-testid="stTextInputRootElement"] {
        min-height: 3.15rem; overflow: hidden;
        border: 1px solid rgba(173, 174, 231, .21) !important;
        border-radius: 14px !important;
        background: rgba(10, 14, 37, .42) !important;
        transition: border-color .2s ease, box-shadow .2s ease, transform .2s ease;
    }
    div[data-testid="stForm"] [data-baseweb="input"] > div:focus-within,
    div[data-testid="stForm"] [data-testid="stTextInputRootElement"]:focus-within {
        border-color: #8d80ff !important;
        box-shadow: 0 0 0 3px rgba(138, 119, 255, .18), 0 0 22px rgba(76, 163, 255, .1);
        transform: translateY(-1px);
    }
    div[data-testid="stForm"] input::placeholder { color: #777a9b !important; }
    div[data-testid="stRadio"] > label { margin-bottom: .35rem; }
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label {
        min-height: 54px; margin: 0; padding: .75rem .8rem;
        border: 1px solid rgba(174, 177, 230, .17);
        border-radius: 14px; background: rgba(10, 14, 37, .33);
        transition: all .2s ease;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label:hover {
        border-color: rgba(133, 191, 255, .58); background: rgba(101, 109, 211, .13);
        transform: translateY(-2px);
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) {
        border-color: rgba(135, 137, 255, .8);
        background: linear-gradient(110deg, rgba(119, 92, 238, .23), rgba(47, 155, 219, .15));
        box-shadow: inset 0 0 0 1px rgba(148, 143, 255, .12), 0 7px 20px rgba(49, 65, 160, .12);
    }
    div[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
        color: #e9e9ff; font-size: .77rem; font-weight: 600; line-height: 1.2;
    }
    div[data-testid="stForm"] button[kind="primaryFormSubmit"],
    div[data-testid="stForm"] button {
        min-height: 3.15rem; margin-top: .55rem;
        border: 1px solid rgba(255,255,255,.21); border-radius: 14px;
        background: linear-gradient(100deg, #8659f5, #566cf6 55%, #24b7df);
        box-shadow: 0 12px 26px rgba(86, 100, 242, .24);
        color: white; font-weight: 700; transition: all .22s ease;
    }
    div[data-testid="stForm"] button:hover {
        border-color: rgba(255,255,255,.44); color: #fff;
        box-shadow: 0 16px 34px rgba(86, 100, 242, .36);
        transform: translateY(-2px);
    }
    .notice {
        margin: 1rem 0; padding: .95rem 1rem; border-radius: 14px;
        border: 1px solid rgba(110, 240, 197, .34);
        background: linear-gradient(100deg, rgba(40, 161, 128, .18), rgba(68, 137, 213, .13));
        color: #baffdf; animation: success-pop .42s cubic-bezier(.2,.8,.2,1) both;
    }
    .dashboard-head {
        display: flex; align-items: end; justify-content: space-between;
        gap: 1rem; margin: 3.5rem 0 1.25rem;
    }
    .dashboard-head h2 {
        color: #fff; font-size: clamp(1.8rem, 3vw, 2.4rem);
        margin: .4rem 0 0; font-weight: 800;
    }
    .dashboard-head p { color: #a6a7c5; margin: .35rem 0 0; font-size: .9rem; }
    .metric-card {
        height: 100%; min-height: 126px; padding: 1.25rem 1.4rem;
        border: 1px solid var(--line); border-radius: 20px;
        background: linear-gradient(145deg, rgba(35, 35, 75, .7), rgba(18, 26, 55, .68));
        box-shadow: 0 15px 40px rgba(3, 5, 23, .17);
        transition: transform .22s ease, border-color .22s ease;
    }
    .metric-card:hover { transform: translateY(-4px); border-color: rgba(155, 164, 255, .35); }
    .metric-label { color: #a8a9c7; font-size: .78rem; font-weight: 600; }
    .metric-value { color: #fff; font-size: 2.2rem; line-height: 1.25; font-weight: 800; }
    .metric-icon { float: right; font-size: 1.35rem; filter: drop-shadow(0 0 10px rgba(144, 145, 255, .45)); }
    .student-section-title {
        color: #fff; margin: 2rem 0 1rem; font-size: 1.25rem;
        font-weight: 700; font-family: 'Manrope', sans-serif;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: rgba(183, 184, 238, .14) !important;
        border-radius: 18px !important;
        background: rgba(25, 27, 60, .58) !important;
        transition: border-color .2s ease, transform .2s ease, background .2s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(143, 157, 255, .31) !important;
        background: rgba(31, 34, 72, .7) !important;
        transform: translateY(-2px);
    }
    .student-card { display: flex; align-items: center; gap: .95rem; min-height: 62px; }
    .student-avatar {
        flex: 0 0 48px; display: grid; place-items: center; width: 48px; height: 48px;
        border-radius: 16px; color: white; font-weight: 800; font-size: 1rem;
        background: linear-gradient(145deg, #8b65f6, #378ddb);
        box-shadow: 0 8px 20px rgba(85, 99, 230, .25);
    }
    .student-name { color: #f5f4ff; font-weight: 700; font-size: .96rem; }
    .student-email { color: #a9abc9; font-size: .8rem; margin-top: .22rem; overflow-wrap: anywhere; }
    .student-course {
        display: inline-block; margin-top: .45rem; padding: .28rem .58rem;
        border: 1px solid rgba(144, 158, 255, .2); border-radius: 100px;
        background: rgba(119, 112, 228, .12); color: #c7c7ff;
        font-size: .7rem; font-weight: 600;
    }
    .empty-state {
        padding: 2.5rem 1rem; border: 1px dashed rgba(177, 177, 232, .24);
        border-radius: 20px; color: #aeb0cd; text-align: center;
        background: rgba(25, 27, 60, .25);
    }
    .empty-icon { font-size: 2rem; margin-bottom: .5rem; }
    [data-testid="stAlert"] { border-radius: 14px; }
    button[kind="secondary"] {
        min-height: 2.7rem; border-radius: 12px !important;
        border-color: rgba(190, 190, 239, .2) !important;
        background: rgba(255,255,255,.055) !important;
        color: #e8e8ff !important; transition: all .2s ease !important;
    }
    button[kind="secondary"]:hover {
        border-color: rgba(157, 173, 255, .55) !important;
        background: rgba(113, 111, 217, .2) !important;
    }
    .footer-note {
        color: #777b9e; text-align: center; font-size: .74rem;
        margin-top: 3rem; letter-spacing: .03em;
    }
    @keyframes drift {
        from { transform: translate3d(-18px, -15px, 0) scale(.94); }
        to { transform: translate3d(35px, 26px, 0) scale(1.08); }
    }
    @keyframes book-float {
        0%, 100% { transform: rotate(-12deg) translateY(0); }
        50% { transform: rotate(-8deg) translateY(-12px); }
    }
    @keyframes bg-book-drift {
        0%, 100% { transform: perspective(700px) translate3d(0, 0, 0) rotateZ(-11deg) rotateY(-12deg); }
        25% { transform: perspective(700px) translate3d(12px, -15px, 8px) rotateZ(-4deg) rotateY(5deg); }
        50% { transform: perspective(700px) translate3d(-5px, -27px, 0) rotateZ(7deg) rotateY(14deg); }
        75% { transform: perspective(700px) translate3d(-15px, -12px, -5px) rotateZ(1deg) rotateY(-4deg); }
    }
    @keyframes twinkle {
        0%, 100% { opacity: .46; transform: scale(.8); }
        50% { opacity: 1; transform: scale(1.24); }
    }
    @keyframes rise-in {
        from { opacity: 0; transform: translateY(18px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes success-pop {
        from { opacity: 0; transform: translateY(8px) scale(.98); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }
    @media (max-width: 900px) {
        .hero { min-height: 470px; }
        .art-stage { width: 50%; height: 42%; }
    }
    @media (max-width: 640px) {
        .block-container { padding: 1rem 1rem 2.5rem; }
        .topbar { margin-bottom: 1.25rem; }
        .topbar-note { font-size: .7rem; }
        .bg-book-1 { --size: 48px; --left: 2%; --top: 18%; --opacity: .15; }
        .bg-book-2 { --size: 38px; --left: 78%; --top: 11%; --opacity: .13; }
        .bg-book-3 { --size: 52px; --left: 88%; --top: 58%; --opacity: .14; }
        .bg-book-4 { --size: 38px; --left: 5%; --top: 70%; --opacity: .12; }
        .bg-book-5, .bg-book-6 { display: none; }
        .hero { min-height: 500px; padding: 1.65rem; border-radius: 24px; }
        .hero-title { font-size: 3rem; }
        .art-stage { right: 0; bottom: 1%; width: 76%; height: 40%; min-height: 205px; }
        div[data-testid="stForm"] { padding: 1.2rem; border-radius: 22px; }
        div[data-testid="stRadio"] > div[role="radiogroup"] { gap: .45rem; }
        div[data-testid="stRadio"] > div[role="radiogroup"] label { padding: .65rem .55rem; }
        .dashboard-head { align-items: start; flex-direction: column; margin-top: 2.7rem; }
        .metric-card { min-height: 108px; padding: 1rem; }
        .metric-value { font-size: 1.9rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important; animation-iteration-count: 1 !important;
            scroll-behavior: auto !important; transition-duration: .01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="book-scene" aria-hidden="true">
      <div class="bg-book bg-book-1">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
      <div class="bg-book bg-book-2">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
      <div class="bg-book bg-book-3">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
      <div class="bg-book bg-book-4">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
      <div class="bg-book bg-book-5">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
      <div class="bg-book bg-book-6">
        <svg viewBox="0 0 100 130" role="presentation">
          <path class="book-pages" d="M24 18 79 22 91 33 91 116 34 111 22 101Z"/>
          <path class="book-cover" d="M14 12 73 17Q80 18 80 25L80 113Q78 106 71 106L14 101Z"/>
          <path class="book-spine" d="M14 12 28 17 28 108 14 101Z"/>
          <path class="book-detail" d="M39 37 66 39M39 47 66 49M39 57 59 59"/>
        </svg>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def valid_name(value):
    return bool(re.fullmatch(r"[^\W\d_]+(?:[ '\u2019.-][^\W\d_]+)*", value, re.UNICODE))


def valid_email(value):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value))


def safe(value):
    return html.escape(str(value), quote=True)


conn = sqlite3.connect(DATABASE)
conn.execute("CREATE TABLE IF NOT EXISTS students (name TEXT, email TEXT, course TEXT)")

st.markdown(
    """
    <div class="topbar">
      <div class="brand"><span class="brand-mark">✦</span> lumina <span style="color:#8586aa;font-weight:500">/ student success</span></div>
      <div class="topbar-note">YOUR LEARNING COMMUNITY, IN ONE PLACE</div>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1.08, .92], gap="large", vertical_alignment="center")
with left:
    st.markdown(
        """
        <section class="hero">
          <div class="hero-copy">
            <div class="eyebrow">A brighter way to learn</div>
            <h1 class="hero-title">Make room<br>for your <span class="gradient-text">next.</span></h1>
            <p class="hero-description">
              Find your people, follow your curiosity, and build skills that move you forward.
              Your next chapter starts here.
            </p>
            <div class="hero-pills">
              <span class="hero-pill">✦ Learn at your pace</span>
              <span class="hero-pill">◈ Find your direction</span>
            </div>
          </div>
          <div class="art-stage" aria-hidden="true">
            <div class="art-glow"></div><div class="art-orbit"></div>
            <div class="art-book"><div class="art-page"></div></div>
            <span class="art-spark spark-one">✧</span>
            <span class="art-spark spark-two">✦</span>
            <span class="art-spark spark-three">✧</span>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

with right:
    st.markdown(
        """
        <div class="form-heading">
          <div class="eyebrow">Start something extraordinary</div>
          <h2>Join the community</h2>
          <p>Tell us a little about yourself to get started.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("register", clear_on_submit=True):
        name = st.text_input("✦  Full name", placeholder="e.g. Alex Morgan")
        email = st.text_input("✉  Email address", placeholder="you@example.com")
        course_labels = [f"{icon}   {title}" for icon, title in COURSES]
        course_label = st.radio("Choose your learning path", course_labels, horizontal=True)
        submitted = st.form_submit_button("Create my student profile  →", type="primary", use_container_width=True)

    if submitted:
        clean_name, clean_email = name.strip(), email.strip()
        errors = []
        if not valid_name(clean_name):
            errors.append("Enter a valid name using letters, spaces, apostrophes, or hyphens.")
        if not valid_email(clean_email):
            errors.append("Enter a valid email address.")
        if errors:
            for error in errors:
                st.error(error)
        else:
            course = course_label.split("   ", 1)[-1]
            conn.execute(
                "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
                (clean_name, clean_email, course),
            )
            conn.commit()
            st.session_state["registration_notice"] = clean_name
            st.rerun()

    registration_notice = st.session_state.pop("registration_notice", None)
    if registration_notice:
        st.markdown(
            f'<div class="notice" role="status">✦ &nbsp; Welcome aboard, <strong>{safe(registration_notice)}</strong> — your profile is ready!</div>',
            unsafe_allow_html=True,
        )

students = conn.execute(
    "SELECT rowid, name, email, course FROM students ORDER BY rowid DESC"
).fetchall()
total_students = len(students)
unique_courses = len({row[3] for row in students if row[3]})
popular_course = Counter(row[3] for row in students if row[3]).most_common(1)

st.markdown(
    """
    <div class="dashboard-head">
      <div>
        <div class="eyebrow">Your community at a glance</div>
        <h2>Student dashboard</h2>
        <p>A little progress, every day.</p>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

metric_columns = st.columns(3, gap="medium")
metrics = [
    ("TOTAL STUDENTS", total_students, "✺"),
    ("LEARNING PATHS", unique_courses, "◈"),
    ("TOP COURSE", popular_course[0][0] if popular_course else "—", "✧"),
]
for column, (label, value, icon) in zip(metric_columns, metrics):
    with column:
        st.markdown(
            f'<div class="metric-card"><span class="metric-icon">{icon}</span><div class="metric-label">{safe(label)}</div><div class="metric-value">{safe(value)}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="student-section-title">Recently registered</div>', unsafe_allow_html=True)
editing_id = st.session_state.get("editing_student_id")
delete_id = st.session_state.get("confirm_delete_id")

if not students:
    st.markdown(
        '<div class="empty-state"><div class="empty-icon">✦</div><strong>Your student community starts here</strong><br>Register your first student to see them in this space.</div>',
        unsafe_allow_html=True,
    )
else:
    for student_id, student_name, student_email, student_course in students:
        initials = "".join(part[0] for part in student_name.split()[:2]).upper() or "S"
        with st.container(border=True):
            card_column, edit_column, delete_column = st.columns([7, 1.1, 1.15], vertical_alignment="center")
            with card_column:
                st.markdown(
                    f"""
                    <div class="student-card">
                      <div class="student-avatar">{safe(initials)}</div>
                      <div>
                        <div class="student-name">{safe(student_name)}</div>
                        <div class="student-email">{safe(student_email)}</div>
                        <span class="student-course">{safe(student_course)}</span>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with edit_column:
                if st.button("Edit", key=f"edit_{student_id}", use_container_width=True):
                    st.session_state["editing_student_id"] = student_id
                    st.session_state.pop("confirm_delete_id", None)
                    st.rerun()
            with delete_column:
                if st.button("Delete", key=f"delete_{student_id}", use_container_width=True):
                    st.session_state["confirm_delete_id"] = student_id
                    st.session_state.pop("editing_student_id", None)
                    st.rerun()

        if delete_id == student_id:
            st.warning(f"Delete {student_name}'s student record?")
            confirm_col, cancel_col, _ = st.columns([1, 1, 5])
            with confirm_col:
                if st.button("Yes, delete", key=f"confirm_delete_{student_id}"):
                    conn.execute("DELETE FROM students WHERE rowid = ?", (student_id,))
                    conn.commit()
                    st.session_state.pop("confirm_delete_id", None)
                    st.session_state["student_notice"] = "Student record deleted."
                    st.rerun()
            with cancel_col:
                if st.button("Cancel", key=f"cancel_delete_{student_id}"):
                    st.session_state.pop("confirm_delete_id", None)
                    st.rerun()

        if editing_id == student_id:
            st.markdown('<div class="student-section-title">Update student profile</div>', unsafe_allow_html=True)
            existing_courses = [title for _, title in COURSES]
            if student_course and student_course not in existing_courses:
                existing_courses.append(student_course)
            selected_course = student_course if student_course in existing_courses else existing_courses[0]
            with st.form(f"edit_form_{student_id}"):
                updated_name = st.text_input("✦  Full name", value=student_name, key=f"edit_name_{student_id}")
                updated_email = st.text_input("✉  Email address", value=student_email, key=f"edit_email_{student_id}")
                updated_course = st.selectbox(
                    "Learning path",
                    existing_courses,
                    index=existing_courses.index(selected_course),
                    key=f"edit_course_{student_id}",
                )
                save_edit, cancel_edit = st.columns(2)
                with save_edit:
                    save_clicked = st.form_submit_button("Save changes", type="primary", use_container_width=True)
                with cancel_edit:
                    cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)

            if save_clicked:
                clean_name, clean_email = updated_name.strip(), updated_email.strip()
                errors = []
                if not valid_name(clean_name):
                    errors.append("Enter a valid name using letters, spaces, apostrophes, or hyphens.")
                if not valid_email(clean_email):
                    errors.append("Enter a valid email address.")
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    conn.execute(
                        "UPDATE students SET name = ?, email = ?, course = ? WHERE rowid = ?",
                        (clean_name, clean_email, updated_course, student_id),
                    )
                    conn.commit()
                    st.session_state.pop("editing_student_id", None)
                    st.session_state["student_notice"] = "Student profile updated."
                    st.rerun()
            elif cancel_clicked:
                st.session_state.pop("editing_student_id", None)
                st.rerun()

student_notice = st.session_state.pop("student_notice", None)
if student_notice:
    st.success(student_notice)

st.markdown('<div class="footer-note">MADE FOR CURIOUS MINDS &nbsp;·&nbsp; LUMINA STUDENT SUCCESS</div>', unsafe_allow_html=True)
conn.close()
