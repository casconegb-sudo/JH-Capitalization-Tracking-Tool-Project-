# Docker File for docker containerization
# This Dockerfile is used to create a Docker image for a Django application with MySQL as the database
# Created By: Ryan Medlin
# Created: November 2024
# Last Modified: April 2025

# Use Python 3.12 slim image as the base image
FROM python:3.12-slim

# Sets environment variables to prevent writing .pyc files and ensure stdout/stderr are not buffered
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Sets the working directory inside the container
WORKDIR /SProject

# Copy wait-for-it.sh into the container
COPY scripts/wait-for-it.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/wait-for-it.sh

# Install MySQL development libraries, build-essential, and pkg-config, then clean up the apt cache
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    build-essential \
    pkg-config && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy the requirements.txt to the container
COPY requirements.txt /SProject/

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy the rest of the application code into the container
COPY . /SProject/

# Expose the port the app will run on
EXPOSE 8000

# Run the Django development server
CMD ["wait-for-it.sh", "db:3306", "--", "python", "manage.py", "runserver", "0.0.0.0:8000"]

# Switch the above CMD to the below CMD to use Gunicorn for production

# CMD ["wait-for-it.sh", "db:3306", "--", "gunicorn", "--bind", "0.0.0.0:8000", "mysite.wsgi:application"]

