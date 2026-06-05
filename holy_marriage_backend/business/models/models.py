import uuid

from django.db import models
from holy_marriage_backend.images.models import CustomImage

# ==============================================================================
# ENUM CHOICES - 根据数据库实际枚举定义
# ==============================================================================

# 问题类型枚举 / 答案类型枚举（共享同一个枚举）
QUESTION_TYPE_CHOICES = [
    ('short_text', '简短文本'),
    ('single_choice', '单选题'),
    ('multi_choice', '多选题'),
    ('range', '范围'),
    ('integer', '整数'),
]

# 问卷章节状态枚举
QUESTIONNAIRE_STATUS_CHOICES = [
    ('not_started', '未开始'),
    ('incompleted', '未完成'),
    ('completed', '已完成'),
]

# 会员等级枚举：1=Brown(免费), 2=Silver(付费), 3=Gold(付费)
MEMBERSHIP_LEVEL_CHOICES = [
    (1, 'Brown'),   # 免费，6个月展示
    (2, 'Silver'),  # 120$/12月
    (3, 'Gold'),    # 1200$/12月，100$/月×12
]

# 账号展示状态：仅 status=active 的客户在列表/筛选中展示
CLIENT_STATUS_CHOICES = [
    ('active', '展示中'),
    ('inactive', '已下架'),
]

# ==============================================================================
# MODELS
# ==============================================================================

class Clients(models.Model):
    id = models.UUIDField(primary_key=True)
    password_hash = models.TextField()
    phone = models.TextField(blank=True, null=True)
    email = models.TextField(unique=True, blank=True, null=True)
    is_verified = models.BooleanField()
    avatar = models.ForeignKey(
        CustomImage,
        on_delete=models.SET_NULL,
        null=True,
        blank=False,
        related_name='client_avatars',
        verbose_name='头像',
        db_column='avatar_id'
    )
    membership_level = models.IntegerField(
        choices=MEMBERSHIP_LEVEL_CHOICES,
        default=1,
        blank=True,
        null=True,
        verbose_name='会员等级',
        help_text='1=Brown, 2=Silver, 3=Gold'
    )
    # 展示状态：inactive 则不在列表/筛选中展示（Brown 满6个月未升级或手动下架）
    status = models.CharField(
        max_length=20,
        choices=CLIENT_STATUS_CHOICES,
        default='active',
        blank=True,
        db_column='status',
        verbose_name='展示状态',
    )
    # 置顶截止时间，用于「网站置顶展示」排序
    pinned_until = models.DateTimeField(blank=True, null=True, db_column='pinned_until', verbose_name='置顶截止')
    # Silver/Gold 会员有效期，到期自动降为 Brown
    membership_expires_at = models.DateTimeField(blank=True, null=True, db_column='membership_expires_at', verbose_name='会员有效期至')
    # Stripe 客户 ID，用于创建支付/订阅
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True, db_column='stripe_customer_id')
    # 当前 Stripe 订阅 ID（Silver/Gold 月付时使用），用于取消或续费
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True, db_column='stripe_subscription_id')
    # 特权会员有效期截止时间，NULL 表示非特权会员，超过此时间视为已过期
    supreme_expires_at = models.DateTimeField(blank=True, null=True, db_column='supreme_expires_at', verbose_name='特权会员有效期至')
    full_body_photo = models.ForeignKey(
        CustomImage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='client_full_body_photos',
        verbose_name='全身照片',
        db_column='full_body_photo_id'
    )
    # 照片是否公开（统一控制头像 + 全身照）：TRUE 对所有用户可见；FALSE 仅红娘/员工可见
    photos_public = models.BooleanField(
        default=True,
        db_column='photos_public',
        verbose_name='照片是否公开',
        help_text='True=对所有用户公开；False=仅红娘/员工可见，普通用户看到 null'
    )
    first_name = models.TextField(blank=True, null=True, verbose_name='名')
    last_name = models.TextField(blank=True, null=True, verbose_name='姓')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'clients'

    def __str__(self):
        # 使用 first_name + last_name 或 email 或 id
        if self.first_name or self.last_name:
            name = f"{self.first_name or ''} {self.last_name or ''}".strip()
            return name or self.email or str(self.id)
        return self.email or str(self.id)
    
    def get_full_name(self):
        """获取客户全名"""
        if self.first_name or self.last_name:
            return f"{self.first_name or ''} {self.last_name or ''}".strip()
        return None

    def get_client_images(self):
        """
        获取该客户端的所有图片（不包括头像）
        从 Client Images collection 中获取，但排除当前客户端的头像
        
        注意：这个方法目前返回 Client Images collection 中的所有图片（除了头像）。
        如果需要更精确的过滤（比如只返回属于特定客户端的图片），
        可能需要添加额外的字段或关联来标识图片属于哪个客户端。
        """
        from wagtail.models import Collection
        try:
            client_collection = Collection.objects.get(name='Client Images')
            queryset = CustomImage.objects.filter(collection=client_collection)
            # 排除当前客户端的头像
            if self.avatar_id:
                queryset = queryset.exclude(id=self.avatar_id)
            return queryset
        except Collection.DoesNotExist:
            return CustomImage.objects.none()

