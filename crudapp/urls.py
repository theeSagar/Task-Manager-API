from django.urls import path
from django.conf import settings
from .views import *
from . import views



# urlpatterns = [
#     # path("test",testVIew.as_view(),name="sign_up")
#     path("user-register",RegisterView.as_view(),name="user-register"),
#     path("user-login",LoginView.as_view(),name="user-login"),
#     path('tasks', TaskView.as_view()),
#     path('tasks/<int:id>', TaskView.as_view()), 

# ]


urlpatterns = [
    path("user-register/", RegisterView.as_view(), name="register"),
    path("user-login/", LoginView.as_view(), name="login"),

    path("tasks/", TaskView.as_view(), name="tasks"),
    path("tasks/<int:id>/", TaskView.as_view(), name="task-detail"),
    
]
