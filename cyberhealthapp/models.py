from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('analyst', 'Analyst'),
        ('user', 'User'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')

    def __str__(self):
        return self.username


class AttackType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Тип атаки")
    description = models.TextField(blank=True, null=True, verbose_name="Опис")

    def __str__(self):
        return self.name


class Industry(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Галузь")

    def __str__(self):
        return self.name


class Incident(models.Model):
    title = models.CharField(max_length=200, verbose_name="Назва інциденту")
    description = models.TextField(verbose_name="Опис")
    attack_type = models.ForeignKey(AttackType, on_delete=models.SET_NULL, null=True, related_name="incidents")
    industry = models.ForeignKey(Industry, on_delete=models.SET_NULL, null=True, related_name="incidents")
    country = models.CharField(max_length=100, verbose_name="Країна")
    severity = models.CharField(
        max_length=20,
        choices=(("low", "Низька"), ("medium", "Середня"), ("high", "Висока")),
        default="medium",
        verbose_name="Критичність"
    )
    date_reported = models.DateTimeField(auto_now_add=True, verbose_name="Дата додавання")
    date_incident = models.DateField(verbose_name="Дата інциденту")
    source = models.URLField(blank=True, null=True, verbose_name="Джерело")

    def __str__(self):
        return f"{self.title} ({self.country})"


class Comment(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(verbose_name="Текст коментаря")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Створено")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Оновлено")

    def __str__(self):
        return f"Коментар {self.author.username} на {self.incident.title}"

