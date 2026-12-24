from decimal import Decimal
from django.db.models import Sum

from .models import ContactMessage, InvolvementInquiry, ShopOrder, TicketOrder, TicketPass, VisaInvitationRequest


def dashboard_callback(request, context):
    """Inject live festival KPIs into the Unfold Admin dashboard."""
    ticket_rev = (
        TicketOrder.objects.filter(payment_status__in=('paid', 'demo'))
        .aggregate(total=Sum('total_amount'))
        .get('total')
        or Decimal('0.00')
    )
    store_rev = (
        ShopOrder.objects.filter(payment_status__in=('paid', 'demo'))
        .aggregate(total=Sum('total_amount'))
        .get('total')
        or Decimal('0.00')
    )
    visa_rev = (
        VisaInvitationRequest.objects.filter(payment_status__in=('paid', 'demo'))
        .aggregate(total=Sum('amount_cad'))
        .get('total')
        or Decimal('0.00')
    )
    pending_visas = VisaInvitationRequest.objects.filter(review_status__in=('submitted', 'under_review')).count()
    passes_total = TicketPass.objects.exclude(status__in=('refunded', 'cancelled')).count()
    passes_used = TicketPass.objects.filter(status='used').count()
    inquiries_count = InvolvementInquiry.objects.count() + ContactMessage.objects.count()

    context['ghanafest_kpis'] = [
        {
            'label': 'Ticket Revenue (CAD)',
            'value': f'CAD ${ticket_rev:,.2f}',
            'sub': f'{TicketOrder.objects.filter(payment_status__in=("paid", "demo")).count()} confirmed orders',
        },
        {
            'label': 'Store Revenue (CAD)',
            'value': f'CAD ${store_rev:,.2f}',
            'sub': f'{ShopOrder.objects.filter(payment_status__in=("paid", "demo")).count()} merchandise orders',
        },
        {
            'label': 'Visa & Hospitality (CAD)',
            'value': f'CAD ${visa_rev:,.2f}',
            'sub': f'{pending_visas} pending visa review(s)',
        },
        {
            'label': 'Gate Passes & Enquiries',
            'value': f'{passes_used}/{passes_total} • {inquiries_count}',
            'sub': 'Checked in • Total enquiries',
        },
    ]
    return context
