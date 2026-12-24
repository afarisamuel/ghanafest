from decimal import Decimal
import stripe
from django.conf import settings
from django.db import transaction
from django.urls import reverse

from .emails import (
    send_shop_confirmation_email,
    send_ticket_confirmation_email,
    send_visa_request_confirmation_email,
)
from .models import Product, ShopOrder, TicketOrder, TicketTier, VisaInvitationRequest


def is_stripe_configured() -> bool:
    """Return True when a Stripe secret key is configured."""
    return bool(getattr(settings, 'STRIPE_SECRET_KEY', '').strip())


def _to_cents(amount: Decimal) -> int:
    return int((Decimal(str(amount)) * Decimal('100')).quantize(Decimal('1')))


def _configure_stripe():
    stripe.api_key = settings.STRIPE_SECRET_KEY


def create_ticket_checkout_session(request, order: TicketOrder):
    """Create a Stripe Checkout Session for a TicketOrder."""
    _configure_stripe()
    success_url = (
        request.build_absolute_uri(
            reverse('festival:ticket_confirmation', kwargs={'order_code': order.order_code})
        )
        + '?session_id={CHECKOUT_SESSION_ID}'
    )
    cancel_url = request.build_absolute_uri(
        reverse('festival:ticket_cancel', kwargs={'order_code': order.order_code})
    )

    session = stripe.checkout.Session.create(
        mode='payment',
        customer_email=order.email,
        line_items=[
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(order.ticket_tier.price),
                    'product_data': {
                        'name': f"GhanaFest Pass — {order.ticket_tier.name}",
                        'description': order.ticket_tier.subtitle,
                    },
                },
                'quantity': order.quantity,
            }
        ],
        metadata={
            'order_type': 'ticket',
            'order_code': order.order_code,
        },
        success_url=success_url,
        cancel_url=cancel_url,
    )
    order.stripe_session_id = session.id
    order.save(update_fields=['stripe_session_id'])
    return session


def create_visa_checkout_session(request, visa_req: VisaInvitationRequest):
    """Create a Stripe Checkout Session for a VisaInvitationRequest."""
    _configure_stripe()
    success_url = (
        request.build_absolute_uri(
            reverse('festival:visa_confirmation', kwargs={'request_code': visa_req.request_code})
        )
        + '?session_id={CHECKOUT_SESSION_ID}'
    )
    cancel_url = request.build_absolute_uri(
        reverse('festival:visa_cancel', kwargs={'request_code': visa_req.request_code})
    )

    session = stripe.checkout.Session.create(
        mode='payment',
        customer_email=visa_req.email,
        line_items=[
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(visa_req.amount_cad),
                    'product_data': {
                        'name': f"GhanaFest 2027 — {visa_req.get_package_type_display()}",
                        'description': f"Applicant: {visa_req.full_name} ({visa_req.request_code})",
                    },
                },
                'quantity': 1,
            }
        ],
        metadata={
            'order_type': 'visa',
            'order_code': visa_req.request_code,
        },
        success_url=success_url,
        cancel_url=cancel_url,
    )
    visa_req.stripe_session_id = session.id
    visa_req.save(update_fields=['stripe_session_id'])
    return session


def create_shop_checkout_session(request, order: ShopOrder):
    """Create a Stripe Checkout Session for a ShopOrder."""
    _configure_stripe()
    success_url = (
        request.build_absolute_uri(
            reverse('festival:shop_confirmation', kwargs={'order_code': order.order_code})
        )
        + '?session_id={CHECKOUT_SESSION_ID}'
    )
    cancel_url = request.build_absolute_uri(
        reverse('festival:shop_cancel', kwargs={'order_code': order.order_code})
    )

    line_items = []
    for item in order.items.select_related('product').all():
        title = item.product.name if not item.size else f"{item.product.name} ({item.size})"
        line_items.append(
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(item.unit_price),
                    'product_data': {
                        'name': title,
                    },
                },
                'quantity': item.quantity,
            }
        )

    if order.shipping_amount > 0:
        line_items.append(
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(order.shipping_amount),
                    'product_data': {'name': 'Canadian Tracked Shipping'},
                },
                'quantity': 1,
            }
        )

    if order.tax_amount > 0:
        line_items.append(
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(order.tax_amount),
                    'product_data': {'name': 'Estimated Taxes (GST/PST)'},
                },
                'quantity': 1,
            }
        )

    session = stripe.checkout.Session.create(
        mode='payment',
        customer_email=order.email,
        line_items=line_items,
        metadata={
            'order_type': 'shop',
            'order_code': order.order_code,
        },
        success_url=success_url,
        cancel_url=cancel_url,
    )
    order.stripe_session_id = session.id
    order.save(update_fields=['stripe_session_id'])
    return session


