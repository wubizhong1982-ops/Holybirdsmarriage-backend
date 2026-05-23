"""客户会议问卷：后台题目维护仅超级管理员；期望问卷引用排除会议题目。"""
from django.http import JsonResponse

from holy_marriage_backend.business.meeting_questionnaire_constants import MEETING_QUESTIONNAIRE_NAME
from holy_marriage_backend.business.models import Questionnaires


def forbidden_meeting_questionnaire_edit():
    return JsonResponse(
        {'error': '客户会议问卷的题目仅超级管理员可维护'},
        status=403,
    )


def ensure_superuser_for_meeting_questionnaire(request, questionnaire_id):
    """
    若 questionnaire 为客户会议问卷，则仅超级用户可修改。
    问卷不存在时返回 None，由调用方继续校验。
    """
    if questionnaire_id is None:
        return None
    row = Questionnaires.objects.filter(id=questionnaire_id).values('name').first()
    if not row:
        return None
    if row['name'] == MEETING_QUESTIONNAIRE_NAME and not getattr(
        request.user, 'is_superuser', False
    ):
        return forbidden_meeting_questionnaire_edit()
    return None


def ensure_superuser_for_meeting_question_by_id(request, question_id):
    from holy_marriage_backend.business.models import Questions

    row = Questions.objects.filter(id=question_id).values('questionnaire_id').first()
    if not row:
        return None
    return ensure_superuser_for_meeting_questionnaire(request, row['questionnaire_id'])


def question_belongs_to_meeting_questionnaire(question) -> bool:
    qnid = getattr(question, 'questionnaire_id', None)
    if qnid is None:
        return False
    return Questionnaires.objects.filter(
        id=qnid, name=MEETING_QUESTIONNAIRE_NAME
    ).exists()
