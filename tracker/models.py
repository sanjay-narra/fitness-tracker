from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models
from django.utils import timezone


def validate_not_future(value):
    if value > timezone.localdate():
        raise ValidationError('Workout date cannot be in the future.')


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    color = models.CharField(
        max_length=7,
        default='#4361ee',
        validators=[
            RegexValidator(
                regex=r'^#[0-9A-Fa-f]{6}$',
                message='Enter a valid hex color, e.g. #4361ee.',
            )
        ],
    )
    icon = models.CharField(max_length=10, default='🏃')

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Workout(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    activity = models.CharField(max_length=200)
    duration = models.PositiveIntegerField(
        help_text='Duration in minutes (1-1440)',
        validators=[MinValueValidator(1), MaxValueValidator(1440)],
    )
    date = models.DateField(validators=[validate_not_future])
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workouts',
    )

    class Meta:
        ordering = ['-date']
        indexes = [
            models.Index(fields=['user', '-date']),
        ]

    def __str__(self):
        return f'{self.activity} - {self.duration} min on {self.date}'
