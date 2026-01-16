from django.db import models
import uuid

class Clients(models.Model):
    id = models.UUIDField(primary_key=True)
    first_name = models.TextField(blank=True, null=True)
    last_name = models.TextField(blank=True, null=True)
    password_hash = models.TextField()
    phone = models.TextField(blank=True, null=True)
    email = models.TextField(unique=True, blank=True, null=True)
    is_verified = models.BooleanField()
    avatar_id = models.BigIntegerField(blank=True, null=True)
    full_body_photo_id = models.BigIntegerField(blank=True, null=True)
    membership_level = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'clients'

class ClientActivityParticipations(models.Model):
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey('Clients', models.DO_NOTHING)
    activity = models.ForeignKey(Activities, models.DO_NOTHING)
    status = models.TextField()  # This field type is a guess.
    payment = models.ForeignKey('Payments', models.DO_NOTHING, blank=True, null=True)
    extra_form = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_activity_participations'
        unique_together = (('client', 'activity'),)


class ClientAnswerOptions(models.Model):
    id = models.UUIDField(primary_key=True)
    answer = models.ForeignKey('ClientAnswers', models.DO_NOTHING)
    option = models.ForeignKey('QuestionOptions', models.DO_NOTHING)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_answer_options'
        unique_together = (('answer', 'option'),)

class ClientAnswers(models.Model):
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey('Clients', models.DO_NOTHING)
    questionnaire = models.ForeignKey('Questionnaires', models.DO_NOTHING)
    section = models.ForeignKey('QuestionnaireSections', models.DO_NOTHING)
    question = models.ForeignKey('Questions', models.DO_NOTHING)
    answer_type = models.TextField()  # This field type is a guess.
    text_value = models.TextField(blank=True, null=True)
    num_value = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    range_min = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    range_max = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    json_value = models.JSONField(blank=True, null=True)
    is_current = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_answers'
        unique_together = (('client', 'question', 'is_current'),)

class ClientAnswerOptions(models.Model):
    id = models.UUIDField(primary_key=True)
    answer = models.ForeignKey('ClientAnswers', models.DO_NOTHING)
    option = models.ForeignKey('QuestionOptions', models.DO_NOTHING)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_answer_options'
        unique_together = (('answer', 'option'),)

class ClientProfiles(models.Model):
    client = models.OneToOneField('Clients', models.DO_NOTHING, primary_key=True)
    gender = models.TextField(blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    country = models.TextField(blank=True, null=True)
    postal_code = models.TextField(blank=True, null=True)
    income = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    city = models.TextField(blank=True, null=True)  # ✅ 新增字段
    other_info = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False  
        db_table = 'client_profiles'


class Notes(models.Model):
    id = models.UUIDField(primary_key=True)
    user = models.ForeignKey('Users', models.DO_NOTHING)
    client = models.ForeignKey(Clients, models.DO_NOTHING)
    title = models.TextField(blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    tags = models.TextField(blank=True, null=True)  # This field type is a guess.
    is_deleted = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'notes'


class UserQuestionnaireStatus(models.Model):
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey(Clients, models.DO_NOTHING)
    questionnaire = models.ForeignKey(Questionnaires, models.DO_NOTHING)
    section = models.ForeignKey(QuestionnaireSections, models.DO_NOTHING)
    status = models.TextField()  # This field type is a guess.
    next_unanswered_order = models.IntegerField(blank=True, null=True)
    progress_pct = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'user_questionnaire_status'
        unique_together = (('client', 'questionnaire', 'section'),)


class Payments(models.Model):
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey(Clients, models.DO_NOTHING)
    activity = models.ForeignKey(Activities, models.DO_NOTHING, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.TextField()  # This field type is a guess.
    status = models.TextField()  # This field type is a guess.
    provider_txn_id = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'payments'