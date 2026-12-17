FROM python:3.12-slim
WORKDIR /app
COPY --chown=10001:0 requirements.txt .
RUN --mount=type=secret,id=ca,target=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir -r requirements.txt && mkdir /data && chown 10001 /data
COPY --chown=10001:0 app.py .
COPY --chown=10001:0 docs docs
USER 10001
ENV DATABASE=/data/calendar.db
EXPOSE 5000
CMD ["gunicorn","-b","0.0.0.0:5000","app:app"]
