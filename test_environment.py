
import sys
import numpy as np
import pandas as pd
import sklearn
import tensorflow as tf
import transformers
import streamlit as st
import matplotlib
import seaborn as sns

from transformers import (
    BertTokenizer,
    TFBertForSequenceClassification
)

print("=" * 55)
print("CINESENSE ENVIRONMENT CHECK")
print("=" * 55)

print("Python       :", sys.version.split()[0])
print("Executable   :", sys.executable)
print("NumPy        :", np.__version__)
print("Pandas       :", pd.__version__)
print("Scikit-learn :", sklearn.__version__)
print("TensorFlow   :", tf.__version__)
print("Transformers :", transformers.__version__)
print("Streamlit    :", st.__version__)
print("Matplotlib   :", matplotlib.__version__)
print("Seaborn      :", sns.__version__)

print("\nTensorFlow devices:")
print(tf.config.list_physical_devices())

print("\nTensorFlow GPU:")
print(tf.config.list_physical_devices("GPU"))

print("\nBERT TensorFlow class:")
print(TFBertForSequenceClassification)

print("\nEnvironment check completed.")
