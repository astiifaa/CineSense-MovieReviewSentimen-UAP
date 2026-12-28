"""
CineSense deployment model loader and inference utilities.

Expected project layout:
CineSense/
  app/model_loader.py
  models/lstm/lstm_model.keras
  models/lstm/lstm_tokenizer.pkl
  models/lstm/lstm_config.json
  models/bert/config.json
  models/bert/model.safetensors
  models/bert/tokenizer.json
  models/bert/tokenizer_config.json
  models/bert/vocab.txt

This module performs inference only. It never trains or updates model weights.
"""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import streamlit as st


# app/model_loader.py -> project root is the parent of app/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LSTM_DIR = PROJECT_ROOT / "models" / "lstm"
BERT_DIR = PROJECT_ROOT / "models" / "bert"

LSTM_MODEL_PATH = LSTM_DIR / "lstm_model.keras"
LSTM_TOKENIZER_PATH = LSTM_DIR / "lstm_tokenizer.pkl"
LSTM_CONFIG_PATH = LSTM_DIR / "lstm_config.json"

BERT_CONFIG_PATH = BERT_DIR / "config.json"
BERT_MODEL_PATH = BERT_DIR / "model.safetensors"
BERT_TOKENIZER_JSON_PATH = BERT_DIR / "tokenizer.json"
BERT_TOKENIZER_CONFIG_PATH = BERT_DIR / "tokenizer_config.json"
BERT_VOCAB_PATH = BERT_DIR / "vocab.txt"

EXPECTED_LSTM_LENGTH = 600
EXPECTED_LSTM_VOCAB_SIZE = 30000
EXPECTED_BERT_LENGTH = 128
EXPECTED_BERT_VOCAB_SIZE = 30522
CLASS_NAMES = {0: "Negative", 1: "Positive"}


def _require_files(paths: list[Path]) -> None:
    """Fail early with exact missing paths; do not silently fall back elsewhere."""
    missing = [path for path in paths if not path.is_file()]
    if missing:
        details = "\n".join(f"- {path}" for path in missing)
        raise FileNotFoundError(
            "Deployment artifact tidak ditemukan. Periksa lokasi file berikut:\n"
            f"{details}"
        )


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        value = json.load(file)
    if not isinstance(value, dict):
        raise ValueError(f"Konfigurasi harus berupa JSON object: {path}")
    return value


def validate_review_text(review: str) -> str:
    """
    Validate user input without changing its wording, casing, negations, or punctuation.
    Only leading/trailing whitespace is removed.
    """
    if not isinstance(review, str):
        raise TypeError("Review harus berupa teks/string.")

    cleaned_for_validation = review.strip()
    if not cleaned_for_validation:
        raise ValueError("Review tidak boleh kosong atau hanya berisi spasi.")

    # Return the trimmed text; do not lowercase or remove negation words.
    return cleaned_for_validation


def _validate_configs() -> tuple[dict[str, Any], dict[str, Any]]:
    _require_files([
        LSTM_CONFIG_PATH,
        BERT_CONFIG_PATH,
        BERT_MODEL_PATH,
        BERT_TOKENIZER_JSON_PATH,
        BERT_TOKENIZER_CONFIG_PATH,
        BERT_VOCAB_PATH,
    ])

    lstm_config = _read_json(LSTM_CONFIG_PATH)
    bert_config = _read_json(BERT_CONFIG_PATH)

    expected_lstm = {
        "vocab_size": EXPECTED_LSTM_VOCAB_SIZE,
        "max_sequence_length": EXPECTED_LSTM_LENGTH,
        "padding": "post",
        "truncating": "post",
        "output_units": 1,
        "output_activation": "sigmoid",
    }
    for key, expected in expected_lstm.items():
        actual = lstm_config.get(key)
        if actual != expected:
            raise ValueError(
                f"Konfigurasi LSTM tidak sesuai untuk '{key}'. "
                f"Diharapkan {expected!r}, ditemukan {actual!r}."
            )

    # BERT configuration validation (strict mapping, matching the user's
    # verified 6.3 correction).
    if bert_config.get("model_type") != "bert":
        raise ValueError("models/bert/config.json bukan konfigurasi BERT.")

    if int(bert_config.get("vocab_size", -1)) != EXPECTED_BERT_VOCAB_SIZE:
        raise ValueError("Vocabulary BERT tidak sesuai (harus 30522).")

    id2label = bert_config.get("id2label", {})
    expected_id2label = {"0": "Negative", "1": "Positive"}

    if id2label != expected_id2label:
        raise ValueError(
            "Pemetaan label BERT tidak sesuai. "
            f"Diharapkan {expected_id2label}, ditemukan {id2label}."
        )

    if len(id2label) != 2:
        raise ValueError("BERT harus memiliki tepat dua label.")

    return lstm_config, bert_config


