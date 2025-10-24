from django.core.management.base import BaseCommand
from holy_marriage_backend.pages.models import ActivitiesPage
from wagtail.models import Page


class Command(BaseCommand):
    help = 'Create the Activities page'

    def handle(self, *args, **options):
        # 检查是否已经存在ActivitiesPage
        existing = ActivitiesPage.objects.filter(slug='activities').first()
        if existing:
            self.stdout.write(
                self.style.WARNING('ActivitiesPage already exists: %s' % existing.title)
            )
            return

        # 获取根页面
        root = Page.get_first_root_node()
        if not root:
            self.stdout.write(
                self.style.ERROR('No root page found')
            )
            return

        # 创建ActivitiesPage
        activities_page = ActivitiesPage(
            title='精彩活动',
            slug='activities',
            page_title='精彩活动',
            page_subtitle='探索我们的精彩活动，发现更多美好时光'
        )
        
        root.add_child(instance=activities_page)
        activities_page.save_revision().publish()
        
        self.stdout.write(
            self.style.SUCCESS('ActivitiesPage created successfully!')
        )
