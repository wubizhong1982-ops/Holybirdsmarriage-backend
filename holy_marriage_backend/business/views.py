from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.renderers import JSONRenderer
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.views import View
from django.http import JsonResponse, Http404
from django.core.exceptions import PermissionDenied
from django.db import connection
from .serializers import ActivityPageSerializer
from holy_marriage_backend.pages.models import ActivityPage
from holy_marriage_backend.business.models import Notes, Clients
import json
import uuid
from datetime import datetime


class ActivityPageViewSet(viewsets.ReadOnlyModelViewSet):
    """活动页面API - 只读"""
    queryset = ActivityPage.objects.live().public()
    serializer_class = ActivityPageSerializer
    permission_classes = [IsAuthenticated]
    renderer_classes = [JSONRenderer]  # 只使用JSON渲染器，禁用HTML渲染
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['activity_type']
    search_fields = ['title', 'summary', 'location']
    ordering_fields = ['start_date', 'first_published_at']
    ordering = ['-start_date']


class ClientNotesView(LoginRequiredMixin, TemplateView):
    """客户笔记列表页面视图"""
    template_name = "pages/client_notes.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        client_id = self.kwargs.get('client_id')
        current_user_id = self.request.user.id
        
        try:
            # 验证用户是否有权限查看该客户
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [current_user_id, client_id])
                has_permission = cursor.fetchone()[0] > 0
            
            if not has_permission:
                raise PermissionDenied("您无权查看该客户的笔记")
            
            # 获取客户信息
            try:
                client = Clients.objects.get(id=client_id)
                # 获取客户名称：优先使用 first_name + last_name，否则使用 email
                client_name = None
                if client.first_name or client.last_name:
                    client_name = f"{client.first_name or ''} {client.last_name or ''}".strip()
                if not client_name:
                    client_name = client.email or '未命名'
                
                context['client'] = {
                    'id': str(client.id),
                    'name': client_name,
                }
            except Clients.DoesNotExist:
                raise Http404("客户不存在")
            
            # 获取该客户的所有笔记（不限制用户，只过滤 is_deleted=False）
            notes = Notes.objects.filter(
                client_id=client_id,
                is_deleted=False
            ).order_by('-created_at').values(
                'id', 'user_id', 'title', 'content', 'tags', 
                'created_at', 'updated_at'
            )
            
            # 标记哪些笔记是当前用户创建的
            notes_list = []
            for note in notes:
                notes_list.append({
                    'id': str(note['id']),
                    'user_id': note['user_id'],
                    'title': note.get('title', ''),
                    'content': note.get('content', ''),
                    'created_at': note['created_at'],
                    'updated_at': note['updated_at'],
                    'is_owner': note['user_id'] == current_user_id,
                })
            
            context['notes'] = notes_list
            
            # 配置笔记表格列
            context['note_columns'] = [
                {'label': '标题', 'width': '200px'},
                {'label': '内容', 'width': '300px'},
                {'label': '创建时间', 'width': '150px'},
                {'label': '创建人', 'width': '120px'},
                {'label': '操作', 'width': '120px'},
            ]
            
        except Exception as e:
            context['notes'] = []
            context['client'] = None
            if hasattr(self.request, 'user') and self.request.user.is_authenticated:
                import traceback
                from django.conf import settings
                if settings.DEBUG:
                    print(f"Error in ClientNotesView: {e}")
                    traceback.print_exc()
        
        # 确保总是有列定义
        if 'note_columns' not in context:
            context['note_columns'] = [
                {'label': '标题', 'width': '200px'},
                {'label': '内容', 'width': '300px'},
                {'label': '创建时间', 'width': '150px'},
                {'label': '创建人', 'width': '120px'},
                {'label': '操作', 'width': '120px'},
            ]
        
        return context


