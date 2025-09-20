from django.urls import path,include
from django.http import HttpResponse
from . import views
from .views import TaskListCreateView, TaskRetrieveUpdateDeleteView, TaskStatsView

urlpatterns=[
    path("tasks/", TaskListCreateView.as_view(), name="task-list-create"),
    path("tasks/<int:pk>/", TaskRetrieveUpdateDeleteView.as_view(), name="task-detail"),
    path("tasks/stats/", TaskStatsView.as_view(), name="task-stats"),
]

