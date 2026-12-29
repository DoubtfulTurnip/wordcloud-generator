# Use a lightweight Python base image
FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a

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
