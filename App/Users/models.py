from django.db import models
from django.utils import timezone

class Prediction(models.Model):
    user_input = models.TextField()
    predicted_result = models.CharField(max_length=50)
    prediction_time = models.DateTimeField(default=timezone.now)