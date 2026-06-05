"""邮件发送工具。

提供两个核心函数：

* :func:`send_bulk_emails` —— 群发邮件，单条 SMTP 连接复用 + 多批次线程并发，
  避免每封邮件单独握手，显著提升吞吐。
* :func:`send_email_async` —— 后台线程异步发送单封邮件，避免阻塞主请求
  （注册验证、密码重置等场景）。

项目当前未启用 Celery，因此异步采用 ``threading`` 实现；
线程内会主动关闭过期的 Django DB 连接，避免连接泄露。
"""

from __future__ import annotations

import logging
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Iterable, List, Optional, Sequence

from django.conf import settings
from django.core import mail
from django.core.mail import EmailMultiAlternatives
from django.db import close_old_connections

logger = logging.getLogger(__name__)


DEFAULT_BATCH_SIZE = 50
DEFAULT_MAX_WORKERS = 5
MAX_FAILED_DETAILS = 50


@dataclass
class BulkEmailResult:
    """群发结果汇总。"""

    total: int = 0
    success_count: int = 0
    failed_count: int = 0
    failed_details: List[dict] = field(default_factory=list)


def _html_to_text(html: str) -> str:
    text = re.sub(r"<[^>]+>", "", html or "").strip()
    return text or " "


def _send_batch(
    recipients: Sequence[str],
    subject: str,
    body_text: str,
    body_html: Optional[str],
    from_email: str,
) -> List[dict]:
    """复用同一条 SMTP 连接，串行发送一批收件人。返回失败列表。"""
    failed: List[dict] = []
    try:
        with mail.get_connection() as connection:
            for recipient in recipients:
                try:
                    msg = EmailMultiAlternatives(
                        subject=subject,
                        body=body_text,
                        from_email=from_email,
                        to=[recipient],
                        connection=connection,
                    )
                    if body_html:
                        msg.attach_alternative(body_html, "text/html")
                    msg.send()
                except Exception as exc:  # noqa: BLE001
                    logger.error(
                        "邮件发送失败 - 收件人: %s, 错误: %s",
                        recipient, exc, exc_info=True,
                    )
                    failed.append({"email": recipient, "error": str(exc)})
    except Exception as exc:  # noqa: BLE001
        logger.error("SMTP 连接级失败: %s", exc, exc_info=True)
        already_failed = {f["email"] for f in failed}
        for recipient in recipients:
            if recipient not in already_failed:
                failed.append({"email": recipient, "error": f"SMTP 连接失败: {exc}"})
    return failed


def send_bulk_emails(
    recipients: Iterable[str],
    subject: str,
    body_html: Optional[str] = None,
    body_text: Optional[str] = None,
    from_email: Optional[str] = None,
    batch_size: int = DEFAULT_BATCH_SIZE,
    max_workers: int = DEFAULT_MAX_WORKERS,
) -> BulkEmailResult:
    """群发邮件。

    - 同一批次内复用一条 SMTP 连接（减少 TLS/AUTH 握手开销）。
    - 多个批次通过线程池并发投递（提升整体吞吐）。

    每个 worker 各自打开自己的 SMTP 连接，``max_workers`` 即同时打开的连接数，
    请控制在邮件服务商允许的范围内（Gmail/QQ/163 等一般 ≤ 10）。
    """
    recipient_list = [r for r in recipients if r]
    total = len(recipient_list)
    if total == 0:
        return BulkEmailResult()

    if body_html is None and body_text is None:
        raise ValueError("body_html 与 body_text 不能同时为空")

    if body_text is None:
        body_text = _html_to_text(body_html or "")

    sender = from_email or settings.DEFAULT_FROM_EMAIL

    batches = [
        recipient_list[i : i + batch_size]
        for i in range(0, total, batch_size)
    ]

    failed: List[dict] = []
    if len(batches) == 1 or max_workers <= 1:
        for batch in batches:
            failed.extend(_send_batch(batch, subject, body_text, body_html, sender))
    else:
        workers = min(max_workers, len(batches))
        with ThreadPoolExecutor(
            max_workers=workers, thread_name_prefix="bulk-email"
        ) as pool:
            futures = [
                pool.submit(_send_batch, batch, subject, body_text, body_html, sender)
                for batch in batches
            ]
            try:
                for future in as_completed(futures):
                    failed.extend(future.result())
            finally:
                close_old_connections()

    failed_count = len(failed)
    success_count = total - failed_count
    logger.info(
        "群发邮件完成 - 总数: %s, 成功: %s, 失败: %s, 批数: %s, 并发: %s",
        total, success_count, failed_count, len(batches),
        min(max_workers, len(batches)),
    )
    return BulkEmailResult(
        total=total,
        success_count=success_count,
        failed_count=failed_count,
        failed_details=failed[:MAX_FAILED_DETAILS],
    )


def send_email_async(
    subject: str,
    recipient: str,
    body_text: str,
    body_html: Optional[str] = None,
    from_email: Optional[str] = None,
) -> None:
    """在后台线程发送一封邮件，不阻塞调用方。

    适用于注册验证、密码重置等单封事务邮件——主请求线程不应等待 SMTP。

    注意：
    - 使用 daemon 线程，进程退出时会被打断，对单封邮件可接受。
    - 线程内会关闭过期的 Django DB 连接，避免连接泄露。
    """
    sender = from_email or settings.DEFAULT_FROM_EMAIL

    def _run() -> None:
        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=body_text,
                from_email=sender,
                to=[recipient],
            )
            if body_html:
                msg.attach_alternative(body_html, "text/html")
            msg.send(fail_silently=False)
            logger.info("异步邮件发送成功: %s", recipient)
        except Exception as exc:  # noqa: BLE001
            logger.error(
                "异步邮件发送失败 - 收件人: %s, 错误: %s",
                recipient, exc, exc_info=True,
            )
        finally:
            close_old_connections()

    threading.Thread(
        target=_run,
        name=f"async-email:{recipient}",
        daemon=True,
    ).start()
