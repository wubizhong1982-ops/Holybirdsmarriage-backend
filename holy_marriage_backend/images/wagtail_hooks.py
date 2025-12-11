from wagtail import hooks
from wagtail.images import get_image_model
from wagtail.images.views import images as images_views
from wagtail.models import Collection


def get_client_collection_ids():
    """获取 Client Images collection 及其所有子 collection 的 ID"""
    try:
        client_collection = Collection.objects.get(name='Client Images')
        return list(client_collection.get_descendants(True).values_list('id', flat=True))
    except Collection.DoesNotExist:
        return []


@hooks.register('construct_image_chooser_queryset')
def exclude_client_images_from_chooser(images, request):
    """
    在图片选择器中排除 Client Images collection 的图片
    这样 CMS 编辑时不会看到客户端上传的图片
    """
    client_collection_ids = get_client_collection_ids()
    if client_collection_ids:
        images = images.exclude(collection_id__in=client_collection_ids)
    return images


# 保存原始的 get_queryset 方法
_original_get_queryset = images_views.IndexView.get_queryset


# 重写 IndexView 的 get_queryset 方法来过滤图片
def filtered_get_queryset(self):
    """过滤掉 Client Images collection 的图片"""
    qs = _original_get_queryset(self)
    client_collection_ids = get_client_collection_ids()
    if client_collection_ids:
        qs = qs.exclude(collection_id__in=client_collection_ids)
    return qs


# 替换 Wagtail 的 IndexView.get_queryset 方法
images_views.IndexView.get_queryset = filtered_get_queryset