class ClientNotesAPIView(LoginRequiredMixin, View):
    """客户笔记管理 API 视图 - 支持 GET, POST, PUT, DELETE"""
    
    def get(self, request, client_id, note_id=None):
        """获取笔记列表或单个笔记"""
        current_user_id = request.user.id
        
        try:
            # 验证用户是否有权限查看该客户
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [current_user_id, client_id])
                has_permission = cursor.fetchone()[0] > 0
            
            if not has_permission:
                return JsonResponse({'error': '您无权查看该客户的笔记'}, status=403)
            
            if note_id:
                # 获取单个笔记
                try:
                    note = Notes.objects.filter(
                        id=note_id,
                        client_id=client_id,
                        is_deleted=False
                    ).values(
                        'id', 'user_id', 'title', 'content', 'tags',
                        'created_at', 'updated_at'
                    ).first()
                    
                    if not note:
                        return JsonResponse({'error': '笔记不存在'}, status=404)
                    
                    note['is_owner'] = note['user_id'] == current_user_id
                    note['id'] = str(note['id'])
                    
                    return JsonResponse(note)
                except Exception as e:
                    return JsonResponse({'error': str(e)}, status=500)
            else:
                # 获取该客户的所有笔记
                notes = Notes.objects.filter(
                    client_id=client_id,
                    is_deleted=False
                ).order_by('-created_at').values(
                    'id', 'user_id', 'title', 'content', 'tags',
                    'created_at', 'updated_at'
                )
                
                notes_list = []
                for note in notes:
                    notes_list.append({
                        'id': str(note['id']),
                        'user_id': note['user_id'],
                        'title': note.get('title', ''),
                        'content': note.get('content', ''),
                        'tags': note.get('tags', ''),
                        'created_at': note['created_at'].isoformat() if note['created_at'] else None,
                        'updated_at': note['updated_at'].isoformat() if note['updated_at'] else None,
                        'is_owner': note['user_id'] == current_user_id,
                    })
                
                return JsonResponse({'notes': notes_list}, safe=False)
                
        except Exception as e:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error in ClientNotesAPIView.get: {e}")
                traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
    
    def post(self, request, client_id):
        """创建新笔记"""
        current_user_id = request.user.id
        
        try:
            # 验证用户是否有权限为该客户创建笔记
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [current_user_id, client_id])
                has_permission = cursor.fetchone()[0] > 0
            
            if not has_permission:
                return JsonResponse({'error': '您无权为该客户创建笔记'}, status=403)
            
            data = json.loads(request.body)
            
            # 验证必需字段
            if 'content' not in data or not data.get('content', '').strip():
                return JsonResponse({'error': '笔记内容不能为空'}, status=400)
            
            # 生成标题（当前日期）
            note_title = datetime.now().strftime('%Y年%m月%d日')
            
            # 创建笔记
            note_id = uuid.uuid4()
            # 处理 tags（如果提供且不为空）
            tags_value = data.get('tags')
            if tags_value and isinstance(tags_value, str):
                tags_value = tags_value.strip() or None
            else:
                tags_value = None
            
            note = Notes.objects.create(
                id=note_id,
                user_id=current_user_id,
                client_id=client_id,
                title=note_title,
                content=data['content'].strip(),
                tags=tags_value,
                is_deleted=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            
            return JsonResponse({
                'id': str(note.id),
                'message': '笔记创建成功'
            }, status=201)
            
        except Exception as e:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error in ClientNotesAPIView.post: {e}")
                traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
    
    def put(self, request, client_id, note_id):
        """更新笔记"""
        current_user_id = request.user.id
        
        try:
            # 验证用户是否有权限查看该客户
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [current_user_id, client_id])
                has_permission = cursor.fetchone()[0] > 0
            
            if not has_permission:
                return JsonResponse({'error': '您无权查看该客户的笔记'}, status=403)
            
            # 获取笔记
            try:
                note = Notes.objects.get(id=note_id, client_id=client_id, is_deleted=False)
            except Notes.DoesNotExist:
                return JsonResponse({'error': '笔记不存在'}, status=404)
            
            # 验证笔记归属：只有创建者可以编辑
            if note.user_id != current_user_id:
                return JsonResponse({'error': '您只能编辑自己的笔记'}, status=403)
            
            data = json.loads(request.body)
            
            # 更新笔记
            if 'content' in data:
                note.content = data['content'].strip()
            if 'title' in data:
                title_value = data['title']
                note.title = title_value.strip() if title_value and isinstance(title_value, str) else None
            # 移除 tags 处理，因为不再需要标签功能
            
            note.updated_at = datetime.now()
            note.save()
            
            return JsonResponse({
                'id': str(note.id),
                'message': '笔记更新成功'
            })
            
        except Exception as e:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error in ClientNotesAPIView.put: {e}")
                traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
    
    def delete(self, request, client_id, note_id):
        """删除笔记（软删除）"""
        current_user_id = request.user.id
        
        try:
            # 验证用户是否有权限查看该客户
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM user_clients 
                    WHERE user_id = %s AND client_id = %s
                """, [current_user_id, client_id])
                has_permission = cursor.fetchone()[0] > 0
            
            if not has_permission:
                return JsonResponse({'error': '您无权查看该客户的笔记'}, status=403)
            
            # 获取笔记
            try:
                note = Notes.objects.get(id=note_id, client_id=client_id, is_deleted=False)
            except Notes.DoesNotExist:
                return JsonResponse({'error': '笔记不存在'}, status=404)
            
            # 验证笔记归属：只有创建者可以删除
            if note.user_id != current_user_id:
                return JsonResponse({'error': '您只能删除自己的笔记'}, status=403)
            
            # 软删除
            note.is_deleted = True
            note.updated_at = datetime.now()
            note.save()
            
            return JsonResponse({'message': '笔记删除成功'})
            
        except Exception as e:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error in ClientNotesAPIView.delete: {e}")
                traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)

