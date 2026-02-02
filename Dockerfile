# =============================================================================
# DOCKERFILE FOR FASTAPI APPLICATION
# =============================================================================
#
# WHAT IS A DOCKERFILE?
# ---------------------
# A Dockerfile is a text file containing instructions to build a Docker image.
# Think of it as a recipe that Docker follows to create a container image.
#
# WHAT IS A DOCKER IMAGE?
# -----------------------
# An image is a read-only template with everything needed to run your app:
# - Operating system (Linux)
# - Python interpreter
# - Your application code
# - All dependencies
#
# WHAT IS A CONTAINER?
# --------------------
# A container is a running instance of an image. You can run multiple
# containers from the same image, each isolated from the others.
#
# HOW TO BUILD THIS IMAGE:
# ------------------------
#     docker build -t my-fastapi-app .
#
# The commands below run in order, each creating a "layer" in the image.
# =============================================================================


# -----------------------------------------------------------------------------
# BASE IMAGE
# -----------------------------------------------------------------------------
# FROM: Specifies the base image to build upon
#
# python:3.12-slim breakdown:
#   - python     : Official Python image from Docker Hub
#   - 3.12       : Python version
#   - slim       : Minimal Debian-based image (smaller than full version)
#
# Image size comparison:
#   - python:3.12        ~1GB  (full image with build tools)
#   - python:3.12-slim   ~150MB (minimal, good for production)
#   - python:3.12-alpine ~50MB  (even smaller, but can have compatibility issues)
# -----------------------------------------------------------------------------
FROM python:3.12-slim


# -----------------------------------------------------------------------------
# WORKING DIRECTORY
# -----------------------------------------------------------------------------
# WORKDIR: Sets the working directory inside the container
#
# All subsequent commands (COPY, RUN, CMD) will run from this directory.
# If the directory doesn't exist, Docker creates it.
#
# This is like running: mkdir -p /code && cd /code
# -----------------------------------------------------------------------------
WORKDIR /code


# -----------------------------------------------------------------------------
# INSTALL DEPENDENCIES
# -----------------------------------------------------------------------------
# We copy requirements.txt FIRST and install dependencies BEFORE copying code.
#
# WHY THIS ORDER?
# Docker caches each layer. If you change your code but not requirements.txt,
# Docker reuses the cached dependency layer (faster builds).
#
# If we copied everything first, any code change would invalidate the cache
# and reinstall all dependencies (slow builds).
#
# COPY: Copies files from your machine into the container
#   - First argument: Source (on your machine)
#   - Second argument: Destination (in the container)
#
# RUN: Executes a command during the build process
#   - --no-cache-dir: Don't store pip's cache (smaller image)
#   - -r requirements.txt: Install packages from the file
# -----------------------------------------------------------------------------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# -----------------------------------------------------------------------------
# COPY APPLICATION CODE
# -----------------------------------------------------------------------------
# Now we copy the actual application code.
# This layer changes frequently (every code change), so it comes last.
#
# COPY ./app ./app means:
#   - Copy the 'app' folder from your machine
#   - Into '/code/app' in the container (since WORKDIR is /code)
# -----------------------------------------------------------------------------
COPY ./app ./app


# -----------------------------------------------------------------------------
# EXPOSE PORT
# -----------------------------------------------------------------------------
# EXPOSE: Documents which port the container listens on
#
# IMPORTANT: This is documentation only! It doesn't actually open the port.
# You still need -p flag when running: docker run -p 8000:8000 my-app
#
# It helps other developers understand which port the app uses.
# -----------------------------------------------------------------------------
EXPOSE 8000


# -----------------------------------------------------------------------------
# RUN THE APPLICATION
# -----------------------------------------------------------------------------
# CMD: The default command to run when the container starts
#
# Two formats:
#   - Shell form: CMD uvicorn app.main:app --host 0.0.0.0
#   - Exec form: CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
#
# We use exec form (with brackets) because:
#   - The process receives signals directly (proper shutdown)
#   - No shell interpretation issues
#   - Cleaner and more predictable
#
# Command breakdown:
#   - uvicorn: ASGI server for running async Python web apps
#   - app.main:app: Import path (app/main.py, variable named 'app')
#   - --host 0.0.0.0: Listen on all network interfaces (required in Docker)
#   - --port 8000: Listen on port 8000
#
# WHY 0.0.0.0 AND NOT localhost?
# localhost/127.0.0.1 only accepts connections from inside the container.
# 0.0.0.0 accepts connections from outside (your browser, other containers).
# -----------------------------------------------------------------------------
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
