from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid
from wagtail.models import Page
from wagtail.fields import RichTextField, StreamField
from wagtail.blocks import (
    CharBlock, RichTextBlock, StructBlock, 
    ChoiceBlock, IntegerBlock, TextBlock
)
from wagtail.images.blocks import ImageChooserBlock
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, TabbedInterface, ObjectList
from holy_marriage_backend.images.models import CustomImage as Image
# 暂时注释掉workflow相关代码，先实现基本的权限控制
# from wagtail.models import WorkflowMixin
# from wagtail.workflows import Workflow, Task


# class SuperuserApprovalTask(Task):
#     """需要superuser审批的任务"""
#     
#     def user_can_approve(self, user):
#         return user.is_superuser
#     
#     def user_can_cancel(self, user):
#         return user.is_superuser


class TextBlock(StructBlock):
    """可自定义文字大小的文本块"""
    text = RichTextBlock(label="文本内容")
    font_size = ChoiceBlock(
        choices=[
            ('small', '小号 (14px)'),
            ('medium', '中号 (16px)'),
            ('large', '大号 (18px)'),
            ('xlarge', '特大号 (24px)'),
            ('xxlarge', '超大号 (32px)'),
        ],
        default='medium',
        label="文字大小"
    )
    alignment = ChoiceBlock(
        choices=[
            ('left', '左对齐'),
            ('center', '居中'),
            ('right', '右对齐'),
        ],
        default='left',
        label="对齐方式"
    )

    class Meta:
        icon = 'pilcrow'
        label = '文本块'


class ImageBlock(StructBlock):
    """图片块"""
    image = ImageChooserBlock(label="选择图片")
    caption = CharBlock(required=False, label="图片说明")
    # 移除 alignment 字段
    width_percentage = IntegerBlock(
        min_value=10,
        max_value=100,
        default=100,
        label="宽度百分比"
    )

    class Meta:
        icon = 'image'
        label = '图片块'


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

    def can_publish(self, user):
        """只有superuser才能发布页面"""
        return user.is_superuser
    
    def can_unpublish(self, user):
        """只有superuser才能取消发布页面"""
        return user.is_superuser

    class Meta:
        permissions = [
            ("can_publish_homepage", "Can publish home pages"),
            ("can_unpublish_homepage", "Can unpublish home pages"),
        ]


