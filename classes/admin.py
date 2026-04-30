from django.contrib import admin
from .models import Class, Enrollment, Feedback

admin.site.register(Class)
admin.site.register(Enrollment)
admin.site.register(Feedback)