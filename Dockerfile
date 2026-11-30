# Use a lightweight Python base image
FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e

# Set working directory
WORKDIR /app

# Create Gradio temp directory
RUN mkdir -p /tmp/gradio

# Install system dependencies (including build tools for SciPy and WordCloud)
RUN apt-get update && apt-get install -y \
    libgl1 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt ./
# Ensure requirements.txt includes:
#   gradio
#   wordcloud
#   Pillow
#   numpy
#   matplotlib
#   spacy
#   scipy
RUN pip install --no-cache-dir -r requirements.txt

# Download the spaCy English model
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY app.py ./

# Expose the port your app uses
EXPOSE 7850

# Run the app
CMD ["python", "app.py"]