class ClientProfiles(models.Model):
    client = models.OneToOneField(
        'Clients', 
        models.DO_NOTHING, 
        primary_key=True,
        db_column='client_id'  # 明确指定数据库列名
    )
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


class UserClients(models.Model):
    """用户-客户关联表 - 存储用户负责的客户关系"""
    id = models.BigIntegerField(primary_key=True)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        db_column='user_id',
        related_name='assigned_clients',
        verbose_name='用户'
    )
    client = models.ForeignKey(
        'Clients',
        on_delete=models.CASCADE,
        db_column='client_id',
        related_name='assigned_users',
        verbose_name='客户'
    )
    assigned_at = models.DateTimeField(verbose_name='分配时间')
    is_primary = models.BooleanField(default=False, verbose_name='是否为主要负责人')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(verbose_name='创建时间')
    updated_at = models.DateTimeField(verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'user_clients'
        unique_together = (('user', 'client'),)  # 确保一个用户对一个客户只有一条记录
        indexes = [
            models.Index(fields=['user_id']),
            models.Index(fields=['client_id']),
            models.Index(fields=['is_primary']),
        ]

    def __str__(self):
        return f"{self.user} - {self.client}"


class QuestionOptions(models.Model):
    id = models.UUIDField(primary_key=True)
    question = models.ForeignKey('Questions', models.DO_NOTHING)
    order_index = models.IntegerField()
    label = models.TextField(verbose_name='选项文本（中文）')
    label_en = models.TextField(blank=True, null=True, verbose_name='选项文本（英文）')
    value = models.TextField(blank=True, null=True)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'question_options'
        unique_together = (('question', 'order_index'),)

    def __str__(self):
        return f"{self.label}"


class QuestionnaireSections(models.Model):
    id = models.UUIDField(primary_key=True)
    questionnaire = models.ForeignKey('Questionnaires', models.DO_NOTHING)
    key = models.TextField()
    name = models.TextField()
    cn_name = models.TextField(blank=True, null=True)
    order_index = models.IntegerField()
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'questionnaire_sections'
        unique_together = (('questionnaire', 'key'), ('questionnaire', 'order_index'),)

    def __str__(self):
        return f"{self.name or self.cn_name or self.key}"


class Questionnaires(models.Model):
    id = models.UUIDField(primary_key=True)
    name = models.TextField(unique=True)
    cn_name = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'questionnaires'

    def __str__(self):
        return f"{self.cn_name or self.name or self.id}"


class Questions(models.Model):
    """问题模型 - 支持多种问题类型"""
    id = models.UUIDField(primary_key=True)
    questionnaire = models.ForeignKey(Questionnaires, models.DO_NOTHING)
    section = models.ForeignKey(QuestionnaireSections, models.DO_NOTHING)
    order_index = models.IntegerField()
    prompt = models.TextField(verbose_name='问题内容（中文）')
    prompt_en = models.TextField(blank=True, null=True, verbose_name='问题内容（英文）')
    question_type = models.CharField(
        max_length=50,
        choices=QUESTION_TYPE_CHOICES,
        db_column='type',  # 数据库列名为 type
        verbose_name='题目类型',
        help_text='问题的类型：简短文本、单选题、多选题、范围题或整数'
    )
    is_required = models.BooleanField()
    placeholder = models.TextField(blank=True, null=True, verbose_name='占位符提示（中文）')
    placeholder_en = models.TextField(blank=True, null=True, verbose_name='占位符提示（英文）')
    config = models.JSONField(blank=True, null=True)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'questions'
        unique_together = (('section', 'order_index'),)
        ordering = ['section__order_index', 'order_index']

    def __str__(self):
        return f"{self.prompt[:50]}..." if len(self.prompt) > 50 else self.prompt


class ClientAnswers(models.Model):
    """客户端答案模型 - 支持多种答案类型"""
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey('Clients', models.DO_NOTHING)
    questionnaire = models.ForeignKey('Questionnaires', models.DO_NOTHING)
    section = models.ForeignKey('QuestionnaireSections', models.DO_NOTHING)
    question = models.ForeignKey('Questions', models.DO_NOTHING)
    answer_type = models.CharField(
        max_length=50,
        choices=QUESTION_TYPE_CHOICES,  # 使用相同的 choices
        db_column='answer_type',
        verbose_name='答案类型'
    )
    text_value = models.TextField(blank=True, null=True, verbose_name='文本答案')
    num_value = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True, verbose_name='数字答案')
    range_min = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True, verbose_name='范围最小值')
    range_max = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True, verbose_name='范围最大值')
    json_value = models.JSONField(blank=True, null=True, verbose_name='JSON答案')
    is_current = models.BooleanField(verbose_name='是否为当前答案')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_answers'
        unique_together = (('client', 'question', 'is_current'),)
        indexes = [
            models.Index(fields=['client', 'questionnaire']),
            models.Index(fields=['client', 'is_current']),
        ]

    def __str__(self):
        return f"{self.client} - {self.question}"

    def get_answer_value(self):
        """获取答案值 - 根据类型返回相应的字段值"""
        if self.answer_type == 'short_text':
            return self.text_value
        elif self.answer_type == 'integer':
            return self.num_value
        elif self.answer_type in ['single_choice', 'multi_choice']:
            return self.json_value
        return None


