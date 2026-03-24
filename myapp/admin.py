from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Publisher, Book, Member, Order, Review

class BookAdmin(admin.ModelAdmin):
    fields = [('title', 'category', 'publisher'), ('num_pages', 'price', 'num_reviews')]
    list_display = ('title', 'category', 'price')


class OrderAdmin(admin.ModelAdmin):
    fields = ['books', ('member', 'order_type', 'order_date')]
    list_display = ('id', 'member', 'order_type', 'order_date', 'total_items')


admin.site.register(Publisher)
admin.site.register(Book, BookAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Review)


@admin.register(Member)
class MemberAdmin(UserAdmin):
    model = Member
    list_display = (
        'username', 'email', 'first_name', 'last_name', 'status',
        'is_staff', 'is_active',
    )
    fieldsets = UserAdmin.fieldsets + (
        (
            'Membership info',
            {
                'fields': (
                    'status', 'address', 'city', 'province',
                    'last_renewal', 'auto_renew', 'borrowed_books',
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'Membership info',
            {
                'fields': (
                    'status', 'address', 'city', 'province',
                    'last_renewal', 'auto_renew', 'borrowed_books',
                )
            },
        ),
    )