class ActivityPage(Page):
    """活动页面模型 - 支持模块化内容"""
    
    # 设置父页面类型限制 - 只能作为ActivitiesPage的子页面！！！
    parent_page_types = ['pages.ActivitiesPage']
    subpage_types = []
    
    # 活动ID（自动生成）
    activity_id = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        verbose_name="活动ID"
    )
    
    # 基本信息
    activity_type = models.CharField(
        max_length=50,
        choices=[
            ('past', '往期活动'),
            ('future', '精彩活动'),
        ],
        default='future',
        verbose_name="活动类型"
    )
    
    # 活动详情
    start_date = models.DateTimeField(null=True, blank=True, verbose_name="开始时间")
    end_date = models.DateTimeField(null=True, blank=True, verbose_name="结束时间")
    location = models.CharField(max_length=255, blank=True, verbose_name="地点")
    cost = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="费用"
    )
    
    # 封面图片
    cover_image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
        verbose_name="封面图片"
    )
    
    # 模块化内容（中文）
    content = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容")
    
    # 摘要（用于列表显示）（中文）
    summary = models.TextField(
        max_length=500, 
        blank=True, 
        verbose_name="活动摘要"
    )
    
    # 模块化内容（英文）
    content_en = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容 (英文)")
    
    # 标题（英文）
    title_en = models.CharField(
        max_length=255, 
        blank=True, 
        verbose_name="页面标题 (英文)"
    )
    
    # 摘要（用于列表显示）（英文）
    summary_en = models.TextField(
        max_length=500, 
        blank=True, 
        verbose_name="活动摘要 (英文)"
    )

    # 自定义编辑界面，隐藏slug字段
    edit_handler = TabbedInterface([
        ObjectList([
            FieldPanel('title'),
            FieldPanel('activity_id', read_only=True),  # 只读显示activity_id
            MultiFieldPanel([
                FieldPanel('activity_type'),
                FieldPanel('start_date'),
                FieldPanel('end_date'),
                FieldPanel('location'),
                FieldPanel('cost'),
            ], heading="活动信息"),
            FieldPanel('cover_image'),
            FieldPanel('summary'),
            FieldPanel('content'),
        ], heading="内容 (中文)"),
        ObjectList([
            FieldPanel('title_en'),
            FieldPanel('summary_en'),
            FieldPanel('content_en'),
        ], heading="内容 (英文)"),
        ObjectList([
            FieldPanel('seo_title'),
            FieldPanel('search_description'),
        ], heading="推广"),
        ObjectList(Page.settings_panels, heading="设置"),
    ])

    # workflow = Workflow(
    #     name="Superuser Approval Workflow",
    #     active=True,
    #     tasks=[SuperuserApprovalTask(name="superuser_approval")]
    # )

    def can_publish(self, user):
        """只有superuser才能发布页面"""
        return user.is_superuser
    
    def can_unpublish(self, user):
        """只有superuser才能取消发布页面"""
        return user.is_superuser

    class Meta:
        verbose_name = "活动页面"
        verbose_name_plural = "活动页面"
        permissions = [
            ("can_publish_activitypage", "Can publish activity pages"),
            ("can_unpublish_activitypage", "Can unpublish activity pages"),
        ]
    
    template = "pages/activity_page.html"

    def save(self, *args, **kwargs):
        # 如果是新创建的页面且没有activity_id，则生成一个
        if not self.activity_id:
            # 生成基于时间戳和UUID的唯一ID
            timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
            unique_id = str(uuid.uuid4())[:8]
            self.activity_id = f"ACT_{timestamp}_{unique_id}"
        
        # 将activity_id设置为slug（Django slug字段不支持斜杠）
        self.slug = self.activity_id
        
        super().save(*args, **kwargs)

    def get_full_url(self, request=None):
        """重写完整URL生成方法"""
        if request:
            return request.build_absolute_uri(self.get_url(request))
        return f"http://localhost:8000{self.url}"
    
    def serve(self, request):
        """使用自定义视图渲染页面 - 支持中英文切换"""
        from .views import ActivityPageDetailView
        view = ActivityPageDetailView()
        view.request = request
        
        # 通过URL参数判定语言，例如 ?lang=en 或 ?language=en
        language = request.GET.get('lang', request.GET.get('language', 'zh'))
        if language not in ['zh', 'en']:
            language = 'zh'  # 默认中文
        
        view.kwargs = {'activity_id': self.activity_id, 'language': language}
        return view.get(request)

    def __str__(self):
        return self.title


class ActivitiesPage(Page):
    """活动列表页面模型 - 展示所有活动"""
    
    # 页面标题和描述
    page_title = models.CharField(
        max_length=255, 
        default="精彩活动",
        verbose_name="页面标题"
    )
    
    page_subtitle = models.TextField(
        max_length=500,
        blank=True,
        verbose_name="页面副标题"
    )
    
    # 封面图片
    cover_image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
        verbose_name="封面图片"
    )
    
    # 页面内容（中文）
    content = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容")
    
    # 页面内容（英文）
    content_en = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容 (英文)")

    # 自定义编辑界面
    edit_handler = TabbedInterface([
        ObjectList([
            FieldPanel('title'),
            FieldPanel('page_title'),
            FieldPanel('page_subtitle'),
            FieldPanel('cover_image'),
            FieldPanel('content'),
        ], heading="内容 (中文)"),
        ObjectList([
            FieldPanel('content_en'),
        ], heading="内容 (英文)"),
        ObjectList([
            FieldPanel('seo_title'),
            FieldPanel('search_description'),
        ], heading="推广"),
        ObjectList(Page.settings_panels, heading="设置"),
    ])

    def can_publish(self, user):
        """只有superuser才能发布页面"""
        return user.is_superuser
    
    def can_unpublish(self, user):
        """只有superuser才能取消发布页面"""
        return user.is_superuser

    def get_activities(self, activity_type=None):
        """获取活动列表"""
        activities = ActivityPage.objects.live()
        if activity_type:
            activities = activities.filter(activity_type=activity_type)
        return activities.order_by('-start_date', '-first_published_at')

    def get_future_activities(self):
        """获取未来活动"""
        return self.get_activities('future')

    def get_past_activities(self):
        """获取往期活动"""
        return self.get_activities('past')
    
    def get_all_activities(self):
        """获取所有活动"""
        return ActivityPage.objects.live().order_by('-start_date', '-first_published_at')

    class Meta:
        verbose_name = "活动列表页面"
        verbose_name_plural = "活动列表页面"
        permissions = [
            ("can_publish_activitiespage", "Can publish activities pages"),
            ("can_unpublish_activitiespage", "Can unpublish activities pages"),
        ]
    
    template = "pages/activities_page.html"

    def serve(self, request):
        """使用自定义视图渲染页面"""
        from .views import ActivitiesPageDetailView
        view = ActivitiesPageDetailView()
        view.request = request
        view.kwargs = {'slug': self.slug}
        return view.get(request)
    
    def __str__(self):
        return self.title