class ClientQuestionnaireStatus(models.Model):
    """客户端问卷状态模型 - 跟踪问卷完成进度"""
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey(Clients, models.DO_NOTHING)
    questionnaire = models.ForeignKey(Questionnaires, models.DO_NOTHING)
    section = models.ForeignKey(QuestionnaireSections, models.DO_NOTHING)
    status = models.CharField(
        max_length=50,
        choices=QUESTIONNAIRE_STATUS_CHOICES,
        db_column='status',
        verbose_name='问卷状态',
        help_text='章节状态：未开始、未完成或已完成'
    )
    next_unanswered_order = models.IntegerField(blank=True, null=True, verbose_name='下一个未答题序号')
    progress_pct = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name='完成进度百分比')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'client_questionnaire_status'
        unique_together = (('client', 'questionnaire', 'section'),)

    def __str__(self):
        return f"{self.client} - {self.questionnaire} ({self.get_status_display()})"


class ExpectationQuestionReference(models.Model):
    """期望问卷问题引用模型 - 存储期望问卷对注册问卷问题的引用"""
    id = models.UUIDField(primary_key=True)
    expectation_section = models.ForeignKey(
        QuestionnaireSections,
        on_delete=models.CASCADE,
        related_name='expectation_references',
        verbose_name='期望问卷章节',
        db_column='expectation_section_id'
    )
    referenced_question = models.ForeignKey(
        Questions,
        on_delete=models.CASCADE,
        related_name='expectation_references',
        verbose_name='引用的原问题',
        db_column='referenced_question_id'
    )
    order_index = models.IntegerField(verbose_name='顺序索引')
    created_at = models.DateTimeField(verbose_name='创建时间')
    updated_at = models.DateTimeField(verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'expectation_question_references'
        unique_together = (('expectation_section', 'order_index'),)
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['expectation_section', 'order_index']),
            models.Index(fields=['referenced_question']),
        ]

    def __str__(self):
        return f"期望问卷引用: {self.referenced_question.prompt[:50]}... (顺序: {self.order_index})"


