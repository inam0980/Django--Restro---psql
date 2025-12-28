from django import template
from inamrestroapp.models import GalleryImage

register = template.Library()

@register.simple_tag
def get_gallery_images():
    return GalleryImage.objects.filter(is_active=True).order_by('-uploaded_at')[:8]