def create_visa_checkout_session(request, visa_req: VisaInvitationRequest):
    """Create a Stripe Checkout Session for a VisaInvitationRequest."""
    _configure_stripe()
    success_url = (
        request.build_absolute_uri(
            reverse('festival:visa_confirmation', kwargs={'request_code': visa_req.request_code})
        )
        + '?session_id={CHECKOUT_SESSION_ID}'
    )
    cancel_url = request.build_absolute_uri(
        reverse('festival:visa_cancel', kwargs={'request_code': visa_req.request_code})
    )

    session = stripe.checkout.Session.create(
        mode='payment',
        customer_email=visa_req.email,
        line_items=[
            {
                'price_data': {
                    'currency': settings.STRIPE_CURRENCY,
                    'unit_amount': _to_cents(visa_req.amount_cad),
                    'product_data': {
                        'name': f"GhanaFest 2027 — {visa_req.get_package_type_display()}",
                        'description': f"Applicant: {visa_req.full_name} ({visa_req.request_code})",
                    },
                },
                'quantity': 1,
            }
        ],
        metadata={
            'order_type': 'visa',
            'order_code': visa_req.request_code,
        },
        success_url=success_url,
        cancel_url=cancel_url,
    )
    visa_req.stripe_session_id = session.id
    visa_req.save(update_fields=['stripe_session_id'])
    return session


def mark_ticket_order_paid(order: TicketOrder, payment_intent_id: str = '') -> None:
    """Idempotently mark a TicketOrder as paid, decrement inventory, issue passes, and email buyer."""
    with transaction.atomic():
        locked = TicketOrder.objects.select_for_update().get(pk=order.pk)
        if locked.payment_status == 'paid':
            return
        tier = TicketTier.objects.select_for_update().get(pk=locked.ticket_tier_id)
        tier.remaining_qty = max(0, tier.remaining_qty - locked.quantity)
        tier.save(update_fields=['remaining_qty'])
        locked.payment_status = 'paid'
        if payment_intent_id:
            locked.stripe_payment_intent_id = payment_intent_id
        locked.save(update_fields=['payment_status', 'stripe_payment_intent_id'])
        locked.ensure_passes()
    send_ticket_confirmation_email(locked)


def mark_shop_order_paid(order: ShopOrder, payment_intent_id: str = '') -> None:
    """Idempotently mark a ShopOrder as paid, decrement product stock, and email buyer."""
    with transaction.atomic():
        locked = ShopOrder.objects.select_for_update().get(pk=order.pk)
        if locked.payment_status == 'paid':
            return
        for item in locked.items.select_related('product').all():
            prod = Product.objects.select_for_update().get(pk=item.product_id)
            prod.stock = max(0, prod.stock - item.quantity)
            prod.save(update_fields=['stock'])
        locked.payment_status = 'paid'
        if payment_intent_id:
            locked.stripe_payment_intent_id = payment_intent_id
        locked.save(update_fields=['payment_status', 'stripe_payment_intent_id'])
    send_shop_confirmation_email(locked)


def issue_hospitality_ticket_pass(visa_req: VisaInvitationRequest) -> None:
    """Auto-issue a TicketOrder + scannable QR TicketPass for $1,000 Hospitality Package buyers."""
    if visa_req.package_type != 'hospitality_package' or visa_req.linked_ticket_order_id:
        return
    tier = TicketTier.objects.filter(is_featured=True).first() or TicketTier.objects.first()
    if not tier:
        return
    ticket_order = TicketOrder.objects.create(
        full_name=visa_req.full_name,
        email=visa_req.email,
        phone=visa_req.phone,
        ticket_tier=tier,
        quantity=1,
        total_amount=Decimal('0.00'),
        payment_status=visa_req.payment_status,
    )
    ticket_order.ensure_passes()
    visa_req.linked_ticket_order = ticket_order
    visa_req.save(update_fields=['linked_ticket_order'])


