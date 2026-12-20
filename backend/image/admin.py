from django.contrib import admin

from .models import Image


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['owner', 'filter_type', 'uploaded_at']
    list_filter = ['filter_type']
