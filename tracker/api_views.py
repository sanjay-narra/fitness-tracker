from django.db.models import Count, Sum
from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import Category, Workout
from .serializers import CategorySerializer, WorkoutSerializer


class WorkoutListCreateAPI(generics.ListCreateAPIView):
    serializer_class = WorkoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Workout.objects.filter(user=self.request.user)
            .select_related('category')
            .order_by('-date')
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WorkoutDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = WorkoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Workout.objects.filter(user=self.request.user).select_related('category')


class CategoryListAPI(generics.ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Category.objects.all()
    pagination_class = None  # only a handful of categories; return them all


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def api_summary(request):
    workouts = Workout.objects.filter(user=request.user)

    totals = workouts.aggregate(
        total_workouts=Count('id'),
        total_minutes=Sum('duration'),
    )
    total_minutes = totals['total_minutes'] or 0

    by_category = (
        workouts.values('category__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    return Response({
        'username': request.user.username,
        'total_workouts': totals['total_workouts'],
        'total_minutes': total_minutes,
        'total_hours': round(total_minutes / 60, 1),
        'workouts_by_category': list(by_category),
    })
