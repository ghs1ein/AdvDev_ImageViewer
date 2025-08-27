FROM python:3
ADD json_select.html json_select.html
ADD server.py server.py
EXPOSE 8000
ENTRYPOINT [“python3”, “server.py”]