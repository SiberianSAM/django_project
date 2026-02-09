from django.shortcuts import render
from django.http import HttpResponse

def index(request):
    return HttpResponse('!MAIN PAGE!')

def base(request):
    return render(request, 'base.html')
