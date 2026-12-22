from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token

from .models import Post


def get_user_id(request):
    """Returns (user_id, None) on success, or (None, error_response)."""
    user_id = request.headers.get("x-user-id")
    if not user_id:
        return None, Response({"message": "Not authenticated"}, status=status.HTTP_401_UNAUTHORIZED)
    try:
        return int(user_id), None
    except ValueError:
        return None, Response({"message": "Invalid user ID"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
def list_posts(request):
    posts = Post.objects.all().order_by("-created_at")
    return Response({"posts": [post.to_dict() for post in posts]})

@api_view(["POST"])
def login(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"message": "Username and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(username = username, password = password)
    if user is not None:
        token, created = Token.objects.get_or_create(user=user)
        return Response(
            {"token": token.key, "user_id": user.id},
            status=status.HTTP_200_OK,
        )

    if user is None:
        return Response(
            {"message": "Invalid username or password"},
            status=status.HTTP_401_UNAUTHORIZED,
        )


@api_view(["POST"])
def register(request):
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"message": "Username and password are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"message": "Username already taken"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User.objects.create_user(username=username, password=password)
    return Response(
        {"id": user.id, "username": user.username},
        status=status.HTTP_201_CREATED,
    )

@api_view(["POST"])
def create_post(request):
    try:
        user_id, error = get_user_id(request)
        if error:
            return error

        title = request.data.get("title")
        content = request.data.get("content")
        category = request.data.get("category")

        if not title or not content or not category:
            return Response(
                {"message": "Title, content, and category are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        post = Post.objects.create(
            title=title,
            content=content,
            category=category,
            author_id=user_id,
        )

        return Response(
            {"message": "Post created successfully", "post": post.to_dict()},
            status=status.HTTP_201_CREATED,
        )

    except Exception as e:
        print(f"Create post error: {e}")
        return Response(
            {"message": "Server error creating post"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["DELETE"])
def delete_post(request, post_id):
    try:
        user_id, error = get_user_id(request)
        if error:
            return error

        post = Post.objects.filter(id=post_id).first()
        if not post:
            return Response(
                {"message": "Post doesn't exist"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if post.author_id != user_id:
            return Response(
                {"message": "You are not authorized to delete this post"},
                status=status.HTTP_403_FORBIDDEN,
            )

        post.delete()
        return Response(
            {"message": "Post deleted successfully"},
            status=status.HTTP_200_OK,
        )

    except Exception as e:
        print(f"Delete post error: {e}")
        return Response(
            {"message": "Server error deleting post"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )