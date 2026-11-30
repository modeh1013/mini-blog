# Mini Blog

A small full-stack blog app built to practice REST APIs and debugging.

**Stack:** Django + Django REST Framework (backend), React + Vite (frontend), SQLite.

## Features
- List, create, and delete posts
- JSON API with validation and proper status codes (200, 201, 400, 401, 403, 404, 405)
- Ownership check: users can only delete their own posts

## Screenshots

![Home page with posts](screenshots/successfulpost.png)
![Validation error](screenshots/failedtomakepostmissingcategory.png)
**Deleting a post (200 OK in the Network tab):**
![Delete success](screenshots\deletebuttonsuccessful.png)

**Trying to delete another user's post (403 shown in the UI):**
![Delete forbidden](screenshots\deletebuttonauthorizationfail.png)

## API


| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/posts/` | List all posts |
| POST | `/api/posts/create/` | Create a post (requires `x-user-id` header) |
| DELETE | `/api/posts/<id>/` | Delete your own post (requires `x-user-id` header) |

### Delete endpoint responses

| Status | When |
|---|---|
| 200 OK | Post deleted |
| 400 Bad Request | `x-user-id` isn't a valid number |
| 401 Unauthorized | `x-user-id` header missing |
| 403 Forbidden | Post belongs to another user |
| 404 Not Found | No post with that id |
| 405 Method Not Allowed | Any method other than DELETE |

<details>
<summary>Example curl responses (screenshots)</summary>

![200](screenshots/deletesuccess.png)
![400](screenshots/deletefunctionalitytest1.png)
![401](screenshots/deleteerror401test.png)
![403](screenshots/deleteerror403test.png)
![404](screenshots/deleteerror404test.png)

</details>

## Running tests

```
python manage.py test
```

11 API tests cover listing, creating, and deleting posts, including auth (401), validation (400), ownership (403), missing posts (404), and wrong methods (405).

## Run locally

Backend:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Frontend (in a second terminal):
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## What I learned
- How a request moves from React to a Django view to the database and back
- Debugging with status codes, browser devtools and server logs
- Fixing real bugs I planted on purpose: field-name mismatches, a swallowed 500 error, serialization errors, missing headers and wrong URLs