"""员工端：客户会议问卷章节与题目（只读，供笔记填写下拉）"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View

from holy_marriage_backend.business.api.views import enrich_question_with_image_urls
from holy_marriage_backend.business.models import Questions
from holy_marriage_backend.business.note_meeting_answers import meeting_questionnaire_or_none


class MeetingQuestionnaireSectionsAPIView(LoginRequiredMixin, View):
    """GET 会议问卷的章节列表"""

    def get(self, request):
        qn = meeting_questionnaire_or_none()
        if not qn:
            return JsonResponse({'questionnaire_id': None, 'sections': []})

        from holy_marriage_backend.business.models import QuestionnaireSections

        sections = QuestionnaireSections.objects.filter(
            questionnaire_id=qn.id,
            is_active=True,
        ).order_by('order_index')
        out = []
        for s in sections:
            out.append(
                {
                    'id': str(s.id),
                    'key': s.key,
                    'name': s.name or '',
                    'cn_name': s.cn_name or s.name or '',
                    'order_index': s.order_index,
                }
            )
        return JsonResponse(
            {
                'questionnaire_id': str(qn.id),
                'sections': out,
            }
        )


class MeetingQuestionnaireSectionQuestionsAPIView(LoginRequiredMixin, View):
    """GET 某会议章节下的题目（结构与问题管理列表类似，仅只读）"""

    def get(self, request, section_id):
        from holy_marriage_backend.business.note_meeting_answers import (
            assert_section_belongs_to_meeting,
        )

        try:
            sec, _qn = assert_section_belongs_to_meeting(section_id)
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        questions = Questions.objects.filter(
            section_id=sec.id,
            is_active=True,
        ).order_by('order_index')
        english_data = {}
        q_ids = [q.id for q in questions]
        if q_ids:
            try:
                from django.db import connection

                with connection.cursor() as cursor:
                    placeholders = ','.join(['%s'] * len(q_ids))
                    cursor.execute(
                        f"""
                        SELECT id, prompt_en, placeholder_en
                        FROM questions
                        WHERE id IN ({placeholders})
                        """,
                        q_ids,
                    )
                    for row in cursor.fetchall():
                        english_data[row[0]] = {
                            'prompt_en': row[1] or '',
                            'placeholder_en': row[2] or '',
                        }
            except Exception:
                pass

        payload = []
        for question in questions:
            en = english_data.get(
                question.id, {'prompt_en': '', 'placeholder_en': ''}
            )
            q_dict = {
                'id': str(question.id),
                'order_index': question.order_index,
                'prompt': question.prompt,
                'prompt_en': en['prompt_en'],
                'question_type': question.question_type,
                'is_required': question.is_required,
                'placeholder': getattr(question, 'placeholder', None),
                'placeholder_en': en['placeholder_en'],
                'config': question.config or {},
                'is_active': question.is_active,
            }
            payload.append(enrich_question_with_image_urls(q_dict))

        return JsonResponse(
            {
                'section_id': str(sec.id),
                'questions': payload,
            }
        )
