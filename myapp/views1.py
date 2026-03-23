from django.shortcuts import render, get_object_or_404
from .models import Book

def index(request):
    booklist = Book.objects.all().order_by('id')[:10]
    return render(request, 'myapp/index.html', {'booklist': booklist})
    # Context variable: booklist

def about(request):
    return render(request, 'myapp/about.html')
    # No extra context variables passed

def detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'myapp/detail.html', {'book': book})
    # Context variable: book