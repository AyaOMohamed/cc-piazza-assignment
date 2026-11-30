# Piazza Discussion Platform

A RESTful discussion platform built with Python and FastAPI. Piazza allows registered users to create topic-based posts, interact through reactions and comments, and browse discussions according to their topic and expiry status.

## Appendix

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Running Locally](#running-locally)
- [Running with Docker](#running-with-docker)
- [Kubernetes Deployment (GKE)](#kubernetes-deployment-gke)
- [CI/CD](#cicd)
- [API Overview](#api-overview)
- [Business Rules](#business-rules)
- [Database Seeding](#database-seeding)
- [UTC Timestamp Handling](#utc-timestamp-handling)
- [Controllable Clock](#controllable-clock)
- [Automated Testing](#automated-testing)
- [Running Tests](#running-tests)
- [Health Check](#health-check)

## Features

- **User authentication:** Register and log in using email and password.
- **JWT authentication:** Protected endpoints require a valid Bearer access token.
- **Posts:** Create and retrieve posts with a title, body, one or more topics, and an expiry timestamp.
- **Topics:** Browse posts by predefined topics:
  - Politics
  - Health
  - Sport
  - Tech
- **Reactions:** Like or dislike posts, subject to post expiry rules. Users can change their existing reaction, but cannot react to their own posts.
- **Comments:** Add comments to posts, subject to post expiry rules.
- **Post filtering:** Browse posts by topic and status (Live or Expired).
- **Most-active posts:** Retrieve the most-active live post within a selected topic, ranked by reaction count.


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | REST API framework |
| Pydantic v2 | Request validation and response schemas |
| SQLAlchemy | ORM and database access |
| SQLite | Database |
| JWT | Authentication and access tokens |
| Pytest | Automated testing |


## Getting Started

### Prerequisites

- Python 3.10 or later
- pip

### Installation

Clone the repository:

```
git clone https://github.com/AyaOMohamed/cc-piazza-assignment.git
cd cc-piazza-assignment
```

Create and activate a virtual environment:

```
python -m venv venv
```

On Windows:

```
venv\Scripts\activate
```

On macOS/Linux:

```
source venv/bin/activate
```

Install dependencies:

```
pip install -r requirements.txt
```

### Environment Variables

Before starting the application, configure the required environment variables:

1. Copy the example environment file:

   ```
   cp .env.example .env
   ```

2. Generate a secure JWT secret (for example, using python):

   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. Add the generated secret to your `.env` file:

   ```
   JWT_SECRET=your-generated-secret
   ```

4. Configure any other required environment variables in the `.env` file.

**Security Note:** Always use a secure, randomly generated JWT secret in production. Do not commit `.env` files, secrets, or production credentials to version control.

### Running Locally

Start the FastAPI application using:

```
uvicorn app.main:app --reload --env-file .env
```

The API will be available at:

```
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```
http://127.0.0.1:8000/docs
```


## Running with Docker

Build the Docker image

```
docker build -t piazza-assignment:1 .
```

Run the container

```
docker run -d \
  --name piazza-api \
  -p 80:8000 \
  --env-file .env \
  -e DATABASE_URL=sqlite:////data/piazza.db \
  piazza-assignment:1
```
**Note:** The explicit -e DATABASE_URL overrides the value from `.env` file.

Check the application

Open:

```
http://localhost/health
```

Expected response:

```
{"message": "Welcome to Piazza!"}
```

Stop and remove the container

```
docker stop piazza-api
docker rm piazza-api
```

Remove the Docker image (optional)

```
docker rmi piazza-assignment:1
```

## Kubernetes Deployment (GKE)

The project includes Kubernetes configuration files in the k8s/ directory to support deployment to Google Kubernetes Engine (GKE).

The deployment uses:
- **Docker Hub** to host the application image.
- **Kubernetes Deployment** to manage the application pods.
- **Kubernetes Secret** to securely provide the JWT secret.
- **PersistentVolumeClaim (PVC)** to persist the SQLite database.
- **LoadBalancer Service** to expose the API externally.

### Prerequisites

- A Google Cloud project with billing enabled.
- A GKE cluster.
- Google Cloud CLI (`gcloud`).
- `kubectl` installed and configured.
- A Docker Hub account.

Build the application image:

```bash
docker build -t DOCKERHUB_USERNAME/piazza-assignment:latest .
```

Push the image to Docker Hub:

```bash
docker push DOCKERHUB_USERNAME/piazza-assignment:latest
```

Configure `kubectl` to communicate with your GKE cluster:

```bash
gcloud container clusters get-credentials CLUSTER_NAME \
  --region REGION \
  --project PROJECT_ID
```

Configure Kubernetes Secret from `.env`:

```bash
kubectl create secret generic piazza-secrets \
  --from-env-file=.env
```

Apply the Kubernetes manifests:

```bash
kubectl apply -f k8s/
```

This creates the application Deployment, PersistentVolumeClaim, and LoadBalancer Service.

Check the status of the application resources:

```bash
kubectl get deployments
kubectl get pods
kubectl get pvc
kubectl get services
```

Wait for the LoadBalancer Service to receive an external IP address:

```bash
kubectl get service
```

Once the external IP is assigned, access the API at:

```text
http://EXTERNAL_IP/docs
```

The API health endpoint is also available at:

```text
http://EXTERNAL_IP/health
```

## CI/CD

The GitHub Actions workflow in `.github/workflows/ci.yml` runs automatically on pushes and pull requests.

The workflow currently:

- Checks out the repository.
- Sets up Python 3.12.
- Installs project dependencies.
- Checks formatting with `black --check .`.
- Runs the complete pytest suite with `python -m pytest -q`.

The workflow uses a test-only `JWT_SECRET`; it does not deploy or publish application credentials.

Future enhancements could add:

- Docker image builds and pushes to a container registry.
- Container vulnerability and dependency security scans.
- Kubernetes deployment after publishing a verified image.
- Deployment to GKE using protected repository secrets and a production `JWT_SECRET`.

## API Overview

All business endpoints require authentication using a JWT Bearer token.

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Authenticate a user and receive an access token |

### Posts

| Method | Endpoint | Description |
|---|---|---|
| POST | `/posts/` | Create a post |
| GET | `/posts/` | Browse posts |
| GET | `/posts/{post_id}` | Retrieve a specific post |
| PUT | `/posts/{post_id}/reaction` | Add or replace a reaction |
| POST | `/posts/{post_id}/comments` | Add a comment |

The posts browsing endpoint supports optional query parameters:

- `topic`: Filter by topic.
- `status`: Filter by `Live` or `Expired`.

Example:

```text
GET /posts?topic=Tech&status=Live
```

### Topics

| Method | Endpoint | Description |
|---|---|---|
| GET | `/topics/{topic}/most-active` | Retrieve the most-active live post for a topic |

The most-active post is determined by:

1. Highest total number of reactions.
2. Newest creation timestamp when reaction counts are equal.
3. Lowest post ID when reaction counts and timestamps are equal.

Both likes and dislikes contribute to the total reaction count.

## Business Rules

### Authentication

- Registration requires a valid email, a non-empty username of 3–50 characters, and a password of at least 6 characters.
- Email addresses and usernames must be unique; duplicate values return HTTP 409.
- Passwords are stored as hashes rather than plain text.
- API responses do not expose password hashes or secrets.
- Users must register before logging in.
- Login requires the registered email and matching password; invalid credentials return HTTP 401.
- Successful login returns a JWT access token with an expiration claim.
- Protected endpoints reject missing, invalid, and expired tokens with HTTP 401.

### Posts

- Posts require a non-empty title, non-empty body, at least one topic, and an expiry timestamp.
- Titles and bodies have no maximum length defined by the application.
- Expiry timestamps must include a timezone, must be in the future, and must be later than the post creation timestamp.
- Only predefined topics are accepted: Politics, Health, Sport, and Tech.
- Posts can be retrieved after expiry.
- Expired posts cannot receive new reactions or comments.
- Existing comments and reactions remain associated with the post.

### Reactions

- Users can only apply the predefined reaction types `like` and `dislike`.
- A user can have only one reaction per post.
- A user can replace their existing reaction.
- Users cannot react to their own posts.
- Reaction counts are calculated separately for likes and dislikes.

### Comments

- Comments must contain non-empty text.
- Users cannot comment on expired posts.
- Existing comments remain readable after a post expires.

### Topics and Most-Active Posts

- Topics and reaction types are predefined and seeded into the database.
- Only valid topics are accepted.
- Most-active browsing excludes expired posts.
- Posts are ranked by total reactions, with deterministic tie-breaking.

## Database Seeding

The application seeds predefined topics and reaction types during application initialisation.

This ensures that the required reference data is available when the application starts.

The seed functions are designed to avoid creating duplicate records when initialisation is repeated.

## UTC Timestamp Handling

The application uses timezone-aware UTC timestamps for post creation, comments, expiry checks, and JWT expiration.

- Expiry timestamps must include an explicit timezone or UTC suffix.
- Timestamps with offsets are converted to UTC before validation and storage.
- Timestamps without a timezone are rejected with HTTP 422.
- Live and expired status comparisons are performed in UTC.

## Controllable Clock

Expiry-related tests use a controllable application clock rather than waiting for real time to pass.

This allows tests to:
- Create posts with future expiry timestamps.
- Advance the application clock beyond the expiry timestamp.
- Verify that expired posts reject new interactions.
- Confirm that expired posts remain readable with their existing data.

This approach avoids slow, timing-dependent tests and makes expiry behaviour deterministic.

## Automated Testing

The project uses Pytest and FastAPI's `TestClient` to verify application behaviour.

Tests are organised into two main categories.

### Unit Tests

Located in `tests/unit/`.

These test individual components independently, including:

- Pydantic schema validation.
- Input validation rules.
- Core application logic.

### API Tests

Located in `tests/api/`.

These tests use FastAPI's `TestClient` to send HTTP requests and verify the application's behaviour through its API endpoints.

The API tests are divided into two categories:

**Individual API tests**

Verify that each endpoint behaves correctly on its own under different conditions, including valid requests, invalid input, missing data, authentication failures and other error cases.

They cover:

- Registration and login.
- Authentication and JWT validation.
- Post creation and retrieval.
- Topic and status filtering.
- Reactions and reaction counts.
- Comments.
- Post expiry.
- Most-active post selection.

**Scenario tests**

Verify that multiple endpoints work together to support the specific user workflows described in the Piazza scenario.

These tests simulate interactions between users and check that the application behaves correctly across a sequence of actions, rather than testing each endpoint in isolation.

The scenario tests cover:

- Four users registering and logging in.
- Creating and browsing posts across different topics.
- Adding and counting reactions.
- Preventing users from reacting to their own posts.
- Adding and retrieving comments.
- Handling post expiry, including preventing reactions to expired posts while keeping them readable.
- Identifying the most-active post in a topic.

This scenario is covered in `tests/api/test_piazza_scenario.py`.

**The scenarios are grouped into independent workflows rather than being implemented as one continuous test.** Each workflow establishes the users and data it needs, performs the relevant actions, and verifies the expected results.

This makes tests easier to maintain and failures easier to identify while still demonstrating the required application behaviour.

### Scenario coverage table

| ID | Scenario | Expected result | Automated test |
|---|---|---|---|
| TC01 | Olga, Nick, Mary and Nestor register | All four registrations succeed | `test_four_users_register_and_login` |
| TC02 | All four users log in | Each receives an access token | `test_four_users_register_and_login` |
| TC03 | Olga requests a protected endpoint without a token | Request is rejected with HTTP 401 | `test_tech_discussion_scenario` |
| TC04–TC07 | Users create three Tech posts and browse the topic | All three posts are returned with no initial reactions or comments | `test_tech_discussion_scenario` |
| TC08–TC10 | Users add likes and dislikes to the Tech posts | Reactions are accepted and the reaction counts are correct | `test_tech_discussion_scenario` |
| TC11 | Mary attempts to react to her own post | Request is rejected with HTTP 403 | `test_tech_discussion_scenario` |
| TC12–TC13 | Nick and Olga comment on Mary's post, and Tech posts are browsed again | All comments are accepted and the correct comments and reaction counts are returned | `test_tech_discussion_scenario` |
| TC14–TC16 | Nestor creates a Health post and Mary comments on it while it is live | Post and comment are created successfully | `test_health_post_expiry_scenario` |
| TC17 | Mary attempts to react after the Health post expires | Request is rejected with HTTP 409 | `test_health_post_expiry_scenario` |
| TC18 | The expired Health post is retrieved | Post remains readable with its existing comment | `test_health_post_expiry_scenario` |
| TC19 | Expired Sport posts are requested when none exist | An empty list is returned | `test_expired_sport_browsing_returns_empty_list` |
| TC20 | The most-active Tech post is requested | Mary's post is returned | `test_tech_discussion_scenario` |

### Running Tests

Run the complete test suite:

```
pytest
```

Run only API tests:

```
pytest tests/api/ -v
```

Run only unit tests:

```
pytest tests/unit/ -v
```

Run the required Piazza scenario tests:

```
pytest tests/api/test_piazza_scenario.py -v
```

## Health Check

The application exposes a simple health endpoint:

```text
GET /health
```

It returns a welcome message to confirm that the API is running.
