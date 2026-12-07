from django.conf import settings
from django.db import migrations,models
import django.db.models.deletion
class Migration(migrations.Migration):
    initial=True
    dependencies=[migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[
        migrations.CreateModel(name='Definition',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('category',models.CharField(max_length=40)),('key',models.CharField(max_length=100)),('data',models.JSONField(default=dict))],options={'ordering':['category','key']}),
        migrations.AddConstraint(model_name='definition',constraint=models.UniqueConstraint(fields=('category','key'),name='unique_catalogue_record')),
        migrations.CreateModel(name='Adventure',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('name',models.CharField(max_length=80)),('state',models.JSONField(default=dict)),('revision',models.PositiveIntegerField(default=0)),('created',models.DateTimeField(auto_now_add=True)),('updated',models.DateTimeField(auto_now=True)),('owner',models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name='adventures',to=settings.AUTH_USER_MODEL))],options={'ordering':['-updated']})]
