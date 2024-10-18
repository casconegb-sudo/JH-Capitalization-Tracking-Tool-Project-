from django.shortcuts import render
from django.http import HttpResponse
from django.template import loader
from django.http import JsonResponse

def health_check(request):
    return JsonResponse({'status': 'healthy'})
def testApp(request):
    return JsonResponse({'status': 'testApp'})
def testApp(request):
    template = loader.get_template('myfirst.html')
    return HttpResponse(template.render())
