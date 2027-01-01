from django.conf import settings
from django.db import models


class MemorySettings(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="memory_settings",
    )
    auto_learn = models.BooleanField(default=True)
    recall_enabled = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"settings:{self.user_id}"


class Memory(models.Model):
    KIND_CHOICES = (
        ("profile", "画像"),
        ("fact", "事实"),
        ("episode", "情节"),
        ("constraint", "约束"),
    )
    SOURCE_CHOICES = (
        ("user_explicit", "用户明示"),
        ("user_edit", "用户修改"),
        ("session_summary", "会话摘要"),
        ("extracted", "自动学习"),
    )
    STATUS_CHOICES = (
        ("active", "有效"),
        ("pending", "待确认"),
        ("superseded", "已替换"),
        ("forgotten", "已删除"),
    )
    SENSITIVITY_CHOICES = (
        ("normal", "普通"),
        ("sensitive", "敏感"),
        ("secret", "不入库"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="memories",
    )
    kind = models.CharField(max_length=16, choices=KIND_CHOICES, default="fact")
    content = models.TextField()
    source = models.CharField(max_length=32, choices=SOURCE_CHOICES, default="user_explicit")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="active")
    sensitivity = models.CharField(max_length=16, choices=SENSITIVITY_CHOICES, default="normal")
    session_id = models.CharField(max_length=32, blank=True, default="")
    turn_id = models.CharField(max_length=32, blank=True, default="")
    embedding = models.JSONField(null=True, blank=True)
    embedding_model = models.CharField(max_length=80, blank=True, default="")
    pinned = models.BooleanField(default=False)
    do_not_mention = models.BooleanField(default=False)
    expires_at = models.DateTimeField(null=True, blank=True)
    last_recalled_at = models.DateTimeField(null=True, blank=True)
    supersedes = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="replacements",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        verbose_name_plural = "memories"

    def __str__(self) -> str:
        return f"{self.user_id}:{self.kind}:{self.content[:24]}"
