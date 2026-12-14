FROM python:3.12-slim
WORKDIR /srv
COPY --chmod=0644 server.py .
USER 65534:65534
EXPOSE 8000
CMD ["python3","-u","server.py"]