class StaticPage(Page):
    """Static page model"""
    # 添加封面图片字段
    cover_image = models.ForeignKey(
        Image,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
        verbose_name="封面图片"
    )
    
    # 模块化内容（中文）
    content = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容")
    
    # 摘要（用于列表显示）（中文）
    summary = models.TextField(
        max_length=500, 
        blank=True, 
        verbose_name="页面摘要"
    )
    
    # 模块化内容（英文）
    content_en = StreamField([
        ('text_block', TextBlock()),
        ('image_block', ImageBlock()),
        ('heading', CharBlock(form_classname="title", label="标题")),
        ('image', ImageChooserBlock(label="图片")),
        ('document', DocumentChooserBlock(label="文档")),
    ], use_json_field=True, blank=True, verbose_name="页面内容 (英文)")
    
    # 标题（英文）
    title_en = models.CharField(
        max_length=255, 
        blank=True, 
        verbose_name="页面标题 (英文)"
    )
    
    # 摘要（用于列表显示）（英文）
    summary_en = models.TextField(
        max_length=500, 
        blank=True, 
        verbose_name="页面摘要 (英文)"
    )

    # 自定义编辑界面，隐藏slug字段
    edit_handler = TabbedInterface([
        ObjectList([
            FieldPanel('title'),
            FieldPanel('cover_image'),
            FieldPanel('summary'),
            FieldPanel('content'),
        ], heading="内容 (中文)"),
        ObjectList([
            FieldPanel('title_en'),
            FieldPanel('summary_en'),
            FieldPanel('content_en'),
        ], heading="内容 (英文)"),
        ObjectList([
            FieldPanel('seo_title'),
            FieldPanel('search_description'),
        ], heading="推广"),
        ObjectList(Page.settings_panels, heading="设置"),
    ])

    def can_publish(self, user):
        """只有superuser才能发布页面"""
        return user.is_superuser

    def get_url(self, request=None):
        """重写URL生成方法，返回自定义的URL路径"""
        return f"/events/{self.slug}/"

    def get_full_url(self, request=None):
        """重写完整URL生成方法"""
        if request:
            return request.build_absolute_uri(self.get_url(request))
        return f"http://localhost:8000/events/{self.slug}/"

    class Meta:
        verbose_name = "静态页面"
        verbose_name_plural = "静态页面"
        permissions = [
            ("can_publish_staticpage", "Can publish static pages"),
            ("can_unpublish_staticpage", "Can unpublish static pages"),
        ]
    
    template = "pages/static_page.html"

    def __str__(self):
        return self.title


# 客户端静态内容（表由 SQL 创建，见 database/client_success_stories.sql、database/client_about_page.sql）
from .client_static_models import ClientSuccessStoriesMeta, ClientSuccessStoryItem  # noqa: E402,F401
