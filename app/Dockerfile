# Use the Python3.8.1 base image
FROM python:3.8.1-slim-buster

COPY geckodriver /usr/local/bin/
RUN chmod +x /usr/local/bin/geckodriver

# Set the working directory to /usr/src/roco
WORKDIR /usr/src/roco

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies
RUN apt-get update && apt-get install -y netcat firefox-esr xvfb

# Install Python dependencies
RUN pip install --upgrade pip
COPY ./requirements.txt /usr/src/roco/requirements.txt
RUN pip install -r requirements.txt

# Copy the current directory contents into the container at /usr/src/roco
COPY . /usr/src/roco

# Run entrypoint.sh
ENTRYPOINT ["/usr/src/roco/entrypoint.sh"]

# Run CMD
CMD ["run worker"]
