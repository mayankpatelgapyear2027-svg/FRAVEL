# Runs FRAVEL anywhere that runs containers (Hugging Face Spaces, Render, Fly.io…). No local Python needed.
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -e .
ENV FRAVEL_PORT=7860 FRAVEL_DB=/tmp/fravel.db
EXPOSE 7860
CMD ["python", "-m", "fravel.app"]
