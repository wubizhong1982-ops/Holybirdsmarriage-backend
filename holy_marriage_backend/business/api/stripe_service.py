"""
Stripe 会员付费：创建 Customer、Checkout Session（一次性或订阅）。
Silver: 月付 10 USD x 12 或 年付 120 USD 一次性
Gold: 月付 100 USD x 12，第 12 次后自动停止（在 webhook 中处理）
"""
import logging
from datetime import timedelta
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)


def get_stripe():
    if not getattr(settings, "STRIPE_SECRET_KEY", None):
        raise ValueError("STRIPE_SECRET_KEY is not set")
    import stripe
    stripe.api_key = settings.STRIPE_SECRET_KEY
    return stripe


def get_or_create_stripe_customer(client):
    """为客户创建或返回已有 Stripe Customer ID"""
    if client.stripe_customer_id:
        return client.stripe_customer_id
    try:
        stripe = get_stripe()
        customer = stripe.Customer.create(
            email=client.email or "",
            name=f"{client.first_name or ''} {client.last_name or ''}".strip() or None,
            metadata={"client_id": str(client.id)},
        )
        client.stripe_customer_id = customer.id
        client.save(update_fields=["stripe_customer_id"])
        return customer.id
    except Exception as e:
        logger.exception("Stripe Customer create failed: %s", e)
        raise


def create_checkout_session(client, membership_level, plan):
    """
    创建 Stripe Checkout Session。
    membership_level: 2=Silver, 3=Gold
    plan: 'silver_monthly' | 'silver_yearly' | 'gold_monthly'
    返回 session.url 用于前端跳转。
    """
    stripe = get_stripe()
    customer_id = get_or_create_stripe_customer(client)
    success_url = getattr(settings, "STRIPE_SUCCESS_URL", "") or "http://localhost:3000/membership/success"
    cancel_url = getattr(settings, "STRIPE_CANCEL_URL", "") or "http://localhost:3000/membership"

    metadata = {
        "client_id": str(client.id),
        "membership_level": str(membership_level),
        "plan": plan,
    }

    if plan == "silver_yearly":
        # 一次性 120 USD
        price_id = getattr(settings, "STRIPE_SILVER_YEARLY_PRICE_ID", None)
        if not price_id:
            raise ValueError("STRIPE_SILVER_YEARLY_PRICE_ID is not set")
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="payment",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            client_reference_id=str(client.id),
            metadata=metadata,
        )
    elif plan == "silver_monthly":
        price_id = getattr(settings, "STRIPE_SILVER_MONTHLY_PRICE_ID", None)
        if not price_id:
            raise ValueError("STRIPE_SILVER_MONTHLY_PRICE_ID is not set")
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            client_reference_id=str(client.id),
            metadata=metadata,
            subscription_data={"metadata": metadata},
        )
    elif plan == "gold_monthly":
        price_id = getattr(settings, "STRIPE_GOLD_MONTHLY_PRICE_ID", None)
        if not price_id:
            raise ValueError("STRIPE_GOLD_MONTHLY_PRICE_ID is not set")
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            client_reference_id=str(client.id),
            metadata=metadata,
            subscription_data={"metadata": metadata},
        )
    elif plan == "gold_yearly":
        price_id = getattr(settings, "STRIPE_GOLD_YEARLY_PRICE_ID", None)
        if not price_id:
            raise ValueError("STRIPE_GOLD_YEARLY_PRICE_ID is not set")
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="payment",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            client_reference_id=str(client.id),
            metadata=metadata,
        )
    else:
        raise ValueError(f"Unknown plan: {plan}")

    return session


def create_checkout_session_supreme(client):
    """
    创建特权会员一次性支付 Checkout Session。
    使用 STRIPE_SUPREME_PRICE_ID，metadata 带 type=supreme、client_id。
    """
    stripe = get_stripe()
    customer_id = get_or_create_stripe_customer(client)
    success_url = getattr(settings, "STRIPE_SUCCESS_URL", "") or "http://localhost:3000/membership/success"
    cancel_url = getattr(settings, "STRIPE_CANCEL_URL", "") or "http://localhost:3000/membership"
    price_id = getattr(settings, "STRIPE_SUPREME_PRICE_ID", None)
    if not price_id:
        raise ValueError("STRIPE_SUPREME_PRICE_ID is not set")

    metadata = {
        "client_id": str(client.id),
        "type": "supreme",
    }
    session = stripe.checkout.Session.create(
        customer=customer_id,
        mode="payment",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=cancel_url,
        client_reference_id=str(client.id),
        metadata=metadata,
    )
    return session


def set_supreme_after_payment(client):
    """特权会员支付成功：设置 supreme_expires_at 为当前时间 + 30 天；若未过期则在原基础上 +30 天."""
    now = timezone.now()
    if client.supreme_expires_at and client.supreme_expires_at > now:
        client.supreme_expires_at = client.supreme_expires_at + timedelta(days=30)
    else:
        client.supreme_expires_at = now + timedelta(days=30)
    client.save(update_fields=["supreme_expires_at"])


