import csv
from django.shortcuts import render
from django.http import HttpResponse
from .forms import UploadCSVForm


def hello_world(request):
    return HttpResponse("Hello, World!")

def upload_csv(request):
    if request.method == 'POST':
        form = UploadCSVForm(request.POST, request.FILES)
        if form.is_valid():
            # Process the uploaded CSV file
            uploaded_file = request.FILES['file']
            file_data = uploaded_file.read().decode('utf-8').splitlines()
            reader = csv.reader(file_data)

            # Collect data to pass to the template
            csv_content = []
            for row in reader:
                csv_content.append(row)

            return render(request, 'polls/upload_csv.html', {'form': form, 'csv_content': csv_content})

    else:
        form = UploadCSVForm()
    return render(request, 'polls/upload_csv.html', {'form': form})
