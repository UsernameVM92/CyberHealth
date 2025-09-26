from django.contrib import admin
from .models import User, AttackType, Industry, Incident, Comment

admin.site.register(User)
admin.site.register(AttackType)
admin.site.register(Industry)
admin.site.register(Incident)
admin.site.register(Comment)