def set_membership_after_payment(client, membership_level, plan, subscription_id=None):
    """
    支付成功后更新客户会员状态与有效期、置顶。
    Silver: 置顶 3 个月，展示 12 个月
    Gold: 置顶 12 个月，展示 12 个月
    """
    now = timezone.now()
    if membership_level == 2:  # Silver
        client.membership_level = 2
        client.membership_expires_at = now + timedelta(days=365)
        client.pinned_until = now + timedelta(days=90)  # 3 个月置顶
        client.status = "active"
    elif membership_level == 3:  # Gold
        client.membership_level = 3
        client.membership_expires_at = now + timedelta(days=365)
        client.pinned_until = now + timedelta(days=365)  # 12 个月置顶
        client.status = "active"
    else:
        return
    if subscription_id:
        client.stripe_subscription_id = subscription_id
    client.save(update_fields=["membership_level", "membership_expires_at", "pinned_until", "status", "stripe_subscription_id"])


def _activity_unit_amount_cents(amount) -> int:
    """Stripe 金额：美元小数 -> 美分整数。"""
    from decimal import Decimal, ROUND_HALF_UP

    d = amount if isinstance(amount, Decimal) else Decimal(str(amount))
    cents = (d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(cents)


def create_checkout_session_activity(client, activity_page):
    """
    活动门票：一次性支付 Checkout Session。
    币种固定为 settings.STRIPE_ACTIVITY_CURRENCY（默认 usd）。
    """
    from holy_marriage_backend.business.models import ClientActivityPurchase

    currency = getattr(settings, "STRIPE_ACTIVITY_CURRENCY", "usd").lower()
    if getattr(activity_page, "activity_type", None) == "past":
        raise ValueError("该活动已结束，无法购票")
    if not activity_page.cost or activity_page.cost <= 0:
        raise ValueError("该活动免费或尚未设置费用")

    if ClientActivityPurchase.objects.filter(
        client=client, activity_id=activity_page.activity_id, status=ClientActivityPurchase.Status.PAID
    ).exists():
        raise ValueError("您已购买过该活动门票")

    cents = _activity_unit_amount_cents(activity_page.cost)
    if currency == "usd" and cents < 50:
        raise ValueError("支付金额低于 Stripe 最低限额（0.50 USD）")

    stripe = get_stripe()
    customer_id = get_or_create_stripe_customer(client)
    frontend = getattr(settings, "FRONTEND_BASE_URL", "http://localhost:3000").rstrip("/")
    success_url = f"{frontend}/activity-payment-success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = (
        f"{frontend}/activity-checkout?activity_id={activity_page.activity_id}"
    )

    title = (activity_page.title or "Activity")[:240]
    metadata = {
        "type": "activity",
        "client_id": str(client.id),
        "activity_id": activity_page.activity_id,
    }

    purchase = ClientActivityPurchase.objects.create(
        client=client,
        activity_id=activity_page.activity_id,
        status=ClientActivityPurchase.Status.PENDING,
        amount=activity_page.cost,
        currency=currency,
    )
    metadata["purchase_id"] = str(purchase.id)
    try:
        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": currency,
                        "unit_amount": cents,
                        "product_data": {"name": title},
                    },
                    "quantity": 1,
                }
            ],
            success_url=success_url,
            cancel_url=cancel_url,
            client_reference_id=str(client.id),
            metadata=metadata,
        )
    except Exception:
        purchase.delete()
        raise
    purchase.stripe_checkout_session_id = session.id
    purchase.save(update_fields=["stripe_checkout_session_id"])

    return session


def finalize_activity_purchase_from_stripe_session(session_obj) -> bool:
    """
    根据 Stripe Checkout Session 将活动购票记为已支付并签发 ticket_token（幂等）。
    session_obj 可为 dict 或 Stripe Object。
    """
    import secrets

    from django.db import transaction
    from django.utils import timezone
    from holy_marriage_backend.business.models import ClientActivityPurchase

    def _get(k, default=None):
        if isinstance(session_obj, dict):
            return session_obj.get(k, default)
        return getattr(session_obj, k, default)

    metadata = _get("metadata") or {}
    if metadata.get("type") != "activity":
        return False

    sid = _get("id")
    purchase_id = metadata.get("purchase_id")
    try:
        if purchase_id:
            purchase = ClientActivityPurchase.objects.get(id=purchase_id)
        else:
            purchase = ClientActivityPurchase.objects.get(
                stripe_checkout_session_id=sid
            )
    except ClientActivityPurchase.DoesNotExist:
        logger.warning("Activity purchase not found session=%s purchase_id=%s", sid, purchase_id)
        return False

    pay_status = _get("payment_status")
    if pay_status != "paid":
        return False

    with transaction.atomic():
        locked = ClientActivityPurchase.objects.select_for_update().get(pk=purchase.pk)
        if locked.status == ClientActivityPurchase.Status.PAID:
            return True
        locked.status = ClientActivityPurchase.Status.PAID
        locked.paid_at = timezone.now()
        if not locked.ticket_token:
            locked.ticket_token = secrets.token_urlsafe(32)
        pi = _get("payment_intent")
        if pi:
            locked.stripe_payment_intent_id = pi if isinstance(pi, str) else getattr(pi, "id", str(pi))
        locked.save()
    return True


def cancel_subscription_if_exists(client):
    """取消当前 Stripe 订阅（降级时调用）"""
    if not client.stripe_subscription_id:
        return
    try:
        stripe = get_stripe()
        stripe.Subscription.modify(client.stripe_subscription_id, cancel_at_period_end=True)
        # 或立即取消: stripe.Subscription.delete(client.stripe_subscription_id)
    except Exception as e:
        logger.warning("Stripe subscription cancel failed: %s", e)
    client.stripe_subscription_id = None
    client.save(update_fields=["stripe_subscription_id"])
