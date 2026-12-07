from django.core.management.base import BaseCommand
from django.db import transaction
from game.models import Definition
from game.catalogue import records
class Command(BaseCommand):
    help='Seed the original game catalogue; preserve existing admin edits.'
    @transaction.atomic
    def handle(self,*args,**kwargs):
        created=0
        for category,key,data in records():
            _,new=Definition.objects.get_or_create(category=category,key=key,defaults={'data':data})
            created+=new
        self.stdout.write(self.style.SUCCESS(f'{created} new records; {Definition.objects.count()} total catalogue records'))
