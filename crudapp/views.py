from django.shortcuts import render
from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import *
from .serializers import *
from django.core.paginator import Paginator, EmptyPage
from django.db import transaction
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

# Create your views here.

class RegisterView(APIView):

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["name","mobile_no","email_id","password","confirm_password"],
            properties={
                "name": openapi.Schema(type=openapi.TYPE_STRING),
                "mobile_no": openapi.Schema(type=openapi.TYPE_STRING),
                "email_id": openapi.Schema(type=openapi.TYPE_STRING),
                "password": openapi.Schema(type=openapi.TYPE_STRING),
                "confirm_password": openapi.Schema(type=openapi.TYPE_STRING),
            }
        ),
        responses={201: "User registered successfully"}
    )

    def post(self, request):
        data = request.data

        required_fields = [
            "name",
            "mobile_no",
            "email_id",
            "password",
            "confirm_password",
        ]
        missing_fields = [field for field in required_fields if not data.get(field)]

        if missing_fields:
            return Response(
                {
                    "status": False,
                    "message": f"Missing required fields: {', '.join(missing_fields)}",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        mobile_no = data["mobile_no"]
        email_id = data["email_id"].lower()

        if data["password"] != data["confirm_password"]:
            return Response(
                {
                    "status": False,
                    "message": "Password & confirm password is not matched",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(mobile_no) != 10:
            return Response(
                {"status": False, "message": "Mobile number must be of 10 digits."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not mobile_no.isdigit():
            return Response(
                {"status": False, "message": "Mobile number must contain only digits."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if int(mobile_no[0]) < 6:
            return Response(
                {"status": False, "message": "Invalid mobile number."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # this checks if the user with same mobile_no and email_id is present in db
        if (
            UserProfileModel.objects.filter(email=email_id).exists()
            or UserProfileModel.objects.filter(mobile_no=mobile_no).exists()
        ):
            return Response(
                {
                    "status": False,
                    "message": "User with this email or mobile number already exists.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        if "@" not in email_id:
            return Response(
                {
                    "status": False,
                    "message": "Email must contain '@'.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Validate the serializer
        serializer = UserSignupSerializer(data=data)
        if serializer.is_valid():

            try:

                with transaction.atomic():

                    user = User.objects.create_user(
                        username=email_id,  # Use email as the username
                        password=data["password"],
                    )
                    custom_user_profile = UserProfileModel.objects.create(
                        user=user,  # Associate the created user
                        name=data["name"],
                        email=email_id,
                        mobile_no=mobile_no,
                    )
                    # UserProfileStatus.objects.create(user=user, is_profile_completed=False)
                    # assign the Investor role
                    # try:
                    #     investor_role = Role.objects.get(role_name="Investor")
                    #     UserHasRole.objects.create(user=user, role=investor_role)
                    # except Role.DoesNotExist:
                    #         return Response(
                    #             {"status": False, "message": "Investor role not found in the system."},
                    #             status=status.HTTP_400_BAD_REQUEST,
                    #         )

                    return Response(
                        {"status": True, "message": "User registered successfully"},
                        status=status.HTTP_201_CREATED,
                    )
            except Exception as e:
                # If their is any error while user creating this will rollback the craeted user in auth table.
                return Response(
                    {
                        "status": False,
                        "message": str(e),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        errors = serializer.errors
        formatted_errors = {
            field: errors[field][0] for field in errors
        }  # Extract the first error message
        return Response(
            {
                "status": False,
                "message": "Validation failed",
                "errors": formatted_errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )


class LoginView(APIView):

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["username", "password"],
            properties={
                "username": openapi.Schema(type=openapi.TYPE_STRING),
                "password": openapi.Schema(type=openapi.TYPE_STRING),
            }
        ),
        responses={200: "Login successful"}
    )

    def post(self, request):
        try:
            serializer = UserSignSerializer(data=request.data)

            if not serializer.is_valid():
                errors = serializer.errors
                if "username" in errors:
                    return Response(
                        {"status": False, "message": "Username is required."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if "password" in errors:
                    return Response(
                        {"status": False, "message": "Password is required."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                return Response(
                    {"status": False, "message": "Invalid input."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            username = serializer.validated_data["username"]
            password = serializer.validated_data["password"]

            is_user_registered = User.objects.filter(username=username).exists()

            if not is_user_registered:
                return Response(
                    {"status": False, "message": "User not registered."}, status=400
                )

            user = authenticate(request, username=username, password=password)
            if user is None:
                return Response(
                    {"status": False, "message": "Invalid credentials."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "status": True,
                    "message": "Login successful",
                    "access_token": str(refresh.access_token),
                    "refresh_token": str(refresh),
                },
                status=status.HTTP_200_OK,
            )

        except Exception as e:
            return Response(
                {"status": False, "message": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class TaskView(APIView):

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=["title", "description", "completed"],
            properties={
                "title": openapi.Schema(type=openapi.TYPE_STRING),
                "description": openapi.Schema(type=openapi.TYPE_STRING),
                "completed": openapi.Schema(type=openapi.TYPE_BOOLEAN),
            }
        ),
        responses={201: "Task Created"}
    )

    # in this method all the taks are been saved with user id so that only that user is able to see its own task.
    def post(self, request):
        data = request.data

        title = data.get("title")
        description = data.get("description")
        completed = data.get("completed")
        user = request.user

        required_feilds = ["title","description" ,"completed"]
        print(completed,"227")

        missing_fields = [field for field in required_feilds if field not in data]
        if missing_fields:

            return Response ({
                "status":False,
                "message": f"Missing required fields: {', '.join(missing_fields)}",
                "data":{}
                
            },status=400)

        TaskModel.objects.create(
            user=user,
            title = title,
            description = description,
            completed = completed
        )

        return Response ({
            "status":True,
            "message":"Task inserted successfully."
        },status = 201)

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('id', openapi.IN_PATH, type=openapi.TYPE_INTEGER),
        ],
        request_body=TaskSerializer,
        responses={200: "Task Updated"}
    )

    def delete(self, request, id): 
        user = request.user 
        try: 
            task = TaskModel.objects.filter(id=id).first()

            if task.user != user: 
                return Response({ "status":False, "message":"You do not have permission to delete this task." },status = 404)
            
        except TaskModel.DoesNotExist: 
                return Response({"status": False, "message": "Task id not found","data":{}}, status=404) 
        
        task.delete() 
        return Response({"status": True, "message": "Task deleted","data":{}}, status=200)
    
    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter('id', openapi.IN_PATH, type=openapi.TYPE_INTEGER),
        ],
        request_body=TaskSerializer,
        responses={200: "Task Updated"}
    )

    def put(self, request, id):

        try:
            task = TaskModel.objects.get(id=id)
        except TaskModel.DoesNotExist:
            return Response({"status": False, "message": "Task not found"}, status=400)

        serializer = TaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"status": True, "message": "Task updated", "data": serializer.data},status=200
            )
        return Response(
            {"status": False, "message": "Validation failed", "errors": serializer.errors},
            status=400,
        )
    @swagger_auto_schema(
    operation_description="Get all tasks (paginated)",
    manual_parameters=[
        openapi.Parameter('page', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
        openapi.Parameter('limit', openapi.IN_QUERY, type=openapi.TYPE_INTEGER),
    ],
    responses={200: TaskSerializer(many=True)}
)

    def get(self, request, id=None):
        user = request.user
        if id:
            try:
                task = TaskModel.objects.get(id=id,user=user)
                serializer = TaskSerializer(task)
                return Response({"status": True, "data": serializer.data})
            except TaskModel.DoesNotExist:
                return Response({"status": False, "message": "Task not found","data":{}}, status=400)

        tasks_queryset = TaskModel.objects.filter(user=request.user).order_by('-id')
        try:
            page = int(request.query_params.get("page", 1))
            limit = int(request.query_params.get("limit", 10))
        except ValueError:
            return Response(
                {"status": False, "message": "Invalid page or limit"},
                status=400
            )

        paginator = Paginator(tasks_queryset, limit)

        try:
            paginated_tasks = paginator.page(page)
        except EmptyPage:
            return Response(
                {"status": False, "message": "Page out of range"},
                status=400
            )

        serializer = TaskSerializer(paginated_tasks, many=True)

        return Response({
            "status": True,
            "total_pages": paginator.num_pages,
            "current_page": page,
            "data": serializer.data
        }, status=200)