class ExpectationQuestionConfig(models.Model):
    """期望问卷问题配置模型 - 存储期望条件的配置（数字范围或自定义选项）"""
    id = models.UUIDField(primary_key=True)
    expectation_reference = models.OneToOneField(
        ExpectationQuestionReference,
        on_delete=models.CASCADE,
        related_name='config',
        verbose_name='期望问卷引用',
        db_column='expectation_reference_id'
    )
    number_min = models.IntegerField(
        blank=True,
        null=True,
        verbose_name='数字最小值',
        help_text='数字类型问题的期望最小值（如年龄20-30中的20）'
    )
    number_max = models.IntegerField(
        blank=True,
        null=True,
        verbose_name='数字最大值',
        help_text='数字类型问题的期望最大值（如年龄20-30中的30）'
    )
    custom_options = models.JSONField(
        blank=True,
        null=True,
        verbose_name='自定义选项',
        help_text='选择题的自定义选项配置，格式：[{"label": "高中及以上", "label_en": "High School and Above", "covered_option_ids": ["id1", "id2"]}]'
    )
    created_at = models.DateTimeField(verbose_name='创建时间')
    updated_at = models.DateTimeField(verbose_name='更新时间')

    class Meta:
        managed = False
        db_table = 'expectation_question_configs'
        indexes = [
            models.Index(fields=['expectation_reference']),
        ]

    def __str__(self):
        if self.number_min is not None and self.number_max is not None:
            return f"数字范围: {self.number_min}-{self.number_max}"
        elif self.custom_options:
            return f"自定义选项: {len(self.custom_options)} 个"
        return f"期望条件配置: {self.expectation_reference}"


