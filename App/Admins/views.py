from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from Users.models import Prediction
import matplotlib.pyplot as plt
import io
import base64

def adminhome(request):
    users = User.objects.filter(is_staff=False, is_superuser=False) 
    return render(request, "Admin/adminhome.html", {"users": users})

def admin_update_userstatus(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        
        # Toggle the is_active status
        user.is_active = not user.is_active
        user.save()

        # Display message based on the action
        if user.is_active:
            messages.success(request, f"User {user.username} has been activated.")
        else:
            messages.success(request, f"User {user.username} has been deactivated.")
        
        return redirect('adminhome')  # Redirect back to the admin home page
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('adminhome')
    
def adminuserpredictions(request):
    predictions_list = Prediction.objects.all().order_by('-prediction_time')
    paginator = Paginator(predictions_list, 10) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'admin/adminuserpredictions.html', {'page_obj': page_obj})

def admingraph(request):
    spam_count = Prediction.objects.filter(predicted_result="Spam Message").count()
    ham_count = Prediction.objects.filter(predicted_result="Ham (Non-Spam) Message").count()

    # Pie Chart
    fig1, ax1 = plt.subplots()
    ax1.pie([spam_count, ham_count], labels=["Spam", "Ham"], autopct='%1.1f%%')
    buf1 = io.BytesIO()
    plt.savefig(buf1, format='png')
    buf1.seek(0)
    pie_chart = base64.b64encode(buf1.getvalue()).decode('utf-8')
    buf1.close()
    plt.close(fig1)

    # Line Chart
    predictions = Prediction.objects.order_by('prediction_time')
    dates = [p.prediction_time for p in predictions]
    counts = [i+1 for i in range(len(dates))]

    fig2, ax2 = plt.subplots()
    ax2.plot(dates, counts, marker='o')
    buf2 = io.BytesIO()
    plt.savefig(buf2, format='png')
    buf2.seek(0)
    line_chart = base64.b64encode(buf2.getvalue()).decode('utf-8')
    buf2.close()
    plt.close(fig2)

    return render(request, 'admin/admingraph.html', {'pie_chart': pie_chart, 'line_chart': line_chart})