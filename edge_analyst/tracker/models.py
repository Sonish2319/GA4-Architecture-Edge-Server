from django.db import models # Django ORM module, models contains all the fields and methods to create database tables and manage data in them.


class PageView(models.Model):
    url = models.TextField()
    path = models.TextField()
    referrer = models.TextField(null=True, blank=True)
    user_agent = models.TextField()
    ip = models.GenericIPAddressField()
    session_id = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)   # auto_now_add=True → Automatically sets the current date/time when the object is first created. Cannot be modified later.


    def __str__(self):
        return f"{self.path} - {self.timestamp}"


class Event(models.Model):
    event_name = models.CharField(max_length=255)
    payload_json = models.JSONField()   # Stores structured data in JSON format. 
    session_id = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.event_name