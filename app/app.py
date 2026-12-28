from __future__ import annotations

import sys
import traceback
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# Ensure "python -m streamlit run app/app.py" and "streamlit run app/app.py"
# both resolve the project package from the CineSense root.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from styles import load_css
from model_loader import (
    load_models,
    predict_both,
    validate_review_text,
)

st.set_page_config(
    page_title="CineSense | Movie Review Sentiment",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css()

# ---------------------------------------------------------------------
# EXPERIMENT RESULTS
# These are fixed experiment results from Modules 3, 4, and 5.
# They are not calculated from the current session's user reviews.
# ---------------------------------------------------------------------
PERFORMANCE_PATH = PROJECT_ROOT / "results" / "dashboard" / "model_performance_summary.csv"
CLASS_METRICS_PATH = PROJECT_ROOT / "results" / "dashboard" / "class_f1_summary.csv"

if not PERFORMANCE_PATH.is_file() or not CLASS_METRICS_PATH.is_file():
    st.error(
        "File ringkasan metrik dashboard tidak ditemukan. "
        "Pastikan folder results/dashboard dari paket Modul 6.5–6.6 sudah disalin."
    )
    st.stop()

PERFORMANCE = pd.read_csv(PERFORMANCE_PATH)
CLASS_METRICS = pd.read_csv(CLASS_METRICS_PATH)

required_performance_columns = {
    "Model",
    "Module",
    "Accuracy",
    "Precision",
    "Recall",
    "F1-score",
    "Test samples",
    "Evaluation"
}
required_class_columns = {"Model", "Negative F1", "Positive F1"}

if not required_performance_columns.issubset(PERFORMANCE.columns):
    st.error("Kolom model_performance_summary.csv tidak lengkap.")
    st.stop()
if not required_class_columns.issubset(CLASS_METRICS.columns):
    st.error("Kolom class_f1_summary.csv tidak lengkap.")
    st.stop()
if PERFORMANCE.empty or CLASS_METRICS.empty:
    st.error("File ringkasan metrik dashboard kosong.")
    st.stop()


TOTAL_DATASET = 49578
TRAINING_SAMPLES = 19921
VALIDATION_SAMPLES = 4981
TEST_SAMPLES = 24676
LABELS = {0: "Negative", 1: "Positive"}


def glass_card(title: str, value: str, note: str) -> str:
    return f"""
    <div class="glass-card stat-card">
      <div class="stat-label">{title}</div>
      <div class="stat-value">{value}</div>
      <div class="stat-note">{note}</div>
    </div>
    """


def render_topline(section: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="topline">
          <div>
            <div class="eyebrow">CINESENSE / {section.upper()}</div>
            <div class="page-title">{section}</div>
            <div class="small-note">{subtitle}</div>
          </div>
          <div class="pill">✦ &nbsp; LSTM + BERT inference</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero-card">
          <div class="hero-copy">
            <div class="eyebrow">YOUR PERSONAL MOVIE SPACE</div>
            <h2>Stories leave a feeling.<br>We make it measurable.</h2>
            <p>
              CineSense analyzes the sentiment behind movie reviews using
              two deep-learning models: LSTM and BERT.
            </p>
          </div>
          <div class="hero-orbit"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_prediction_card(result: dict, accent: str) -> None:
    sentiment = result["predicted_class"]
    sentiment_class = "sentiment-positive" if sentiment == "Positive" else "sentiment-negative"
    prep = result["preprocessing"]
    st.markdown(
        f"""
        <div class="result-card">
          <div class="result-model">{result['model']} MODEL</div>
          <div class="result-label {sentiment_class}">{sentiment}</div>
          <div style="font-size:.78rem;color:#8295aa;margin-bottom:.35rem;">
            Confidence · {result['confidence'] * 100:.2f}%
          </div>
          <div style="height:8px;background:#e8eef4;border-radius:99px;overflow:hidden;margin:.4rem 0 .85rem;">
            <div style="width:{result['confidence'] * 100:.2f}%;height:100%;background:{accent};border-radius:99px;"></div>
          </div>
          <div style="display:flex;justify-content:space-between;font-size:.72rem;color:#7c91a8;">
            <span>Negative {result['negative_probability'] * 100:.2f}%</span>
            <span>Positive {result['positive_probability'] * 100:.2f}%</span>
          </div>
          <div style="border-top:1px solid #e8edf2;margin-top:.8rem;padding-top:.65rem;font-size:.7rem;color:#8497aa;">
            Tokens retained: {prep['retained_token_count']} / {prep['original_token_count']}
            · Limit: {prep['max_length']}
            · Truncated: {"Yes" if prep['truncated'] else "No"}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_comparison(result: dict) -> None:
    lstm_result = result["lstm"]
    bert_result = result["bert"]
    agree = lstm_result["predicted_label"] == bert_result["predicted_label"]

    left, right = st.columns(2, gap="medium")
    with left:
        render_prediction_card(lstm_result, "#79b8d4")
    with right:
        render_prediction_card(bert_result, "#d99bb9")

    st.write("")
    if agree:
        st.markdown(
            """
            <div class="status-good">
              Predictions agree · Kedua model menghasilkan kelas sentimen yang sama.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="status-different">
              Predictions differ · LSTM dan BERT memberikan kelas sentimen yang berbeda.
              Periksa kedua probabilitas; jangan memilih hasil hanya berdasarkan confidence.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.caption(
        "Confidence adalah probabilitas kelas prediksi dari model, bukan jaminan kebenaran "
        "dan bukan nilai accuracy model."
    )


def render_metric_chart() -> None:
    chart_df = PERFORMANCE.copy()
    metric_columns = ["Accuracy", "Precision", "Recall", "F1-score"]
    x = range(len(chart_df))
    width = 0.19

    fig, ax = plt.subplots(figsize=(12, 4.8))
    colors = ["#75abc9", "#d8a2bd", "#8e9ecb", "#9fc9c7"]
    for index, metric in enumerate(metric_columns):
        positions = [value + (index - 1.5) * width for value in x]
        ax.bar(
            positions,
            chart_df[metric] * 100,
            width=width,
            label=metric,
            color=colors[index],
            edgecolor="white",
            linewidth=0.8,
        )

    ax.set_xticks(list(x))
    ax.set_xticklabels(
        ["Baseline\nM3", "LSTM\nM4", "BERT\nM4", "BERT\nM5"],
        color="#536b86",
        fontsize=9,
    )
    ax.set_ylabel("Score (%)", color="#71859e")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#dce6ee")
    ax.tick_params(axis="y", colors="#8295aa")
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.16))
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def render_class_f1_chart() -> None:
    data = CLASS_METRICS
    fig, ax = plt.subplots(figsize=(10, 3.8))
    positions = range(len(data))
    width = 0.34
    ax.bar(
        [p - width / 2 for p in positions],
        data["Negative F1"] * 100,
        width,
        label="Negative F1",
        color="#7baed0",
    )
    ax.bar(
        [p + width / 2 for p in positions],
        data["Positive F1"] * 100,
        width,
        label="Positive F1",
        color="#dba4bf",
    )
    ax.set_xticks(list(positions))
    ax.set_xticklabels(["Baseline M3", "LSTM M4", "BERT M4", "BERT M5"], color="#536b86")
    ax.set_ylim(0, 100)
    ax.set_ylabel("F1-score (%)", color="#71859e")
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#dce6ee")
    ax.tick_params(axis="y", colors="#8295aa")
    ax.legend(frameon=False, ncol=2)
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def save_history(result: dict) -> None:
    row = {
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Review": result["review"],
        "LSTM": result["lstm"]["predicted_class"],
        "LSTM confidence": result["lstm"]["confidence"],
        "BERT": result["bert"]["predicted_class"],
        "BERT confidence": result["bert"]["confidence"],
        "Agreement": (
            "Agree"
            if result["lstm"]["predicted_label"] == result["bert"]["predicted_label"]
            else "Differ"
        ),
    }
    st.session_state.analysis_history.insert(0, row)
    # Keep this browser session lightweight.
    st.session_state.analysis_history = st.session_state.analysis_history[:50]


# ---------------------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------------------
if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "models_ready" not in st.session_state:
    st.session_state.models_ready = False


# ---------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="text-align:center;padding:.2rem 0 1rem;">
          <div style="font-size:2rem;color:#5797bf;font-weight:900;">✦</div>
          <div style="font-size:.68rem;letter-spacing:.18em;color:#7c95ad;font-weight:800;">CINESENSE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Sentiment Lab", "Model Performance", "Session History", "About"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown(
        """
        <div class="small-note">
          <b>Deployment models</b><br>
          LSTM · Keras<br>
          BERT · PyTorch<br><br>
          <b>Sentiment labels</b><br>
          Negative · Positive
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.models_ready:
        st.success("Models loaded in session cache")
    else:
        st.info("Models load when the first analysis is run.")


# ---------------------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------------------
if page == "Overview":
    render_topline("Overview", "A clear view of CineSense experiments and the deployed inference pipeline.")
    render_hero()
    st.write("")
    cols = st.columns(3, gap="medium")
    with cols[0]:
        st.markdown(glass_card("Dataset reviews", f"{TOTAL_DATASET:,}", "Train + validation + test"), unsafe_allow_html=True)
    with cols[1]:
        st.markdown(glass_card("Deployment models", "02", "LSTM · BERT"), unsafe_allow_html=True)
    with cols[2]:
        st.markdown(glass_card("Sentiment classes", "02", "Negative · Positive"), unsafe_allow_html=True)

    st.markdown('<div class="section-title">Experiment snapshot</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Test metrics from the completed CineSense experiments. These are offline evaluation results, not live-session predictions.</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        PERFORMANCE[
    [
        "Model",
        "Module",
        "Accuracy",
        "F1-score",
        "Test samples",
        "Evaluation"
    ]
]
        .style.format({"Accuracy": "{:.2%}", "F1-score": "{:.2%}", "Test samples": "{:,}"}),
        use_container_width=True,
        hide_index=True,
    )
    st.markdown(
        """
        <div class="glass-card">
          <div class="eyebrow">A NOTE FOR TODAY</div>
          <div style="font-family:'Playfair Display',Georgia,serif;font-style:italic;font-size:1.5rem;color:#314762;line-height:1.2;">
            Every review carries a point of view.
          </div>
          <p style="font-size:.82rem;margin:.5rem 0 0;">
            CineSense compares two model predictions while keeping their confidence scores
            and preprocessing limits visible.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# SENTIMENT LAB
# ---------------------------------------------------------------------
elif page == "Sentiment Lab":
    render_topline("Sentiment Lab", "Paste one movie review and compare LSTM and BERT predictions.")
    st.markdown(
        """
        <div class="glass-card">
          <div class="eyebrow">DUAL MODEL INFERENCE</div>
          <div class="section-title">Analyze a movie review</div>
          <div class="small-note">
            The review is sent to both deployed models. Each model uses its own saved tokenizer
            and sequence-length configuration.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    review_text = st.text_area(
        "Movie review",
        height=175,
        placeholder="Write or paste an English movie review here...",
        help="Input is not lowercased or stripped of negation words. Only leading/trailing whitespace is removed.",
        key="review_input",
    )
    char_count = len(review_text)
    st.caption(f"{char_count:,} characters · Input must contain non-whitespace text.")
    analyze_clicked = st.button(
        "Analyze Sentiment",
        type="primary",
        use_container_width=False,
    )

    if analyze_clicked:
        try:
            validated_review = validate_review_text(review_text)
        except (TypeError, ValueError) as exc:
            st.error(str(exc))
        else:
            try:
                with st.spinner("Loading cached models and analyzing the review..."):
                    models = load_models()
                    st.session_state.models_ready = True
                    result = predict_both(validated_review, models)
                st.session_state.last_result = result
                save_history(result)
                st.success("Analysis completed.")
            except Exception as exc:
                st.error("Inference gagal dijalankan. Tidak ada model yang dilatih atau diperbarui.")
                with st.expander("Technical error details"):
                    st.code(f"{type(exc).__name__}: {exc}")
                    st.code(traceback.format_exc())

    if st.session_state.last_result is not None:
        st.markdown('<div class="section-title">Prediction Results</div>', unsafe_allow_html=True)
        render_result_comparison(st.session_state.last_result)

        with st.expander("Review preprocessing details"):
            detail = st.session_state.last_result
            st.write("Input review:", detail["review"])
            detail_rows = []
            for model_key in ["lstm", "bert"]:
                prep = detail[model_key]["preprocessing"]
                detail_rows.append({
                    "Model": model_key.upper(),
                    "Original tokens": prep["original_token_count"],
                    "Retained tokens": prep["retained_token_count"],
                    "Maximum length": prep["max_length"],
                    "Truncated": prep["truncated"],
                })
            st.dataframe(pd.DataFrame(detail_rows), use_container_width=True, hide_index=True)

    st.markdown(
        """
        <div class="small-note">
          Confidence is the probability assigned to the predicted class. It is not a calibrated
          guarantee, not the model's test accuracy, and should not be interpreted as certainty.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# MODEL PERFORMANCE
# ---------------------------------------------------------------------
elif page == "Model Performance":
    render_topline("Model Performance", "Offline test evaluation across CineSense model experiments.")
    st.markdown(
        """
        <div class="glass-card">
          <div class="eyebrow">EXPERIMENTAL EVALUATION</div>
          <div class="section-title">Performance comparison</div>
          <div class="small-note">
            Metrics below are taken from saved Module 3, Module 4, and Module 5 experiment outputs.
            They are not recalculated from dashboard session reviews.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    render_metric_chart()
    st.markdown('<div class="section-title">Class-level F1 comparison</div>', unsafe_allow_html=True)
    render_class_f1_chart()

    st.markdown('<div class="section-title">Evaluation details</div>', unsafe_allow_html=True)
    st.dataframe(
        PERFORMANCE[
            [
                "Model",
                "Module",
                "Accuracy",
                "Precision",
                "Recall",
                "F1-score",
                "Test samples",
                "Evaluation"
            ]
        ].style.format({
            "Accuracy": "{:.2%}",
            "Precision": "{:.2%}",
            "Recall": "{:.2%}",
            "F1-score": "{:.2%}",
            "Test samples": "{:,}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "The deployed BERT model in this dashboard is loaded from models/bert (Module 4). "
        "The Module 5 BERT row is shown separately as an experiment and is not the active "
        "inference checkpoint."
    )


# ---------------------------------------------------------------------
# SESSION HISTORY
# ---------------------------------------------------------------------
elif page == "Session History":
    render_topline("Session History", "Recent analyses stored only in this active Streamlit session.")
    history = st.session_state.analysis_history
    if not history:
        st.markdown(
            """
            <div class="glass-card">
              <div class="section-title">No reviews analyzed yet</div>
              <div class="small-note">Run an analysis in Sentiment Lab. Its result will appear here while this session remains active.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(f'<div class="section-title">{len(history)} recent analyses</div>', unsafe_allow_html=True)
        history_df = pd.DataFrame(history)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        if st.button("Clear session history"):
            st.session_state.analysis_history = []
            st.session_state.last_result = None
            st.rerun()
        st.caption("History is held in Streamlit session state. It is not saved to a database or shared across users.")


# ---------------------------------------------------------------------
# ABOUT
# ---------------------------------------------------------------------
elif page == "About":
    render_topline("About CineSense", "Project scope, dataset, model architecture, and interpretation boundaries.")
    st.markdown(
        """
        <div class="glass-card">
          <div class="eyebrow">CINESENSE</div>
          <div style="font-size:1.5rem;font-weight:800;letter-spacing:-.04em;color:#2a405e;">
            AI-powered Movie Review Sentiment Analysis
          </div>
          <p>
            CineSense classifies movie reviews into two sentiment classes:
            Negative and Positive. The dashboard compares an LSTM model and a fine-tuned
            BERT model using their independent inference pipelines.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown('<div class="glass-card"><div class="section-title">Dataset overview</div></div>', unsafe_allow_html=True)
        st.metric("Total reviews", f"{TOTAL_DATASET:,}")
        st.metric("Training split", f"{TRAINING_SAMPLES:,}")
        st.metric("Validation split", f"{VALIDATION_SAMPLES:,}")
        st.metric("Official test split", f"{TEST_SAMPLES:,}")
        st.caption("Labels: 0 = Negative, 1 = Positive. The dataset has two sentiment classes; no Neutral class is predicted.")
    with right:
        st.markdown('<div class="glass-card"><div class="section-title">Deployment architectures</div></div>', unsafe_allow_html=True)
        st.markdown(
            """
            **LSTM · TensorFlow / Keras**
            - Keras Tokenizer, vocabulary 30,000
            - Sequence length 600
            - Post-padding and post-truncation
            - Sigmoid output for binary sentiment

            **BERT · PyTorch / Transformers**
            - `bert-base-uncased` fine-tuned for two labels
            - Vocabulary 30,522
            - Sequence length 128
            - WordPiece tokenization, attention mask, softmax output
            """
        )
    st.markdown('<div class="section-title">Important interpretation notes</div>', unsafe_allow_html=True)
    st.markdown(
        """
        - Prediction confidence is not the same as model accuracy.
        - A disagreement means the models assigned different classes to the same review.
        - Long reviews may be truncated at each model's configured maximum length.
        - The dashboard does not retrain models, update weights, or persist user reviews to a database.
        - The deployed models are local artifacts under `models/lstm/` and `models/bert/`.
        """
    )

st.markdown(
    """
    <div style="text-align:center;padding:2rem .5rem 0;color:#91a2b4;font-size:.68rem;letter-spacing:.06em;">
      CINESENSE · MOVIE REVIEW SENTIMENT ANALYSIS · LOCAL INFERENCE
    </div>
    """,
    unsafe_allow_html=True,
)
