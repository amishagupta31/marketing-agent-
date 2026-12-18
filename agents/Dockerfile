FROM python:3.12-slim

# Install Node.js (for claude CLI) + git (for repo operations)
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs npm git curl \
    && rm -rf /var/lib/apt/lists/*

# Install claude CLI globally
RUN npm install -g @anthropic-ai/claude-code

# Python scheduler deps
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Clone or mount the repo at /repo (see railway.toml)
# The repo is mounted via Railway's source volume; scheduler.py uses REPO_DIR=/repo

COPY scheduler.py .

ENV REPO_DIR=/repo

CMD ["python", "scheduler.py"]
