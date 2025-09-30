from django.db import models
from wagtail.models import Page
from wagtail.fields import RichTextField, StreamField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.blocks import TextBlock, StructBlock, StreamBlock, FieldBlock, CharBlock, RichTextBlock
from wagtail.images.blocks import ImageChooserBlock
from wagtail.embeds.blocks import EmbedBlock


class ContentBlock(StreamBlock):
    """可重用的内容块"""
    heading = CharBlock(classname="title")
    paragraph = RichTextBlock()
    image = ImageChooserBlock()
    embed = EmbedBlock()


class HomePage(Page):
    """首页 - 用于API输出"""
    hero_title = models.CharField(max_length=255, blank=True)
    hero_subtitle = models.TextField(blank=True)
    hero_image = models.ForeignKey(
        'wagtailimages.Image',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    content = StreamField(ContentBlock(), blank=True, use_json_field=True)
    
    content_panels = Page.content_panels + [
        MultiFieldPanel([
            FieldPanel('hero_title'),
            FieldPanel('hero_subtitle'),
            FieldPanel('hero_image'),
        ], heading="Hero Section"),
        FieldPanel('content'),
    ]

    class Meta:
        verbose_name = "Home Page"


class ActivityPage(Page):
    """活动页面 - 用于API输出"""
    activity_type = models.CharField(max_length=50, choices=[
        ('past', 'Past Activity'),
        ('future', 'Future Activity'),
    ])
    summary = models.TextField(blank=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cover_image = models.ForeignKey(
        'wagtailimages.Image',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    content = StreamField(ContentBlock(), blank=True, use_json_field=True)
    
    content_panels = Page.content_panels + [
        FieldPanel('activity_type'),
        FieldPanel('summary'),
        FieldPanel('start_date'),
        FieldPanel('end_date'),
        FieldPanel('location'),
        FieldPanel('cost'),
        FieldPanel('cover_image'),
        FieldPanel('content'),
    ]

    class Meta:
        verbose_name = "Activity Page"


class StaticPage(Page):
    """静态页面 - 用于API输出"""
    content = StreamField(ContentBlock(), blank=True, use_json_field=True)
    
    content_panels = Page.content_panels + [
        FieldPanel('content'),
    ]

    class Meta:
        verbose_name = "Static Page"


class ContentModule(models.Model):
    """内容模块 - 可重用的内容组件"""
    title = models.CharField(max_length=255)
    content = StreamField(ContentBlock(), blank=True, use_json_field=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    panels = [
        FieldPanel('title'),
        FieldPanel('content'),
        FieldPanel('is_active'),
    ]

    class Meta:
        verbose_name = "Content Module"
        verbose_name_plural = "Content Modules"

    def __str__(self):
        return self.title
