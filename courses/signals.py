from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from .models import Student

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_student_profile(sender, instance, created, **kwargs):
    """
    Create a Student profile when a new user is created,
    and ensure profile is saved on user update.
    """
    if created:
        Student.objects.create(user=instance)
    else:
        try:
            instance.student.save()
        except Student.DoesNotExist:
            Student.objects.create(user=instance)
