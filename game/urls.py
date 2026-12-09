from django.urls import path
from . import views, account
urlpatterns=[path('',views.home,name='home'),path('accounts/signup/',views.signup,name='signup'),path('adventures/',views.lobby,name='lobby'),path('adventures/new/',views.new_game,name='new_game'),path('adventures/<int:pk>/',views.play,name='play'),path('adventures/<int:pk>/action/',views.game_action,name='game_action'),path('adventures/<int:pk>/copy/',views.copy_save,name='copy_save'),path('adventures/<int:pk>/overwrite/<int:target_pk>/',views.overwrite_save,name='overwrite_save'),path('music/<str:track>/',views.music,name='music')]

urlpatterns += [
    path("accounts/delete/", account.delete_account, name="account_delete"),
    path("accounts/export/", account.export_adventures, name="account_export"),
    path("privacy/", account.privacy, name="privacy"),
]
