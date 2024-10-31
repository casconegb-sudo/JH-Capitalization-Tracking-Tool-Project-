# Ryan Medlin
# 10/10/2024
# This file contains the endpoints and CRUD operations for the testApp and Person model

from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.template import loader
from django.http import JsonResponse
from .models import Person
from .forms import PersonForm

# Health check endpoint
def health_check(request):
    return JsonResponse({'status': 'healthy'})

# Test endpoint for testApp
def testApp(request):
    return JsonResponse({'status': 'testApp'})

# Render a template for testApp
def testApp(request):
    template = loader.get_template('myfirst.html')
    return HttpResponse(template.render())

# Create a new person
# If the request method is POST, process the form data
# Save the form data to create a new person
# If the request method is not POST, display the form
def person_create(request):
    if request.method == "POST":
        form = PersonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('person_list')
        else:
            form = PersonForm()
        return render(request, 'person_form.html', {'form': form})
    
# List all people
# Query the Person model to get all people
def person_list(request):
    people = Person.objects.all()
    return render(request, 'person_list.html', {'people': people})

# Display details for a specific person
# Gets the person object by the primary key or returns a 404 error if not found
def person_detail(request, pk):
    person = get_object_or_404(Person, pk = pk)
    return render(request, 'person_detail.html', {'person': person})

# Update an existing person
# Gets their primary key or returns a 404 error if not found
# If the request method is POST, process the form data
# Save the updated form data
# If the request method is not POST, display the form
def person_update(request, pk):
    person = get_object_or_404(Person, pk = pk)
    if request.method == "POST":
        form = PersonForm(request.POST, instance = person)
        if form.is_valid():
            form.save()
            return redirect('person_detail', pk = person.pk)
        else:
            form = PersonForm(instance = person)
        return render(request, 'person_form.html', {'form': form})

# Delete an existing person
# Gets their primary key or returns a 404 error if not found
# If the request method is POST, delete the person
def person_delete(request, pk):
    person = get_object_or_404(Person, pk = pk)
    if request.method == "POST":
        person.delete()
        return redirect('person_list')
    return render(request, 'person_confirm_delete.html', {'person': person})
