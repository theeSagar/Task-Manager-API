from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from crudapp.models import TaskModel


class AuthTests(APITestCase):

    def test_register_user(self):
        url = reverse('register')  # name in urls.py
        data = {
            "name": "Sagar",
            "mobile_no": "9876543210",
            "email_id": "test@example.com",
            "password": "Test@123",
            "confirm_password": "Test@123",
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="test@example.com").exists())

    def test_login_user(self):
        user = User.objects.create_user(username="test@example.com", password="Test@123")

        url = reverse('login')
        data = {
            "username": "test@example.com",
            "password": "Test@123"
        }
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access_token", response.data)


class TaskTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="user@test.com",
            password="Test@123"
        )
        self.client.force_authenticate(user=self.user)

    def test_create_task(self):
        url = reverse("tasks")
        data = {
            "title": "Test Task",
            "description": "Testing",
            "completed": False
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(TaskModel.objects.count(), 1)

    def test_get_tasks(self):
        TaskModel.objects.create(
            user=self.user,
            title="My Task",
            description="Hello",
            completed=False
        )

        url = reverse("tasks")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["data"]), 1)

    def test_delete_own_task(self):
        task = TaskModel.objects.create(
            user=self.user,
            title="Delete Me",
            description="Test",
            completed=False
        )
        url = reverse("task-detail", args=[task.id])

        response = self.client.delete(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(TaskModel.objects.count(), 0)

    def test_cannot_delete_other_user_task(self):
        other_user = User.objects.create_user(
            username="other@test.com",
            password="Test@123"
        )

        task = TaskModel.objects.create(
            user=other_user,
            title="Not yours",
            description="Test",
            completed=False
        )

        url = reverse("task-detail", args=[task.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, 404)
