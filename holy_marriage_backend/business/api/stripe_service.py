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