def mark_visa_request_paid(visa_req: VisaInvitationRequest, payment_intent_id: str = '') -> None:
    """Idempotently mark a VisaInvitationRequest as paid and notify applicant/team."""
    with transaction.atomic():
        locked = VisaInvitationRequest.objects.select_for_update().get(pk=visa_req.pk)
        if locked.payment_status == 'paid':
            return
        locked.payment_status = 'paid'
        if locked.review_status == 'submitted':
            locked.review_status = 'under_review'
        if payment_intent_id:
            locked.stripe_payment_intent_id = payment_intent_id
        locked.save(update_fields=['payment_status', 'review_status', 'stripe_payment_intent_id'])
        issue_hospitality_ticket_pass(locked)
    send_visa_request_confirmation_email(locked)


def refund_order(order) -> bool:
    """Refund a TicketOrder or ShopOrder via Stripe, restore inventory, and update status."""
    if order.payment_status == 'refunded':
        return False
    was_paid_or_demo = order.payment_status in ('paid', 'demo')
    if is_stripe_configured() and order.stripe_payment_intent_id:
        _configure_stripe()
        stripe.Refund.create(payment_intent=order.stripe_payment_intent_id)
    with transaction.atomic():
        if isinstance(order, TicketOrder):
            if was_paid_or_demo:
                tier = TicketTier.objects.select_for_update().get(pk=order.ticket_tier_id)
                tier.remaining_qty += order.quantity
                tier.save(update_fields=['remaining_qty'])
            order.passes.update(status='refunded')
        elif isinstance(order, ShopOrder) and was_paid_or_demo:
            for item in order.items.all():
                prod = Product.objects.select_for_update().get(pk=item.product_id)
                prod.stock += item.quantity
                prod.save(update_fields=['stock'])
        order.payment_status = 'refunded'
        order.save(update_fields=['payment_status'])
    return True


def verify_checkout_session(session_id: str, order_type: str, order_code: str) -> bool:
    """Verify a Stripe Checkout Session directly with Stripe on success redirect."""
    if not is_stripe_configured() or not session_id:
        return False
    _configure_stripe()
    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except Exception:
        return False

    if getattr(session, 'payment_status', None) != 'paid':
        return False

    payment_intent = getattr(session, 'payment_intent', '') or ''
    if order_type == 'ticket':
        order = TicketOrder.objects.filter(order_code=order_code, stripe_session_id=session_id).first()
        if order:
            mark_ticket_order_paid(order, payment_intent)
            return True
    elif order_type == 'shop':
        order = ShopOrder.objects.filter(order_code=order_code, stripe_session_id=session_id).first()
        if order:
            mark_shop_order_paid(order, payment_intent)
            return True
    elif order_type == 'visa':
        visa_req = VisaInvitationRequest.objects.filter(request_code=order_code, stripe_session_id=session_id).first()
        if visa_req:
            mark_visa_request_paid(visa_req, payment_intent)
            return True
    return False


def process_webhook_event(payload: bytes, sig_header: str) -> tuple[bool, str]:
    """Verify and process an incoming Stripe webhook event."""
    _configure_stripe()
    webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', '').strip()
    if not webhook_secret:
        return False, 'Webhook secret not configured'

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except Exception as exc:
        return False, str(exc)

    event_type = event.get('type')
    data_obj = event.get('data', {}).get('object', {})
    metadata = data_obj.get('metadata', {}) or {}
    order_type = metadata.get('order_type')
    order_code = metadata.get('order_code')
    payment_intent = data_obj.get('payment_intent', '') or ''

    if event_type == 'checkout.session.completed' and order_code:
        if order_type == 'ticket':
            order = TicketOrder.objects.filter(order_code=order_code).first()
            if order:
                mark_ticket_order_paid(order, payment_intent)
        elif order_type == 'shop':
            order = ShopOrder.objects.filter(order_code=order_code).first()
            if order:
                mark_shop_order_paid(order, payment_intent)
        elif order_type == 'visa':
            visa_req = VisaInvitationRequest.objects.filter(request_code=order_code).first()
            if visa_req:
                mark_visa_request_paid(visa_req, payment_intent)
    elif event_type == 'checkout.session.expired' and order_code:
        if order_type == 'ticket':
            TicketOrder.objects.filter(order_code=order_code, payment_status='pending').update(payment_status='cancelled')
        elif order_type == 'shop':
            ShopOrder.objects.filter(order_code=order_code, payment_status='pending').update(payment_status='cancelled')
        elif order_type == 'visa':
            VisaInvitationRequest.objects.filter(request_code=order_code, payment_status='pending').update(payment_status='cancelled')

    return True, 'ok'
