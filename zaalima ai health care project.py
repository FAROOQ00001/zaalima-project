import os
import django

# Point to your Django settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "curamind_ai.settings")
  
   django.setup()

from django.contrib.auth.models import User

# Now you can safely use Django ORM
print(User.objects.all())
from django.db import models
from django.contrib.auth.models import User

class MedicalImage(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="images")
    image_file = models.FileField(upload_to="medical_images/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    anomaly_report = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.patient.username} - {self.uploaded_at}"
    from celery import shared_task
import pydicom
from .models import MedicalImage

@shared_task
def process_medical_image(image_id):
    image = MedicalImage.objects.get(id=image_id)
    ds = pydicom.dcmread(image.image_file.path)

    # Example preprocessing (dummy anomaly detection)
    anomalies = {"tumor_detected": False, "fracture_detected": True}

    image.anomaly_report = anomalies
    image.processed = True
    image.save()
    return anomalies
from django.shortcuts import render
from django.http import JsonResponse
from .models import MedicalImage
from .tasks import process_medical_image

def upload_image(request):
    if request.method == "POST":
        file = request.FILES["image"]
        medical_image = MedicalImage.objects.create(patient=request.user, image_file=file)
        process_medical_image.delay(medical_image.id)
        return JsonResponse({"status": "Image uploaded, processing started."})
    return JsonResponse({"error": "Invalid request"}, status=400)
from guardian.shortcuts import assign_perm

def set_image_permissions(user, image):
    assign_perm("view_medicalimage", user, image)
    assign_perm("change_medicalimage", user, image)
