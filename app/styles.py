
def load_css():
    import streamlit as st

    st.markdown(
        """
        <style>

        /* =====================================================
           1. TYPOGRAPHY AND GLOBAL VARIABLES
        ===================================================== */

        :root {
            --ink: #243653;
            --ink-soft: #405875;
            --muted: #71859e;

            --blue: #6aa9d1;
            --blue-light: #b9d9e9;
            --pink: #e8b6ce;
            --green: #4c9b85;
            --red: #c16f87;

            --glass: rgba(255, 255, 255, 0.68);
            --line: rgba(255, 255, 255, 0.92);

            --font-system:
                -apple-system,
                BlinkMacSystemFont,
                "SF Pro Display",
                "SF Pro Text",
                "Segoe UI",
                sans-serif;

            --font-serif:
                "New York",
                "Iowan Old Style",
                "Palatino Linotype",
                "Book Antiqua",
                Georgia,
                serif;
        }

        html,
        body,
        [class*="css"] {
            font-family: var(--font-system);
            color: var(--ink);
            -webkit-font-smoothing: antialiased;
            text-rendering: optimizeLegibility;
        }

        h1, h2, h3, h4, h5, h6,
        button,
        input,
        textarea {
            font-family: var(--font-system);
        }


        /* =====================================================
           2. APPLICATION BACKGROUND
        ===================================================== */

        .stApp {
            background:
                radial-gradient(
                    circle at 12% 8%,
                    rgba(248, 211, 229, 0.75),
                    transparent 27%
                ),
                radial-gradient(
                    circle at 88% 4%,
                    rgba(194, 226, 243, 0.82),
                    transparent 29%
                ),
                linear-gradient(
                    135deg,
                    #f8f8fc 0%,
                    #eaf2fb 58%,
                    #f4eaf3 100%
                );
        }

        [data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0);
            height: 2.8rem;
        }

        [data-testid="stToolbar"] {
            right: 1rem;
        }

        .block-container {
            max-width: 1480px;
            padding-top: 1.2rem;
            padding-bottom: 3rem;
        }


        /* =====================================================
           3. SIDEBAR
        ===================================================== */

        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, 0.54);
            border-right: 1px solid rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(24px);
            -webkit-backdrop-filter: blur(24px);
        }

        [data-testid="stSidebar"] > div {
            padding-top: 1.2rem;
        }

        [data-testid="stSidebar"]
        [data-testid="stMarkdownContainer"] p {
            color: #6e849d;
        }

        [data-testid="stSidebar"] .stRadio label {
            font-weight: 600;
            color: #607a95;
        }

        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 0.25rem;
        }

        [data-testid="stSidebar"]
        [role="radiogroup"] label {
            padding: 0.65rem 0.8rem;
            border-radius: 14px;
            transition: all 0.18s ease;
        }

        [data-testid="stSidebar"]
        [role="radiogroup"] label:hover {
            background: rgba(209, 231, 246, 0.7);
        }


        /* =====================================================
           4. HEADINGS AND TEXT
        ===================================================== */

        h1, h2, h3, h4 {
            color: var(--ink);
            letter-spacing: -0.035em;
        }

        p, li {
            color: #627891;
        }

        .eyebrow {
            font-size: 0.68rem;
            letter-spacing: 0.19em;
            text-transform: uppercase;
            font-weight: 800;
            color: #7796b0;
            margin-bottom: 0.35rem;
        }

        .page-title {
            font-size: 1.8rem;
            font-weight: 800;
            letter-spacing: -0.055em;
            margin: 0;
            color: #263b59;
        }

        .topline {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            margin: 0.2rem 0 1.1rem;
        }

        .pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            border: 1px solid white;
            background: rgba(255, 255, 255, 0.58);
            padding: 0.55rem 0.9rem;
            border-radius: 999px;
            color: #6c829a;
            font-size: 0.76rem;
            box-shadow: 0 5px 18px rgba(100, 130, 160, 0.07);
        }


        /* =====================================================
           5. GLASSMORPHISM CARDS
        ===================================================== */

        .glass-card {
            background: linear-gradient(
                145deg,
                rgba(255, 255, 255, 0.82),
                rgba(255, 255, 255, 0.53)
            );

            border: 1px solid rgba(255, 255, 255, 0.96);
            border-radius: 23px;

            box-shadow:
                0 14px 38px rgba(88, 119, 151, 0.10),
                inset 0 1px 0 rgba(255, 255, 255, 0.95);

            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);

            padding: 1.1rem 1.25rem;
        }


        /* =====================================================
           6. HERO SECTION
        ===================================================== */

        .hero-card {
            position: relative;
            overflow: hidden;
            min-height: 245px;
            padding: 1.65rem;

            background: linear-gradient(
                112deg,
                #78a8cb 0%,
                #a5d1df 54%,
                #d8d6ed 100%
            );

            border: 1px solid rgba(255, 255, 255, 0.88);
            border-radius: 27px;

            box-shadow: 0 18px 42px rgba(95, 133, 165, 0.16);
        }

        .hero-card:after {
            content: "";
            position: absolute;

            width: 340px;
            height: 340px;

            right: 0;
            top: -45px;

            border-radius: 50%;

            background: radial-gradient(
                circle,
                rgba(255, 255, 255, 0.58),
                rgba(236, 190, 216, 0.42) 42%,
                transparent 70%
            );

            filter: blur(7px);
        }

        .hero-copy {
            position: relative;
            z-index: 2;
            color: white;
            max-width: 62%;
        }

        .hero-copy .eyebrow {
            color: rgba(255, 255, 255, 0.82);
        }

        .hero-copy h2 {
            font-size: clamp(1.7rem, 3vw, 2.35rem);
            line-height: 1.12;
            color: white;
            margin: 0.55rem 0 0.65rem;
            font-weight: 800;
            letter-spacing: -0.05em;
        }

        .hero-copy p {
            color: rgba(255, 255, 255, 0.9);
            font-size: 0.9rem;
            max-width: 520px;
        }

        .hero-orbit {
            position: absolute;
            right: 6%;
            bottom: -65px;

            width: 245px;
            height: 245px;

            border-radius: 50%;

            background: radial-gradient(
                circle,
                #263d5d 0 10%,
                #dcebf2 11% 14%,
                #5c82aa 15% 26%,
                #263d5d 27% 31%,
                #a6cbdc 32% 45%,
                #e8b8cf 46% 49%,
                #7199bd 50% 68%,
                #e1edf3 69% 71%,
                #567fa7 72%
            );

            box-shadow: 0 22px 45px rgba(35, 64, 97, 0.3);
            transform: rotate(-18deg);
            opacity: 0.92;
        }


        /* =====================================================
           7. OVERVIEW STATISTICS
        ===================================================== */

        .stat-card {
            min-height: 112px;
        }

        .stat-label {
            font-size: 0.78rem;
            color: #8295aa;
        }

        .stat-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #293f5e;
            letter-spacing: -0.05em;
            margin: 0.32rem 0 0.1rem;
        }

        .stat-note {
            font-size: 0.72rem;
            color: #659b91;
        }


        /* =====================================================
           8. SECTION HEADINGS
        ===================================================== */

        .section-title {
            font-size: 1.06rem;
            font-weight: 800;
            color: #2b405e;
            margin: 0.35rem 0 0.2rem;
        }

        .section-sub {
            font-size: 0.78rem;
            color: #8497ab;
            margin-bottom: 0.8rem;
        }


        /* =====================================================
           9. SENTIMENT RESULT CARDS
        ===================================================== */

        .result-card {
            border-radius: 20px;
            padding: 1.3rem;

            border: 1px solid rgba(255, 255, 255, 0.95);

            background: linear-gradient(
                145deg,
                rgba(255, 255, 255, 0.91),
                rgba(255, 255, 255, 0.61)
            );

            box-shadow: 0 12px 30px rgba(88, 119, 151, 0.09);
        }

        .result-model {
            font-size: 0.95rem;
            text-transform: uppercase;
            letter-spacing: 0.15em;
            color: #718ba3;
            font-weight: 900;
            margin-bottom: 0.45rem;
        }

        .result-label {
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: -0.05em;
            margin: 0.35rem 0;
            color: #2a405f;
        }

        .sentiment-positive {
            color: #4c9b85 !important;
        }

        .sentiment-negative {
            color: #c16f87 !important;
        }


        /* =====================================================
           10. PREDICTION COMPARISON STATUS
        ===================================================== */

        .status-good {
            background: rgba(218, 242, 231, 0.85);
            border: 1px solid #d1ecdf;
            color: #478c78;
            border-radius: 14px;
            padding: 0.85rem 1rem;
            font-weight: 700;
        }

        .status-different {
            background: rgba(251, 231, 235, 0.88);
            border: 1px solid #f3d7df;
            color: #b86c83;
            border-radius: 14px;
            padding: 0.85rem 1rem;
            font-weight: 700;
        }

        .small-note {
            font-size: 0.73rem;
            color: #8295aa;
            line-height: 1.55;
        }


        /* =====================================================
           11. BUTTONS
        ===================================================== */

        div.stButton > button {
            border: 0;
            border-radius: 14px;
            padding: 0.62rem 1.1rem;

            font-family: var(--font-system);
            font-weight: 800;
            color: white;

            background: linear-gradient(
                135deg,
                #6da9ce,
                #8d9dcc
            );

            box-shadow: 0 8px 18px rgba(103, 151, 192, 0.25);
            transition: all 0.18s ease;
        }

        div.stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 22px rgba(103, 151, 192, 0.32);
            color: white;
        }


        /* =====================================================
           12. REVIEW INPUT
        ===================================================== */

        div[data-testid="stTextArea"] textarea {
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid white;
            border-radius: 16px;
            color: #334b69;
            font-family: var(--font-system);
        }

        div[data-testid="stTextArea"] textarea:focus {
            border-color: #9fc8e1;
            box-shadow: 0 0 0 2px rgba(127, 180, 211, 0.18);
        }


        /* =====================================================
           13. METRICS AND TABLES
        ===================================================== */

        div[data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.54);
            padding: 0.8rem 1rem;
            border-radius: 17px;
            border: 1px solid white;
        }

        div[data-testid="stMetricLabel"] {
            color: #8094a9;
        }

        hr {
            border-color: rgba(255, 255, 255, 0.8);
        }


        /* =====================================================
           14. EDITORIAL TYPOGRAPHY
        ===================================================== */

        .editorial-text {
            font-family: var(--font-serif);
            font-size: 1.45rem;
            font-style: italic;
            line-height: 1.3;
            color: #344b69;
        }


        /* =====================================================
           15. FOOTER
        ===================================================== */

        footer {
            visibility: hidden;
        }


        /* =====================================================
           16. RESPONSIVE LAYOUT
        ===================================================== */

        @media (max-width: 760px) {

            .hero-copy {
                max-width: 100%;
            }

            .hero-orbit {
                opacity: 0.23;
                right: -50px;
            }

            .topline {
                align-items: flex-start;
                flex-direction: column;
            }

            .result-card {
                padding: 1rem;
            }

            .result-model {
                font-size: 0.85rem;
            }
        }

        </style>
        """,
        unsafe_allow_html=True
    )
