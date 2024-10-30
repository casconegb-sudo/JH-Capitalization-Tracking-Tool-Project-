from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.template import loader
from django.http import JsonResponse
from .models import Person
from .forms import PersonForm

def health_check(request):
    return JsonResponse({'status': 'healthy'})
def testApp(request):
    return JsonResponse({'status': 'testApp'})
def testApp(request):
    template = loader.get_template('myfirst.html')
    return HttpResponse(template.render())

def person_create(request):
    if request.method == "POST":
        form = PersonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('person_list')
        else:
            form = PersonForm()
        return render(request, 'person_form.html', {'form': form})
    

def person_list(request):
    people = Person.objects.all()
    return render(request, 'person_list.html', {'people': people})

def person_detail(request, pk):
    person = get_object_or_404(Person, pk = pk)
    return render(request, 'person_detail.html', {'person': person})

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

def person_delete(request, pk):
    person = get_object_or_404(Person, pk = pk)
    if request.method == "POST":
        person.delete()
        return redirect('person_list')
    return render(request, 'person_confirm_delete.html', {'person': person})
