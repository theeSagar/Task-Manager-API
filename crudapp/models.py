from django.db import models
from django.contrib.auth.models import AbstractUser, User
from django.utils import timezone

# Create your models here.
class TaskModel(models.Model):
    
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE,default=None) # made onetomany as one user can have multiple tasks
    title = models.CharField(max_length=255)
    description = models.TextField()
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tbl_task"

class UserProfileModel(models.Model):

    name = models.CharField(max_length=255, blank=False, null=False)
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.CASCADE)
    mobile_no = models.CharField(max_length=13, null=True, blank=True, default=None)
    email = models.EmailField(null=True, blank=True, default=None)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "tbl_user_profile"



