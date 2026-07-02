from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('create_user', views.create_user, name='create_user'),
    path('diet/<int:user_id>', views.diet, name='diet'),
    path('get_calories/food', views.get_calories, name='get_calories'),
    path('add_diet', views.add_diet, name='add_diet'),
    path('results/<int:user_id>', views.show_results, name='results'),
]