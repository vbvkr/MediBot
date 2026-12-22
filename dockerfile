FROM python:3.11-slim

# Run as a non-root user (uid 1000), as required by Hugging Face Spaces
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PORT=7860

WORKDIR $HOME/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=user . .

EXPOSE 7860

CMD gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120
