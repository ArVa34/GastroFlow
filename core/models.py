from django.db import models


class ContactMessage(models.Model):
    SUBJECTS = [
        ("general", "General question"),
        ("order", "An order I placed"),
        ("templates", "Menu templates and Studio"),
        ("setup", "Done-for-you setup and services"),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=20, choices=SUBJECTS, default="general")
    # A limit so nobody can paste a huge text
    message = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.get_subject_display()}"