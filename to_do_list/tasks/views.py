from django.shortcuts import render
from rest_framework import generics
from .models import Task, DailyCompletion
from .serializers import TaskSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count, Q, Case, When, BooleanField, F
from django.db.models.functions import Cast
from django.db.models import DateField

def index(request):
    return render(request, 'index.html')

# Create your views here.
class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class=TaskSerializer
    def get_queryset(self):
        queryset = Task.objects.all()

        completed = self.request.query_params.get("completed")
        title = self.request.query_params.get("title")
        priority = self.request.query_params.get("priority")
        due_date = self.request.query_params.get("due_date")

        if completed is not None:
            queryset = queryset.filter(completed=completed.lower() == 'true')
        if title:
            queryset = queryset.filter(title__icontains=title)
        if priority:
            queryset = queryset.filter(priority__iexact=priority)
        if due_date:
            queryset = queryset.filter(due_date__date=due_date)

        ordering = self.request.query_params.get("ordering")
        if ordering in ["created_at", "-created_at", "due_date", "-due_date"]:
            queryset = queryset.order_by(ordering)
        
        return queryset

class TaskRetrieveUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset=Task.objects.all()
    serializer_class = TaskSerializer

    def perform_update(self, serializer):
        instance = serializer.save()
        
        if instance.completed:
            due_date = instance.due_date.date()
            tasks_for_day = Task.objects.filter(due_date__date=due_date)
            if not tasks_for_day.filter(completed=False).exists():
                DailyCompletion.objects.get_or_create(date=due_date)

class TaskStatsView(APIView):
    def get(self, request):
        completed_dates = set(DailyCompletion.objects.values_list('date', flat=True))
        
        task_counts = Task.objects.values(
            date=Cast('due_date', DateField())
        ).annotate(
            total_tasks=Count('id')
        ).values('date', 'total_tasks')

        stats_map = {d['date']: d['total_tasks'] for d in task_counts}
        
        all_dates = set(stats_map.keys()) | completed_dates

        response_data = []
        for date in sorted(list(all_dates)):
            response_data.append({
                'date': date,
                'all_completed': date in completed_dates,
                'total_tasks': stats_map.get(date, 0)
            })
            
        return Response(response_data)