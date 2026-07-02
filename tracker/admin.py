from django.contrib import admin

from .models import AppUser, TimeEntry


admin.site.register(AppUser)
admin.site.register(TimeEntry)
