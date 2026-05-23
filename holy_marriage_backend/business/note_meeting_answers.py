"""笔记上的客户会议问卷答案：校验、写入、序列化"""
from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any

from django.utils import timezone

from holy_marriage_backend.business.meeting_questionnaire_constants import MEETING_QUESTIONNAIRE_NAME
from holy_marriage_backend.business.models import (
    NoteMeetingQuestionnaireAnswers,
    Questions,
    QuestionnaireSections,
    Questionnaires,
)


def meeting_questionnaire_or_none():
    return Questionnaires.objects.filter(
        name=MEETING_QUESTIONNAIRE_NAME,
        is_active=True,
    ).first()


def assert_section_belongs_to_meeting(section_id) -> tuple[QuestionnaireSections, Questionnaires]:
    sec = (
        QuestionnaireSections.objects.select_related("questionnaire")
        .filter(id=section_id, is_active=True)
        .first()
    )
    if not sec:
        raise ValueError("会议问卷章节不存在或已停用")
    if sec.questionnaire.name != MEETING_QUESTIONNAIRE_NAME:
        raise ValueError("所选章节不属于客户会议问卷")
    return sec, sec.questionnaire


def _parse_one_answer(
    question: Questions,
    atype: str,
    value: Any,
) -> dict[str, Any]:
    text_value = None
    num_value = None
    range_min = None
    range_max = None
    json_value = None

    if atype == "short_text":
        text_value = str(value).strip() if value is not None else None
    elif atype == "integer":
        try:
            num_value = float(value) if value is not None else None
        except (TypeError, ValueError) as e:
            raise ValueError(f"题目 {question.id} 整数答案无效") from e
    elif atype == "range":
        if isinstance(value, dict) and "min" in value and "max" in value:
            try:
                range_min = float(value["min"])
                range_max = float(value["max"])
            except (TypeError, ValueError) as e:
                raise ValueError(f"题目 {question.id} 范围答案无效") from e
        else:
            raise ValueError(f"题目 {question.id} 范围题须为 {{min,max}}")
    elif atype in ("single_choice", "multi_choice"):
        json_value = value
        if json_value is not None and not isinstance(
            json_value, (list, dict, str, int, float)
        ):
            raise ValueError(f"题目 {question.id} 选择题答案格式无效")
    else:
        raise ValueError(f"不支持的答案类型: {atype}")

    return {
        "text_value": text_value,
        "num_value": num_value,
        "range_min": range_min,
        "range_max": range_max,
        "json_value": json_value,
    }


def replace_note_meeting_answers(
    *,
    note_id,
    section: QuestionnaireSections,
    questionnaire: Questionnaires,
    answers_payload: list[dict[str, Any]],
) -> None:
    """删除该笔记原答案并写入新答案；answers_payload: {question_id, answer_type, value}"""
    qn_id = questionnaire.id
    sec_id = section.id
    question_ids_in_section = set(
        Questions.objects.filter(
            section_id=sec_id,
            questionnaire_id=qn_id,
            is_active=True,
        ).values_list("id", flat=True)
    )

    now = timezone.now()
    rows: list[NoteMeetingQuestionnaireAnswers] = []

    for idx, item in enumerate(answers_payload):
        if not isinstance(item, dict):
            raise ValueError(f"answers[{idx}] 须为对象")
        qid = item.get("question_id")
        atype = item.get("answer_type")
        value = item.get("value")
        if not qid:
            raise ValueError(f"answers[{idx}] 缺少 question_id")
        try:
            quid = uuid.UUID(str(qid))
        except (ValueError, TypeError) as e:
            raise ValueError(f"answers[{idx}] question_id 无效") from e

        if quid not in question_ids_in_section:
            raise ValueError(f"题目 {qid} 不属于所选章节")

        try:
            question = Questions.objects.get(id=quid, section_id=sec_id)
        except Questions.DoesNotExist as e:
            raise ValueError(f"题目 {qid} 不存在") from e

        if atype != question.question_type:
            raise ValueError(
                f"题目 {qid} 答案类型与题目不一致，期望 {question.question_type}"
            )

        parsed = _parse_one_answer(question, atype, value)
        rows.append(
            NoteMeetingQuestionnaireAnswers(
                id=uuid.uuid4(),
                note_id=note_id,
                questionnaire_id=qn_id,
                section_id=sec_id,
                question_id=quid,
                answer_type=atype,
                text_value=parsed["text_value"],
                num_value=(
                    Decimal(str(parsed["num_value"]))
                    if parsed["num_value"] is not None
                    else None
                ),
                range_min=(
                    Decimal(str(parsed["range_min"]))
                    if parsed["range_min"] is not None
                    else None
                ),
                range_max=(
                    Decimal(str(parsed["range_max"]))
                    if parsed["range_max"] is not None
                    else None
                ),
                json_value=parsed["json_value"],
                created_at=now,
                updated_at=now,
            )
        )

    NoteMeetingQuestionnaireAnswers.objects.filter(note_id=note_id).delete()
    if rows:
        NoteMeetingQuestionnaireAnswers.objects.bulk_create(rows)


def serialize_meeting_answers_for_note(note_id) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for a in NoteMeetingQuestionnaireAnswers.objects.filter(note_id=note_id).order_by(
        "question_id"
    ):
        val: Any = None
        if a.answer_type == "short_text":
            val = a.text_value
        elif a.answer_type == "integer":
            val = float(a.num_value) if a.num_value is not None else None
        elif a.answer_type == "range":
            val = (
                {"min": float(a.range_min), "max": float(a.range_max)}
                if a.range_min is not None and a.range_max is not None
                else None
            )
        elif a.answer_type in ("single_choice", "multi_choice"):
            val = a.json_value
        out.append(
            {
                "question_id": str(a.question_id),
                "answer_type": a.answer_type,
                "value": val,
            }
        )
    return out


def clear_note_meeting_data(note_id) -> None:
    """清空笔记上的会议章节与答案。"""
    from holy_marriage_backend.business.models import Notes

    NoteMeetingQuestionnaireAnswers.objects.filter(note_id=note_id).delete()
    Notes.objects.filter(id=note_id).update(meeting_section_id=None)