@st.cache_resource(show_spinner="Memuat model LSTM dan BERT satu kali...")
def load_models() -> dict[str, Any]:
    """
    Load both deployment models and tokenizers once per Streamlit process.
    Streamlit cache_resource retains the loaded objects across reruns.
    """
    _require_files([
        LSTM_MODEL_PATH,
        LSTM_TOKENIZER_PATH,
        LSTM_CONFIG_PATH,
        BERT_CONFIG_PATH,
        BERT_MODEL_PATH,
        BERT_TOKENIZER_JSON_PATH,
        BERT_TOKENIZER_CONFIG_PATH,
        BERT_VOCAB_PATH,
    ])

    lstm_config, bert_config = _validate_configs()

    # Imports are intentionally inside the loader so importing helper functions
    # does not initialize both ML frameworks before the models are requested.
    try:
        import tensorflow as tf
    except Exception as exc:
        raise RuntimeError(
            "TensorFlow gagal diimpor. Pastikan terminal memakai .venv CineSense "
            "dan TensorFlow 2.15.1 tersedia."
        ) from exc

    try:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except Exception as exc:
        raise RuntimeError(
            "PyTorch/Transformers gagal diimpor. Periksa versi package pada .venv "
            "dan jangan mengganti checkpoint model."
        ) from exc

    # LSTM: load model without compiling; deployment does not need optimizer/loss.
    try:
        lstm_model = tf.keras.models.load_model(
            str(LSTM_MODEL_PATH),
            compile=False,
        )
    except Exception as exc:
        raise RuntimeError(
            "Model LSTM gagal dimuat dari models/lstm/lstm_model.keras. "
            "Periksa kompatibilitas TensorFlow/Keras."
        ) from exc

    # This pickle is a trusted project artifact. Never load pickle files from
    # unknown or untrusted sources.
    try:
        with LSTM_TOKENIZER_PATH.open("rb") as file:
            lstm_tokenizer = pickle.load(file)
    except Exception as exc:
        raise RuntimeError(
            "Tokenizer LSTM gagal dibaca dari models/lstm/lstm_tokenizer.pkl."
        ) from exc

    if not hasattr(lstm_tokenizer, "texts_to_sequences"):
        raise TypeError(
            "Objek lstm_tokenizer.pkl bukan Keras Tokenizer yang kompatibel."
        )
    if not hasattr(lstm_tokenizer, "word_index"):
        raise TypeError("Tokenizer LSTM tidak memiliki word_index.")
    if len(lstm_tokenizer.word_index) == 0:
        raise ValueError("Vocabulary tokenizer LSTM kosong.")

    if tuple(lstm_model.input_shape[1:]) != (EXPECTED_LSTM_LENGTH,):
        raise ValueError(
            f"Input model LSTM tidak sesuai: {lstm_model.input_shape}. "
            f"Expected (None, {EXPECTED_LSTM_LENGTH})."
        )
    if int(lstm_model.output_shape[-1]) != 1:
        raise ValueError("Output model LSTM harus satu sigmoid probability.")

    # BERT: load strictly from the local deployment directory; no network fallback.
    try:
        bert_tokenizer = AutoTokenizer.from_pretrained(
            str(BERT_DIR),
            local_files_only=True,
            use_fast=True,
        )
        bert_model = AutoModelForSequenceClassification.from_pretrained(
            str(BERT_DIR),
            local_files_only=True,
            use_safetensors=True,
        )
    except Exception as exc:
        raise RuntimeError(
            "BERT/tokenizer gagal dimuat dari models/bert. "
            "Loading dikunci ke file lokal (local_files_only=True). "
            "Periksa config.json, model.safetensors, tokenizer.json, "
            "tokenizer_config.json, vocab.txt, serta kompatibilitas Transformers."
        ) from exc

    if bert_tokenizer.vocab_size != EXPECTED_BERT_VOCAB_SIZE:
        raise ValueError(
            f"Vocabulary tokenizer BERT tidak sesuai: {bert_tokenizer.vocab_size}."
        )
    if bert_model.config.num_labels != 2:
        raise ValueError("BERT yang dimuat bukan model klasifikasi dua kelas.")

    # Use CPU for predictable compatibility with the existing CPU-based project.
    # If CUDA is available, PyTorch may use it; TensorFlow LSTM remains independent.
    bert_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    bert_model.to(bert_device)
    bert_model.eval()

    return {
        "lstm_model": lstm_model,
        "lstm_tokenizer": lstm_tokenizer,
        "lstm_config": lstm_config,
        "bert_model": bert_model,
        "bert_tokenizer": bert_tokenizer,
        "bert_config": bert_config,
        "bert_device": bert_device,
        "tensorflow_version": tf.__version__,
        "torch_version": torch.__version__,
    }


