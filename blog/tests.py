from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework import status

from .models import Post

def make_user(username):
    user = User.objects.create_user(username=username, password="password1234")
    token = Token.objects.create(user=user)
    return user, {"HTTP_AUTHORIZATION": f"Token {token.key}"}

class ListPostsTests(APITestCase):
    def test_list_posts_returns_200(self):
        Post.objects.create(title="t", content="c", category="x", author_id=1)

        res = self.client.get("/api/posts/")

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data["posts"]), 1)


class CreatePostTests(APITestCase):
    url = "/api/posts/create/"
    valid = {"title": "t", "content": "c", "category": "x"}

    def setUp(self):
        # runs before EACH test in this class
        self.user, self.auth = make_user("tester")

    def test_missing_header_returns_401(self):
        res = self.client.post(self.url, self.valid, format="json")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_token_returns_401(self):
        res = self.client.post(
            self.url, self.valid, format="json", HTTP_AUTHORIZATION="Token abc"
        )
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_missing_field_returns_400(self):
        res = self.client.post(self.url, {"title": "t"}, format="json", HTTP_X_USER_ID="1")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_valid_post_returns_201(self):
        res = self.client.post(self.url, self.valid, format="json", **self.auth)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.first().author_id, self.user.id)


class DeletePostTests(APITestCase):
    def setUp(self):
        # runs before EACH test in this class
        self.user, self.auth = make_user("owner")
        self.post = Post.objects.create(
            title="t", content="c", category="x", author_id=self.user.id
        )
        self.url = f"/api/posts/{self.post.id}/"
        
    def test_owner_can_delete(self):
        res = self.client.delete(self.url, **self.auth)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_other_user_gets_403(self):
        _, other_auth = make_user("other")
        res = self.client.delete(self.url, **other_auth)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Post.objects.filter(id=self.post.id).exists())

    def test_missing_header_returns_401(self):
        res = self.client.delete(self.url)
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_token_returns_401(self):
        res = self.client.delete(self.url, HTTP_AUTHORIZATION="Token abc")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_nonexistent_post_returns_404(self):
        res = self.client.delete("/api/posts/9999/", **self.auth)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)

    def test_wrong_method_returns_405(self):
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class AuthTests(APITestCase):
    def setUp(self):
        User.objects.create_user(username="existing", password="pass1234")

    def test_register_returns_201(self):
        res = self.client.post(
            "/api/register/", {"username": "new", "password": "pass1234"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_register_duplicate_returns_400(self):
        res = self.client.post(
            "/api/register/", {"username": "existing", "password": "x"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_token(self):
        res = self.client.post(
            "/api/login/", {"username": "existing", "password": "pass1234"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("token", res.data)

    def test_login_wrong_password_returns_401(self):
        res = self.client.post(
            "/api/login/", {"username": "existing", "password": "wrong"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)