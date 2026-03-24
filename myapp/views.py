import random

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone

from .forms import FeedbackForm, SearchForm, OrderForm, ReviewForm
from .models import Book, Order, Member, Review


def index(request):
    booklist = Book.objects.all().order_by('id')[:10]
    last_login = request.session.get('last_login')
    login_message = last_login or "Your last login was more than one hour ago"
    context = {
        'booklist': booklist,
        'last_login': last_login,
        'login_message': login_message,
    }
    return render(request, 'myapp/index.html', context)


def about(request):
    lucky_num = request.COOKIES.get('lucky_num')
    if lucky_num is None:
        lucky_num = random.randint(1, 100)
    response = render(request, 'myapp/about.html', {'lucky_num': lucky_num})
    response.set_cookie('lucky_num', lucky_num, max_age=300)
    return response


def detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'myapp/detail.html', {'book': book})


def findbooks(request):
    if request.method == 'POST':
        form = SearchForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            category = form.cleaned_data['category']
            max_price = form.cleaned_data['max_price']
            if category:
                booklist = Book.objects.filter(category=category, price__lte=max_price)
                category_label = dict(Book.CATEGORY_CHOICES).get(category)
            else:
                booklist = Book.objects.filter(price__lte=max_price)
                category_label = None
            context = {'name': name, 'category': category_label, 'booklist': booklist}
            return render(request, 'myapp/results.html', context)
        return HttpResponse('Invalid data')
    else:
        form = SearchForm()
        return render(request, 'myapp/findbooks.html', {'form': form})


def getFeedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback_choices = form.cleaned_data['feedback']
            choice_labels = [dict(form.fields['feedback'].choices)[c] for c in feedback_choices]
            return render(request, 'myapp/fb_results.html', {'choices': choice_labels})
        return HttpResponse('Invalid data')
    else:
        form = FeedbackForm()
        return render(request, 'myapp/feedback.html', {'form': form})


def place_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.save()
            form.save_m2m()
            books = form.cleaned_data['books']
            if order.order_type == 1:
                for b in books:
                    order.member.borrowed_books.add(b)
            return render(request, 'myapp/order_response.html', {'books': books, 'order': order})
        return render(request, 'myapp/placeorder.html', {'form': form})
    else:
        form = OrderForm()
        return render(request, 'myapp/placeorder.html', {'form': form})


def review(request):
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            rating = form.cleaned_data['rating']
            if 1 <= rating <= 5:
                review_obj = form.save(commit=False)
                review_obj.save()
                book = review_obj.book
                book.num_reviews = (book.num_reviews or 0) + 1
                book.save()
                return HttpResponseRedirect(reverse('myapp:index'))
            else:
                message = 'You must enter a rating between 1 and 5!'
                return render(request, 'myapp/review.html', {'form': form, 'message': message})
        return render(request, 'myapp/review.html', {'form': form})
    else:
        form = ReviewForm()
        return render(request, 'myapp/review.html', {'form': form})


@login_required(login_url='myapp:login')
def chk_reviews(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    is_member = Member.objects.filter(pk=request.user.pk).exists()
    context = {'book': book, 'is_member': is_member}
    if is_member:
        reviews = Review.objects.filter(book=book)
        if reviews.exists():
            context['avg_rating'] = reviews.aggregate(avg=Avg('rating'))['avg']
        else:
            context['no_reviews'] = True
    return render(request, 'myapp/chk_reviews.html', context)


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user:
            if user.is_active:
                is_member = user.is_superuser or Member.objects.filter(pk=user.pk).exists()
                if not is_member:
                    return render(
                        request,
                        'myapp/login.html',
                        {'error': 'You are not a registered member.'}
                    )
                login(request, user)
                request.session['last_login'] = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                request.session.set_expiry(3600)
                return HttpResponseRedirect(reverse('myapp:index'))
            else:
                return render(request, 'myapp/login.html', {'error': 'Your account is disabled.'})
        else:
            return render(request, 'myapp/login.html', {'error': 'Invalid username or password.'})
    else:
        return render(request, 'myapp/login.html')


@login_required(login_url='myapp:login')
def user_logout(request):
    logout(request)
    response = HttpResponseRedirect(reverse('myapp:index'))
    response.delete_cookie('lucky_num')
    return response