class ClientExpectationCriteriaWeight(models.Model):
    """用户期望条件权重：0=已答题未选入，1-5=选中的重要性（5 最重要，最多 5 条）。"""
    id = models.UUIDField(primary_key=True)
    client = models.ForeignKey(
        Clients,
        on_delete=models.CASCADE,
        related_name='expectation_criteria_weights',
        db_column='client_id',
    )
    expectation_reference = models.ForeignKey(
        ExpectationQuestionReference,
        on_delete=models.CASCADE,
        related_name='client_weights',
        db_column='expectation_reference_id',
    )
    weight = models.IntegerField(
        default=0,
        verbose_name='权重',
        help_text='0=未选入权重，1-5 表示选中的重要性（5 最重要）',
    )
    expectation_value = models.JSONField(
        blank=True,
        null=True,
        verbose_name='期望回答',
        help_text='integer: {"value": n}, range: {"min": n, "max": n}, choice: {"value": "x"} 或 {"values": ["a","b"]}',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'client_expectation_criteria_weights'
        unique_together = (('client', 'expectation_reference'),)


class Notes(models.Model):
    id = models.UUIDField(primary_key=True)
    user = models.ForeignKey('users.User', models.DO_NOTHING)
    client = models.ForeignKey(Clients, models.DO_NOTHING)
    title = models.TextField(blank=True, null=True)
    content = models.TextField(blank=True, null=True)
    tags = models.TextField(blank=True, null=True)  # This field type is a guess.
    is_deleted = models.BooleanField()
    meeting_section = models.ForeignKey(
        QuestionnaireSections,
        models.DO_NOTHING,
        blank=True,
        null=True,
        db_column='meeting_section_id',
        related_name='notes_meeting_section',
    )
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'notes'


class NoteMeetingQuestionnaireAnswers(models.Model):
    """员工在客户笔记中填写的会议问卷答案（数据库表 note_meeting_questionnaire_answers）"""

    id = models.UUIDField(primary_key=True)
    note = models.ForeignKey(
        Notes,
        models.DO_NOTHING,
        db_column='note_id',
        related_name='meeting_questionnaire_answers',
    )
    questionnaire = models.ForeignKey(Questionnaires, models.DO_NOTHING)
    section = models.ForeignKey(QuestionnaireSections, models.DO_NOTHING)
    question = models.ForeignKey(Questions, models.DO_NOTHING)
    answer_type = models.CharField(
        max_length=50,
        choices=QUESTION_TYPE_CHOICES,
        db_column='answer_type',
    )
    text_value = models.TextField(blank=True, null=True)
    num_value = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    range_min = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    range_max = models.DecimalField(max_digits=14, decimal_places=4, blank=True, null=True)
    json_value = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'note_meeting_questionnaire_answers'
        unique_together = (('note', 'question'),)


class ClientToken(models.Model):
    """客户登录Token模型 - 用于客户端API认证"""
    key = models.CharField(primary_key=True, max_length=64, verbose_name='Token密钥')
    client = models.ForeignKey(
        'Clients',
        on_delete=models.CASCADE,
        db_column='client_id',
        related_name='tokens',
        verbose_name='客户'
    )
    created_at = models.DateTimeField(verbose_name='创建时间')
    expires_at = models.DateTimeField(blank=True, null=True, verbose_name='过期时间')

    class Meta:
        managed = False
        db_table = 'client_tokens'
        indexes = [
            models.Index(fields=['client_id'], name='idx_cli_tokens_client'),
            models.Index(fields=['expires_at'], name='idx_cli_tokens_expires'),
        ]

    def save(self, *args, **kwargs):
        """保存时自动生成token key（如果未提供）"""
        if not self.key:
            import secrets
            self.key = secrets.token_urlsafe(48)  # 生成64字符的URL安全token
        if not self.created_at:
            from django.utils import timezone
            self.created_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Token for {self.client}"


class ClientVerificationToken(models.Model):
    """客户邮箱验证Token模型 - 用于邮箱验证"""
    key = models.CharField(primary_key=True, max_length=64, verbose_name='验证Token密钥')
    client = models.ForeignKey(
        'Clients',
        on_delete=models.CASCADE,
        db_column='client_id',
        related_name='verification_tokens',
        verbose_name='客户'
    )
    created_at = models.DateTimeField(verbose_name='创建时间')
    expires_at = models.DateTimeField(verbose_name='过期时间')

    class Meta:
        managed = False
        db_table = 'client_verification_tokens'
        indexes = [
            models.Index(fields=['client_id'], name='idx_cli_verify_token_client'),
            models.Index(fields=['expires_at'], name='idx_cli_verify_token_expires'),
        ]

    def save(self, *args, **kwargs):
        """保存时自动生成token key（如果未提供）"""
        if not self.key:
            import secrets
            self.key = secrets.token_urlsafe(48)  # 生成64字符的URL安全token
        if not self.created_at:
            from django.utils import timezone
            self.created_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Verification token for {self.client}"


class ClientActivityPurchase(models.Model):
    """客户购买 Wagtail 活动门票（Stripe Checkout 一次性支付）"""

    class Status(models.TextChoices):
        PENDING = "pending", "pending"
        PAID = "paid", "paid"
        FAILED = "failed", "failed"
        REFUNDED = "refunded", "refunded"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client = models.ForeignKey(
        Clients,
        on_delete=models.CASCADE,
        db_column="client_id",
        related_name="activity_purchases",
    )
    activity_id = models.CharField(max_length=100, db_index=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="usd")
    stripe_checkout_session_id = models.CharField(
        max_length=255, unique=True, null=True, blank=True
    )
    stripe_payment_intent_id = models.CharField(
        max_length=255, null=True, blank=True
    )
    ticket_token = models.CharField(max_length=64, unique=True, null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    # 票务确认邮件已发送时间，用于幂等：避免用户刷新成功页或 webhook 重发邮件
    ticket_email_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "client_activity_purchases"
        indexes = [
            models.Index(fields=["client_id", "activity_id"], name="idx_cap_client_activity"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["client", "activity_id"],
                condition=models.Q(status="paid"),
                name="uq_cap_one_paid_per_client_activity",
            ),
        ]

    def __str__(self):
        return f"{self.client_id} {self.activity_id} {self.status}"
