from django.conf import settings
from django.db import models

class Definition(models.Model):
    """Original workbook records, kept as structured JSON without losing legacy columns."""
    category=models.CharField(max_length=40)
    key=models.CharField(max_length=100)
    data=models.JSONField(default=dict)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['category','key'],name='unique_catalogue_record')]
        ordering=['category','key']
    def __str__(self): return f'{self.category}: {self.key}'

class Adventure(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='adventures')
    name=models.CharField(max_length=80)
    state=models.JSONField(default=dict)
    revision=models.PositiveIntegerField(default=0)
    created=models.DateTimeField(auto_now_add=True)
    updated=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=['-updated']
    def __str__(self): return self.name
