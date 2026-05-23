from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.views import View
from django.http import JsonResponse, Http404
from django.core.exceptions import PermissionDenied
from django.db import connection, transaction
from holy_marriage_backend.business.models import (
    Notes,
    Clients,
    NoteMeetingQuestionnaireAnswers,
    QuestionnaireSections,
    Questions,
)
from holy_marriage_backend.business.note_meeting_answers import (
    assert_section_belongs_to_meeting,
    clear_note_meeting_data,
    replace_note_meeting_answers,
    serialize_meeting_answers_for_note,
)
import json
import uuid
from datetime import datetime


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
                'meeting_section_id',
                'created_at', 'updated_at'
            )
            
            ms_ids = [
                n['meeting_section_id']
                for n in notes
                if n.get('meeting_section_id')
            ]
            section_labels = {}
            if ms_ids:
                for sec in QuestionnaireSections.objects.filter(id__in=ms_ids):
                    section_labels[str(sec.id)] = sec.cn_name or sec.name or ''

            # 标记哪些笔记是当前用户创建的
            notes_list = []
            for note in notes:
                msid = note.get('meeting_section_id')
                ms_key = str(msid) if msid else None
                notes_list.append({
                    'id': str(note['id']),
                    'user_id': note['user_id'],
                    'title': note.get('title', ''),
                    'content': note.get('content', ''),
                    'meeting_section_id': ms_key,
                    'meeting_section_label': section_labels.get(ms_key, '') if ms_key else '',
                    'created_at': note['created_at'],
                    'updated_at': note['updated_at'],
                    'is_owner': note['user_id'] == current_user_id,
                })
            
            context['notes'] = notes_list
            
            # 配置笔记表格列
            context['note_columns'] = [
                {'label': '标题', 'width': '160px'},
                {'label': '内容', 'width': '240px'},
                {'label': '会议章节', 'width': '120px'},
                {'label': '创建时间', 'width': '150px'},
                {'label': '创建人', 'width': '100px'},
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
                {'label': '标题', 'width': '160px'},
                {'label': '内容', 'width': '240px'},
                {'label': '会议章节', 'width': '120px'},
                {'label': '创建时间', 'width': '150px'},
                {'label': '创建人', 'width': '100px'},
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
                        'meeting_section_id',
                        'created_at', 'updated_at'
                    ).first()

                    if not note:
                        return JsonResponse({'error': '笔记不存在'}, status=404)

                    raw_id = note['id']
                    note['is_owner'] = note['user_id'] == current_user_id
                    note['id'] = str(note['id'])
                    msid = note.get('meeting_section_id')
                    note['meeting_section_id'] = str(msid) if msid else None
                    note['meeting_answers'] = serialize_meeting_answers_for_note(raw_id)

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
                    'meeting_section_id',
                    'created_at', 'updated_at'
                )

                notes_list = []
                for note in notes:
                    msid = note.get('meeting_section_id')
                    notes_list.append({
                        'id': str(note['id']),
                        'user_id': note['user_id'],
                        'title': note.get('title', ''),
                        'content': note.get('content', ''),
                        'tags': note.get('tags', ''),
                        'meeting_section_id': str(msid) if msid else None,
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

            meeting_section_id = data.get('meeting_section_id')
            meeting_answers = data.get('meeting_answers')
            if meeting_answers is not None and not isinstance(meeting_answers, list):
                return JsonResponse({'error': 'meeting_answers 须为数组'}, status=400)
            if meeting_answers and not meeting_section_id:
                return JsonResponse(
                    {'error': '填写会议问卷答案时必须选择章节 meeting_section_id'},
                    status=400,
                )

            sec_obj = None
            qn_obj = None
            if meeting_section_id:
                try:
                    sec_obj, qn_obj = assert_section_belongs_to_meeting(meeting_section_id)
                except ValueError as e:
                    return JsonResponse({'error': str(e)}, status=400)

            # 标题：优先使用前端传入（日期），否则当前日期
            raw_title = data.get('title')
            if raw_title and isinstance(raw_title, str) and raw_title.strip():
                note_title = raw_title.strip()
            else:
                note_title = datetime.now().strftime('%Y年%m月%d日')

            # 创建笔记
            note_id = uuid.uuid4()
            # 处理 tags（如果提供且不为空）
            tags_value = data.get('tags')
            if tags_value and isinstance(tags_value, str):
                tags_value = tags_value.strip() or None
            else:
                tags_value = None

            note = None
            try:
                with transaction.atomic():
                    note = Notes.objects.create(
                        id=note_id,
                        user_id=current_user_id,
                        client_id=client_id,
                        title=note_title,
                        content=data['content'].strip(),
                        tags=tags_value,
                        is_deleted=False,
                        meeting_section_id=sec_obj.id if sec_obj else None,
                        created_at=datetime.now(),
                        updated_at=datetime.now()
                    )
                    if sec_obj and qn_obj:
                        replace_note_meeting_answers(
                            note_id=note.id,
                            section=sec_obj,
                            questionnaire=qn_obj,
                            answers_payload=list(meeting_answers or []),
                        )
            except ValueError as e:
                return JsonResponse({'error': str(e)}, status=400)

            return JsonResponse({
                'id': str(note.id),
                'message': '笔记创建成功',
                'meeting_section_id': str(sec_obj.id) if sec_obj else None,
                'meeting_answers': serialize_meeting_answers_for_note(note.id),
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

            # 更新笔记正文
            if 'content' in data:
                note.content = data['content'].strip()
            if 'title' in data:
                title_value = data['title']
                note.title = title_value.strip() if title_value and isinstance(title_value, str) else None

            # 会议问卷：meeting_section_id / meeting_answers
            if 'meeting_section_id' in data or 'meeting_answers' in data:
                has_ms = 'meeting_section_id' in data
                has_ma = 'meeting_answers' in data
                if has_ma and data.get('meeting_answers') is not None and not isinstance(
                    data['meeting_answers'], list
                ):
                    return JsonResponse({'error': 'meeting_answers 须为数组'}, status=400)

                if has_ms and (data.get('meeting_section_id') is None or data.get('meeting_section_id') == ''):
                    clear_note_meeting_data(note.id)
                elif has_ms:
                    try:
                        sec_obj, qn_obj = assert_section_belongs_to_meeting(data['meeting_section_id'])
                    except ValueError as e:
                        return JsonResponse({'error': str(e)}, status=400)
                    old_sid = note.meeting_section_id
                    if has_ma:
                        try:
                            with transaction.atomic():
                                replace_note_meeting_answers(
                                    note_id=note.id,
                                    section=sec_obj,
                                    questionnaire=qn_obj,
                                    answers_payload=list(data.get('meeting_answers') or []),
                                )
                                Notes.objects.filter(id=note.id).update(
                                    meeting_section_id=sec_obj.id
                                )
                        except ValueError as e:
                            return JsonResponse({'error': str(e)}, status=400)
                    else:
                        if old_sid != sec_obj.id:
                            NoteMeetingQuestionnaireAnswers.objects.filter(note_id=note.id).delete()
                        Notes.objects.filter(id=note.id).update(meeting_section_id=sec_obj.id)
                    note.refresh_from_db()
                elif has_ma:
                    if not note.meeting_section_id:
                        return JsonResponse(
                            {'error': '请先选择会议问卷章节 meeting_section_id'},
                            status=400,
                        )
                    try:
                        sec_obj, qn_obj = assert_section_belongs_to_meeting(note.meeting_section_id)
                    except ValueError as e:
                        return JsonResponse({'error': str(e)}, status=400)
                    try:
                        replace_note_meeting_answers(
                            note_id=note.id,
                            section=sec_obj,
                            questionnaire=qn_obj,
                            answers_payload=list(data.get('meeting_answers') or []),
                        )
                    except ValueError as e:
                        return JsonResponse({'error': str(e)}, status=400)

            note.updated_at = datetime.now()
            note.save()

            return JsonResponse({
                'id': str(note.id),
                'message': '笔记更新成功',
                'meeting_section_id': str(note.meeting_section_id) if note.meeting_section_id else None,
                'meeting_answers': serialize_meeting_answers_for_note(note.id),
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


class ClientNotesReadonlyAPIView(LoginRequiredMixin, View):
    """客户笔记只读 API（用于客户列表入口，不校验 user_clients）。"""

    def get(self, request, client_id):
        """获取指定客户的全部未删除笔记（只读）。"""
        try:
            client = Clients.objects.filter(id=client_id).values(
                'id', 'first_name', 'last_name', 'email'
            ).first()
            if not client:
                return JsonResponse({'error': '客户不存在'}, status=404)

            client_name = (
                f"{client.get('first_name') or ''} {client.get('last_name') or ''}".strip()
                or client.get('email')
                or '未命名'
            )

            notes = Notes.objects.filter(
                client_id=client_id,
                is_deleted=False
            ).order_by('-created_at').values(
                'id', 'user_id', 'title', 'content', 'tags',
                'meeting_section_id',
                'created_at', 'updated_at'
            )

            notes_list = []
            for note in notes:
                msid = note.get('meeting_section_id')
                notes_list.append({
                    'id': str(note['id']),
                    'user_id': note['user_id'],
                    'title': note.get('title', ''),
                    'content': note.get('content', ''),
                    'tags': note.get('tags', ''),
                    'meeting_section_id': str(msid) if msid else None,
                    'created_at': note['created_at'].isoformat() if note['created_at'] else None,
                    'updated_at': note['updated_at'].isoformat() if note['updated_at'] else None,
                })

            return JsonResponse({
                'client': {
                    'id': str(client['id']),
                    'name': client_name,
                },
                'notes': notes_list,
            })
        except Exception as e:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                print(f"Error in ClientNotesReadonlyAPIView.get: {e}")
                traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)


class ClientNotesPublicView(LoginRequiredMixin, TemplateView):
    """客户笔记只读页面（客户列表入口，不校验 user_clients）。"""
    template_name = "pages/client_notes_public.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        client_id = self.kwargs.get('client_id')

        context['client'] = None
        context['notes'] = []

        try:
            client = Clients.objects.filter(id=client_id).values(
                'id', 'first_name', 'last_name', 'email'
            ).first()
            if not client:
                raise Http404("客户不存在")

            client_name = (
                f"{client.get('first_name') or ''} {client.get('last_name') or ''}".strip()
                or client.get('email')
                or '未命名'
            )
            context['client'] = {
                'id': str(client['id']),
                'name': client_name,
            }

            notes = Notes.objects.filter(
                client_id=client_id,
                is_deleted=False
            ).order_by('-created_at').values(
                'id', 'user_id', 'title', 'content', 'tags',
                'meeting_section_id',
                'created_at', 'updated_at'
            )

            ms_ids = [
                n['meeting_section_id']
                for n in notes
                if n.get('meeting_section_id')
            ]
            section_labels = {}
            if ms_ids:
                for sec in QuestionnaireSections.objects.filter(id__in=ms_ids):
                    section_labels[str(sec.id)] = sec.cn_name or sec.name or ''

            notes_list = []
            answer_question_ids = set()
            raw_answers_by_note = {}
            for note in notes:
                raw_id = note['id']
                answers = serialize_meeting_answers_for_note(raw_id)
                raw_answers_by_note[str(raw_id)] = answers
                for ans in answers:
                    qid = ans.get('question_id')
                    if qid:
                        answer_question_ids.add(qid)

            question_prompt_map = {}
            if answer_question_ids:
                for q in Questions.objects.filter(id__in=answer_question_ids).values('id', 'prompt'):
                    question_prompt_map[str(q['id'])] = (q.get('prompt') or '').strip()

            def _meeting_answer_to_text(answer_type, value):
                if value is None:
                    return '-'
                if answer_type == 'range' and isinstance(value, dict):
                    return f"{value.get('min', '-') } ~ {value.get('max', '-')}"
                if isinstance(value, list):
                    return '，'.join(str(v) for v in value) if value else '-'
                if isinstance(value, dict):
                    return json.dumps(value, ensure_ascii=False)
                return str(value)

            for note in notes:
                msid = note.get('meeting_section_id')
                ms_key = str(msid) if msid else None
                note_key = str(note['id'])
                meeting_answers_display = []
                for ans in raw_answers_by_note.get(note_key, []):
                    qid = ans.get('question_id')
                    meeting_answers_display.append({
                        'question_id': qid,
                        'prompt': question_prompt_map.get(qid) or f"题目 {qid}",
                        'answer_type': ans.get('answer_type'),
                        'value_text': _meeting_answer_to_text(ans.get('answer_type'), ans.get('value')),
                    })

                notes_list.append({
                    'id': note_key,
                    'user_id': note['user_id'],
                    'title': note.get('title', '') or '未命名笔记',
                    'content': note.get('content', ''),
                    'tags': note.get('tags', ''),
                    'meeting_section_label': section_labels.get(ms_key, '') if ms_key else '',
                    'meeting_answers_display': meeting_answers_display,
                    'created_at': note['created_at'],
                    'updated_at': note['updated_at'],
                })

            context['notes'] = notes_list
        except Http404:
            raise
        except Exception:
            import traceback
            from django.conf import settings
            if settings.DEBUG:
                traceback.print_exc()

        return context

