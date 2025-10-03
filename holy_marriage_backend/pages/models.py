from django.db import models
from wagtail.models import Page
from wagtail.fields import RichTextField, StreamField
from wagtail.blocks import CharBlock, RichTextBlock
from wagtail.images.blocks import ImageChooserBlock
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.images.models import Image


class ContentModule(models.Model):
    """Content module for reusable content blocks"""
    title = models.CharField(max_length=255)
    content = RichTextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Content Module'
        verbose_name_plural = 'Content Modules'

    def __str__(self):
        return self.title


class HomePage(Page):
    """Home page model"""
    body = RichTextField(blank=True)
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )

    content_panels = Page.content_panels + [
        FieldPanel('hero_title'),
        FieldPanel('hero_subtitle'),
        FieldPanel('hero_image'),
        FieldPanel('body'),
    ]


class ActivityPage(Page):
    """Activity page model"""
    date = models.DateTimeField()
    location = models.CharField(max_length=255)
    description = RichTextField()
    gallery = StreamField([
        ('image', ImageChooserBlock())
    ], blank=True, use_json_field=True)
    featured_image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )

    content_panels = Page.content_panels + [
        FieldPanel('date'),
        FieldPanel('location'),
        FieldPanel('description'),
        FieldPanel('featured_image'),
        FieldPanel('gallery'),
    ]


class StaticPage(Page):
    """Static page model"""
    body = StreamField([
        ('heading', CharBlock(form_classname="title")),
        ('paragraph', RichTextBlock()),
        ('image', ImageChooserBlock()),
        ('document', DocumentChooserBlock()),
    ], use_json_field=True)

    content_panels = Page.content_panels + [
        FieldPanel('body'),
    ]
