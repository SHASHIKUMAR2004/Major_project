from django.shortcuts import render
from .models import Prediction
import numpy as np
import re
from nltk.tokenize import word_tokenize
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.utils import pad_sequences
from sklearn.feature_extraction.text import TfidfVectorizer
import pickle

# Load the trained model
model = load_model('model/hybrid_cnn_lstm_spam_detector.keras')

# Load the tokenizer
with open('model/tokenizer.pkl', 'rb') as handle:
    tokenizer = pickle.load(handle)

# Load the TF-IDF vectorizer
with open('model/tfidf_vectorizer.pkl', 'rb') as handle:
    tfidf_vectorizer = pickle.load(handle)

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\u0900-\u097F\u0C00-\u0C7F\s]', '', text)
    tokens = word_tokenize(text)
    return ' '.join(tokens)

def predict_spam(message):
    cleaned_message = clean_text(message)
    sequence = tokenizer.texts_to_sequences([cleaned_message])
    padded_sequence = pad_sequences(sequence, maxlen=145, padding='post')
    tfidf_feature = tfidf_vectorizer.transform([cleaned_message]).toarray()
    prediction = model.predict([padded_sequence, tfidf_feature])[0][0]
    return "Spam Message" if prediction > 0.5 else "Ham (Non-Spam) Message"

# Create your views here.
def userhome(request):
    user = request.user
    return render(request, 'User/userhome.html', {'user':user})

def userpredict(request):
    result = None
    if request.method == 'POST':
        user_input = request.POST.get('user_input')
        result = predict_spam(user_input)
        Prediction.objects.create(user_input=user_input, predicted_result=result)
    return render(request, 'User/userpredict.html', {'result': result})