FROM python:3.12-slim

# Sets environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Sets the working directory in the container
WORKDIR /app/GioDjangoTest/helloworld

#Install MySQL development libraries
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    build-essential
# Copies the requirements file to the container
COPY requirements.txt /app/GioDjangoTest/helloworld/

# Installs the dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copies the rest of the application code into the container
COPY . /app/GioDjangoTest/helloworld

# Exposes the port the app runs on
EXPOSE 8000

# Runs the DJango development server
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]