from django.contrib import admin
from .models import Contact, Tag
from simple_history.admin import SimpleHistoryAdmin

admin.site.register(Contact, SimpleHistoryAdmin)
admin.site.register(Tag)