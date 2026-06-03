from django.contrib import admin
from .models import Address, User

admin.site.register(User)


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'city', 'state', 'postal_code', 'is_default')
    list_filter = ('is_default', 'state', 'city')
    search_fields = ('full_name', 'phone_number', 'address_line1', 'city', 'user__email')
