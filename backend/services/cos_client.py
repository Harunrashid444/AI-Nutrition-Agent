"""
IBM Cloud Object Storage client (S3-compatible) for meal image uploads.
"""
import uuid
import base64
import ibm_boto3
from ibm_botocore.client import Config
from backend.config import get_settings

settings = get_settings()


def _get_cos():
    return ibm_boto3.client(
        "s3",
        ibm_api_key_id=settings.COS_API_KEY,
        ibm_service_instance_id=settings.COS_INSTANCE_CRN,
        config=Config(signature_version="oauth"),
        endpoint_url=settings.COS_ENDPOINT,
    )


def upload_image(base64_data: str, content_type: str = "image/jpeg") -> str:
    """Upload a base64-encoded image, return public URL."""
    cos = _get_cos()
    key = f"meal-images/{uuid.uuid4()}.jpg"
    image_bytes = base64.b64decode(base64_data)
    cos.put_object(
        Bucket=settings.COS_BUCKET,
        Key=key,
        Body=image_bytes,
        ContentType=content_type,
    )
    return f"{settings.COS_ENDPOINT}/{settings.COS_BUCKET}/{key}"
