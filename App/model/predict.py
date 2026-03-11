import numpy as np
import re
from nltk.tokenize import word_tokenize
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.utils import pad_sequences
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle

# Load the trained model
model = load_model('hybrid_cnn_lstm_spam_detector.keras')

# Load the tokenizer
with open('tokenizer.pkl', 'rb') as handle:
    tokenizer = pickle.load(handle)

# Load the TF-IDF vectorizer
with open('tfidf_vectorizer.pkl', 'rb') as handle:
    tfidf_vectorizer = pickle.load(handle)

def clean_text(text):
    text = text.lower()  # Lowercasing
    text = re.sub(r'[^a-zA-Z\u0900-\u097F\u0C00-\u0C7F\s]', '', text)  # Remove special characters
    tokens = word_tokenize(text)  # Tokenization
    return ' '.join(tokens)

def predict_spam(message):
    # Clean the message
    cleaned_message = clean_text(message)
    
    # Tokenize and pad the sequence
    sequence = tokenizer.texts_to_sequences([cleaned_message])
    padded_sequence = pad_sequences(sequence, maxlen=145, padding='post')  # Use the same max_length as training
    
    # TF-IDF vectorization
    tfidf_feature = tfidf_vectorizer.transform([cleaned_message]).toarray()
    
    # Predict using the loaded model
    prediction = model.predict([padded_sequence, tfidf_feature])[0][0]
    
    # Interpretation
    if prediction > 0.5:
        return "Spam Message"
    else:
        return "Ham (Non-Spam) Message"

# Predefined message for spam detection
user_input = "జురాంగ్ పాయింట్ వరకు వెళ్ళండి, క్రేజీ .. బుగిస్ ఎన్ గ్రేట్ వరల్డ్ లా ఇ బఫేలో మాత్రమే లభిస్తుంది ... సినీ అక్కడ అమోర్ వాట్ వచ్చింది ..."

# Get the prediction result
result = predict_spam(user_input)

# Print the result
print(result)