def preprocess_lstm(review: str, models: dict[str, Any]) -> dict[str, Any]:
    """Apply the original fitted Keras tokenizer and post-padding/post-truncation."""
    text = validate_review_text(review)

    from tensorflow.keras.preprocessing.sequence import pad_sequences

    tokenizer = models["lstm_tokenizer"]
    config = models["lstm_config"]
    max_length = int(config["max_sequence_length"])

    sequences = tokenizer.texts_to_sequences([text])
    sequence = sequences[0] if sequences else []

    original_token_count = len(sequence)
    truncated = original_token_count > max_length
    retained_count = min(original_token_count, max_length)

    padded = pad_sequences(
        [sequence],
        maxlen=max_length,
        padding="post",
        truncating="post",
        value=int(config.get("padding_value", 0)),
        dtype="int32",
    )

    return {
        "input_ids": padded,
        "original_token_count": original_token_count,
        "retained_token_count": retained_count,
        "truncated": truncated,
        "max_length": max_length,
        "all_tokens_out_of_vocabulary": original_token_count == 0,
    }


def preprocess_bert(review: str, models: dict[str, Any]) -> dict[str, Any]:
    """Apply the saved local BERT tokenizer with right truncation and fixed length 128."""
    text = validate_review_text(review)

    tokenizer = models["bert_tokenizer"]
    max_length = EXPECTED_BERT_LENGTH

    # Count WordPiece tokens without calling the tokenizer's model-input
    # preparation path. This avoids the misleading 512-token warning from
    # tokenizer.model_max_length; deployment still truncates at 128 explicitly.
    # For one BERT sequence, [CLS] and [SEP] add two special tokens.
    original_token_count = len(tokenizer.tokenize(text)) + 2
    truncated = original_token_count > max_length
    retained_count = min(original_token_count, max_length)

    encoded = tokenizer(
        text,
        add_special_tokens=True,
        truncation=True,
        max_length=max_length,
        padding="max_length",
        return_attention_mask=True,
        return_tensors="pt",
    )

    device = models["bert_device"]
    encoded = {key: value.to(device) for key, value in encoded.items()}

    return {
        "model_inputs": encoded,
        "original_token_count": original_token_count,
        "retained_token_count": retained_count,
        "truncated": truncated,
        "max_length": max_length,
    }


def predict_lstm(review: str, models: dict[str, Any]) -> dict[str, Any]:
    """Return LSTM sentiment probabilities for one review."""
    prepared = preprocess_lstm(review, models)
    prediction = models["lstm_model"].predict(
        prepared["input_ids"],
        verbose=0,
    )
    positive_probability = float(np.asarray(prediction).reshape(-1)[0])

    if not np.isfinite(positive_probability):
        raise ValueError("LSTM menghasilkan probability yang bukan angka finite.")

    positive_probability = float(np.clip(positive_probability, 0.0, 1.0))
    negative_probability = 1.0 - positive_probability
    predicted_label = 1 if positive_probability >= float(
        models["lstm_config"].get("threshold", 0.5)
    ) else 0

    return {
        "model": "LSTM",
        "predicted_label": predicted_label,
        "predicted_class": CLASS_NAMES[predicted_label],
        "negative_probability": negative_probability,
        "positive_probability": positive_probability,
        "confidence": max(negative_probability, positive_probability),
        "preprocessing": {
            key: value
            for key, value in prepared.items()
            if key != "input_ids"
        },
    }


def predict_bert(review: str, models: dict[str, Any]) -> dict[str, Any]:
    """Return BERT softmax probabilities for one review."""
    import torch

    prepared = preprocess_bert(review, models)
    model = models["bert_model"]
    model.eval()

    with torch.inference_mode():
        outputs = model(**prepared["model_inputs"])
        probabilities = torch.softmax(outputs.logits, dim=-1)[0]

    negative_probability = float(probabilities[0].item())
    positive_probability = float(probabilities[1].item())

    if not np.isfinite([negative_probability, positive_probability]).all():
        raise ValueError("BERT menghasilkan probability yang bukan angka finite.")

    predicted_label = int(torch.argmax(probabilities).item())

    return {
        "model": "BERT",
        "predicted_label": predicted_label,
        "predicted_class": CLASS_NAMES[predicted_label],
        "negative_probability": negative_probability,
        "positive_probability": positive_probability,
        "confidence": max(negative_probability, positive_probability),
        "preprocessing": {
            key: value
            for key, value in prepared.items()
            if key != "model_inputs"
        },
    }


def predict_both(review: str, models: dict[str, Any]) -> dict[str, Any]:
    """Run both independent inference pipelines on the same validated review."""
    text = validate_review_text(review)
    return {
        "review": text,
        "lstm": predict_lstm(text, models),
        "bert": predict_bert(text, models),
    }
