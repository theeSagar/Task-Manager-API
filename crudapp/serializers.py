from rest_framework import serializers
from .models import TaskModel ,UserProfileModel



class UserSignupSerializer(serializers.ModelSerializer):
    email_id = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = UserProfileModel
        fields = ["name", "mobile_no", "email_id", "password"]


class UserSignSerializer(serializers.Serializer):
    username = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaskModel
        fields = '__all__'