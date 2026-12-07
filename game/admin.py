from django.contrib import admin
from .models import Adventure, Definition
@admin.register(Definition)
class DefinitionAdmin(admin.ModelAdmin):
    list_display=('category','key')
    list_filter=('category',)
    search_fields=('key',)
@admin.register(Adventure)
class AdventureAdmin(admin.ModelAdmin):
    list_display=('name','owner','revision','updated')
    readonly_fields=('state','revision','created','updated','owner','name')
    def has_add_permission(self,request): return False
