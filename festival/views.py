from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from xml.sax.saxutils import escape
from django.contrib.admin.views.decorators import staff_member_required
from django.db import connection, transaction
from django.db.models import Q
from django.http import FileResponse, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .cart import add_to_cart, clear_cart, get_cart_summary, update_cart_item
from .security import is_honeypot_triggered, is_rate_limited
from .emails import (
    route_contact_message_email,
    route_involvement_inquiry_email,
    send_association_registration_email,
    send_shop_confirmation_email,
    send_ticket_confirmation_email,
    send_vendor_registration_email,
    send_visa_request_confirmation_email,
)
from .payments import (
    create_shop_checkout_session,
    create_ticket_checkout_session,
    create_visa_checkout_session,
    is_stripe_configured,
    issue_hospitality_ticket_pass,
    process_webhook_event,
    verify_checkout_session,
)
from .pdf_letters import generate_visa_invitation_pdf
from .models import (
    Artist,
    AssociationRegistration,
    ContactMessage,
    CulinaryItem,
    CulturalPillar,
    FAQItem,
    FestivalStage,
    GalleryItem,
    HeritageSite,
    HeroSlide,
    InvolvementInquiry,
    NewsletterSubscriber,
    Partner,
    PolicyPage,
    Product,
    ScheduleHighlight,
    ShopOrder,
    ShopOrderItem,
    SiteSettings,
    SponsorshipTier,
    Testimonial,
    TicketOrder,
    TicketPass,
    TicketTier,
    VendorRegistration,
    VisaInvitationRequest,
    VisitGuideCard,
    Workshop,
)


def render_page(request, template_name: str, context: dict, active_nav: str):
    """Render a Jinja2 template with shared navigation, site settings, and cart context."""
    full_context = {
        'active_nav': active_nav,
        'site': SiteSettings.load(),
        'policy_pages': PolicyPage.objects.all(),
        'cart': get_cart_summary(request),
        'stripe_enabled': is_stripe_configured(),
        **context,
    }
    return render(request, template_name, full_context)


def home(request):
    """Festival landing page showcasing highlights across all sections."""
    newsletter_status = request.GET.get('subscribed', '')
    context = {
        'hero_slides': HeroSlide.objects.filter(is_active=True)[:5],
        'headliners': Artist.objects.filter(is_headliner=True)[:4],
        'gallery_highlights': GalleryItem.objects.filter(featured=True)[:4],
        'ticket_tiers': TicketTier.objects.filter(is_active=True)[:3],
        'featured_products': Product.objects.filter(is_active=True, is_featured=True)[:4],
        'pillars': CulturalPillar.objects.all()[:4],
        'stages': FestivalStage.objects.all()[:4],
        'schedule_days': ScheduleHighlight.objects.all()[:3],
        'culinary_items': CulinaryItem.objects.all()[:4],
        'workshops': Workshop.objects.all()[:4],
        'testimonials': Testimonial.objects.all()[:3],
        'partners': Partner.objects.all()[:8],
        'heritage_sites': HeritageSite.objects.filter(featured=True)[:4],
        'newsletter_status': newsletter_status,
    }
    return render_page(request, 'festival/home.html', context, 'home')


@require_POST
def newsletter_subscribe(request):
    """Save a newsletter subscriber email from the Home page."""
    if is_honeypot_triggered(request) or is_rate_limited(request, 'newsletter', limit=10, window_seconds=60):
        return redirect('/?subscribed=1#newsletter')
    email = request.POST.get('email', '').strip().lower()
    if email:
        NewsletterSubscriber.objects.get_or_create(email=email)
    return redirect('/?subscribed=1#newsletter')


def about(request):
    """About GhanaFest: heritage, cultural pillars, full lineup, and FAQ."""
    selected_day = request.GET.get('day', 'all')
    artists = Artist.objects.all()
    if selected_day != 'all':
        artists = artists.filter(day__iexact=selected_day)

    days = list(Artist.objects.values_list('day', flat=True).distinct())
    context = {
        'artists': artists,
        'days': days,
        'selected_day': selected_day,
        'pillars': CulturalPillar.objects.all(),
        'faqs': FAQItem.objects.all(),
    }
    return render_page(request, 'festival/about.html', context, 'about')


def festival_program(request):
    """Festival 2027 three-day program, venues, admission details, and FAQs."""
    selected_day = request.GET.get('day', 'all')
    artists = Artist.objects.all()
    if selected_day != 'all':
        artists = artists.filter(day__iexact=selected_day)
    days = list(Artist.objects.values_list('day', flat=True).distinct())
    context = {
        'schedule_days': ScheduleHighlight.objects.all(),
        'stages': FestivalStage.objects.all(),
        'artists': artists,
        'days': days,
        'selected_day': selected_day,
        'faqs': FAQItem.objects.all(),
    }
    return render_page(request, 'festival/festival_program.html', context, 'festival')


def explore_africa(request):
    """Explore Africa overview and illustrated heritage profiles."""
    sites = HeritageSite.objects.all()
    return render_page(request, 'festival/explore_africa.html', {'sites': sites}, 'explore_africa')


def heritage_detail(request, slug: str):
    """Individual African heritage profile page."""
    site_profile = get_object_or_404(HeritageSite, slug=slug)
    other_sites = HeritageSite.objects.exclude(pk=site_profile.pk)[:3]
    return render_page(
        request,
        'festival/heritage_detail.html',
        {'profile': site_profile, 'other_sites': other_sites},
        'explore_africa',
    )


def plan_visit(request):
    """Plan Your Visit: directions, parking, transit, accessibility, accommodation."""
    return render_page(
        request,
        'festival/visit.html',
        {
            'stages': FestivalStage.objects.all(),
            'faqs': FAQItem.objects.all(),
            'visit_cards': VisitGuideCard.objects.all(),
        },
        'visit',
    )


def get_involved(request):
    """Get Involved: vendor, sponsor, volunteer, and performer forms."""
    submitted_role = ''
    error_message = ''
    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return render_page(
                request,
                'festival/get_involved.html',
                {'roles': InvolvementInquiry.ROLE_CHOICES, 'submitted_role': 'Enquiry', 'error_message': ''},
                'get_involved',
            )
        if is_rate_limited(request, 'get_involved', limit=10, window_seconds=60):
            error_message = 'Too many submissions. Please wait a minute and try again.'
        else:
            role = request.POST.get('role', 'vendor')
            full_name = request.POST.get('full_name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            organization = request.POST.get('organization', '').strip()
            message = request.POST.get('message', '').strip()
            if not all([full_name, email, message]):
                error_message = 'Please provide your name, email, and a brief message.'
            else:
                inquiry = InvolvementInquiry.objects.create(
                    role=role,
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    organization=organization,
                    message=message,
                )
                route_involvement_inquiry_email(inquiry)
                submitted_role = dict(InvolvementInquiry.ROLE_CHOICES).get(role, 'Enquiry')
    return render_page(
        request,
        'festival/get_involved.html',
        {
            'roles': InvolvementInquiry.ROLE_CHOICES,
            'submitted_role': submitted_role,
            'error_message': error_message,
        },
        'get_involved',
    )


def contact(request):
    """Contact page with enquiry routing for tickets, orders, media, and support."""
    submitted = False
    error_message = ''
    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return render_page(
                request,
                'festival/contact.html',
                {'topics': ContactMessage.TOPIC_CHOICES, 'submitted': True, 'error_message': ''},
                'contact',
            )
        if is_rate_limited(request, 'contact', limit=10, window_seconds=60):
            error_message = 'Too many messages sent. Please wait a minute and try again.'
        else:
            topic = request.POST.get('topic', 'general')
            full_name = request.POST.get('full_name', '').strip()
            email = request.POST.get('email', '').strip()
            subject = request.POST.get('subject', '').strip()
            message = request.POST.get('message', '').strip()
            if not all([full_name, email, subject, message]):
                error_message = 'Please fill in all required contact fields.'
            else:
                msg = ContactMessage.objects.create(
                    topic=topic,
                    full_name=full_name,
                    email=email,
                    subject=subject,
                    message=message,
                )
                route_contact_message_email(msg)
                submitted = True
    return render_page(
        request,
        'festival/contact.html',
        {
            'topics': ContactMessage.TOPIC_CHOICES,
            'submitted': submitted,
            'error_message': error_message,
        },
        'contact',
    )


def gallery(request):
    """Filterable visual gallery with lightbox support."""
    selected_category = request.GET.get('category', 'all')
    items = GalleryItem.objects.all()
    if selected_category != 'all':
        items = items.filter(category=selected_category)

    context = {
        'items': items,
        'categories': GalleryItem.CATEGORY_CHOICES,
        'selected_category': selected_category,
    }
    return render_page(request, 'festival/gallery.html', context, 'gallery')


def tickets(request):
    """Ticket tier selection and instant pass booking."""
    TicketOrder.objects.filter(
        payment_status='pending',
        reserved_until__isnull=False,
        reserved_until__lte=timezone.now(),
    ).update(payment_status='cancelled')
    tiers = TicketTier.objects.filter(is_active=True)
    selected_slug = request.GET.get('tier', '')
    error_message = ''

    if request.method == 'POST':
        tier_slug = request.POST.get('tier_slug', '')
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        try:
            quantity = max(1, min(10, int(request.POST.get('quantity', '1'))))
        except ValueError:
            quantity = 1

        tier = TicketTier.objects.filter(slug=tier_slug).first()
        if not tier:
            error_message = 'Please select a valid pass tier.'
        elif not full_name or not email:
            error_message = 'Please provide both your full name and email address.'
        elif tier.available_qty < quantity:
            error_message = f'Only {tier.available_qty} passes remain for {tier.name}.'
        else:
            if is_stripe_configured():
                order = TicketOrder.objects.create(
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    ticket_tier=tier,
                    quantity=quantity,
                    total_amount=tier.price * Decimal(quantity),
                    payment_status='pending',
                    reserved_until=timezone.now() + timedelta(minutes=15),
                )
                try:
                    session = create_ticket_checkout_session(request, order)
                    return redirect(session.url)
                except Exception as exc:
                    order.delete()
                    error_message = f'Could not start Stripe Checkout: {exc}'
            else:
                with transaction.atomic():
                    tier.remaining_qty -= quantity
                    tier.save(update_fields=['remaining_qty'])
                    order = TicketOrder.objects.create(
                        full_name=full_name,
                        email=email,
                        phone=phone,
                        ticket_tier=tier,
                        quantity=quantity,
                        total_amount=tier.price * Decimal(quantity),
                        payment_status='demo',
                    )
                    order.ensure_passes()
                send_ticket_confirmation_email(order)
                return redirect('festival:ticket_confirmation', order_code=order.order_code)

    context = {
        'tiers': tiers,
        'selected_slug': selected_slug or (tiers[0].slug if tiers else ''),
        'error_message': error_message,
    }
    return render_page(request, 'festival/tickets.html', context, 'tickets')


def ticket_confirmation(request, order_code: str):
    """Digital festival pass confirmation view with individual QR passes."""
    order = get_object_or_404(
        TicketOrder.objects.select_related('ticket_tier').prefetch_related('passes'),
        order_code=order_code,
    )
    session_id = request.GET.get('session_id', '')
    if session_id and order.payment_status != 'paid':
        if verify_checkout_session(session_id, 'ticket', order_code):
            order.refresh_from_db()
    if order.payment_status in ('paid', 'demo'):
        order.ensure_passes()
    resent = request.GET.get('resent') == '1'
    return render_page(
        request,
        'festival/ticket_confirmation.html',
        {'order': order, 'passes': order.passes.all(), 'resent': resent},
        'tickets',
    )


@require_POST
def ticket_resend(request, order_code: str):
    """Resend ticket confirmation and QR pass codes to the buyer's email."""
    order = get_object_or_404(TicketOrder, order_code=order_code)
    if not is_rate_limited(request, f'resend:{order_code}', limit=5, window_seconds=300):
        send_ticket_confirmation_email(order)
    return redirect(reverse('festival:ticket_confirmation', kwargs={'order_code': order_code}) + '?resent=1')


@staff_member_required
def gate_checkin(request):
    """Staff-only gate QR scanner, duplicate/refund flagger, and offline order lookup."""
    scan_result = None
    query = request.GET.get('q', '').strip()

    if request.method == 'POST':
        code = request.POST.get('pass_code', '').strip().upper()
        ticket_pass = TicketPass.objects.select_related('order__ticket_tier').filter(pass_code=code).first()
        if not ticket_pass:
            scan_result = {'level': 'error', 'title': 'Pass Not Found', 'detail': f'No pass matches code "{code}".'}
        elif ticket_pass.status == 'used':
            scan_result = {
                'level': 'warning',
                'title': 'Duplicate Scan — Already Checked In',
                'detail': f'{ticket_pass.pass_code} ({ticket_pass.order.full_name}) was already scanned at {ticket_pass.checked_in_at}.',
            }
        elif ticket_pass.status in ('refunded', 'cancelled') or ticket_pass.order.payment_status in ('refunded', 'cancelled'):
            scan_result = {
                'level': 'error',
                'title': f'Invalid Pass ({ticket_pass.get_status_display()})',
                'detail': f'{ticket_pass.pass_code} belongs to a {ticket_pass.order.get_payment_status_display()} order.',
            }
        else:
            ticket_pass.status = 'used'
            ticket_pass.checked_in_at = timezone.now()
            ticket_pass.checked_in_by = request.user
            ticket_pass.save(update_fields=['status', 'checked_in_at', 'checked_in_by'])
            scan_result = {
                'level': 'success',
                'title': 'Valid Pass — Checked In',
                'detail': f'{ticket_pass.pass_code} • {ticket_pass.order.full_name} ({ticket_pass.order.ticket_tier.name})',
            }

    lookup_passes = TicketPass.objects.select_related('order__ticket_tier').order_by('-id')[:25]
    if query:
        lookup_passes = TicketPass.objects.select_related('order__ticket_tier').filter(
            Q(pass_code__icontains=query)
            | Q(order__order_code__icontains=query)
            | Q(order__email__icontains=query)
            | Q(order__full_name__icontains=query)
        )[:50]

    return render_page(
        request,
        'festival/gate_checkin.html',
        {'scan_result': scan_result, 'passes': lookup_passes, 'query': query},
        'festival',
    )


def policy_detail(request, slug: str):
    """Render an editable policy page (Privacy, Terms, Ticket Policy, Shipping, Accessibility)."""
    policy = get_object_or_404(PolicyPage, slug=slug)
    return render_page(request, 'festival/policy_detail.html', {'policy': policy}, '')


def sponsorship(request):
    """Dedicated Sponsorship page with packages and sponsor enquiry form."""
    tiers = SponsorshipTier.objects.all()
    submitted = False
    error_message = ''
    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return redirect('festival:sponsorship')
        if is_rate_limited(request, 'sponsorship', limit=10, window_seconds=60):
            error_message = 'Too many submissions. Please wait a minute and try again.'
        else:
            full_name = request.POST.get('full_name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            organization = request.POST.get('organization', '').strip()
            tier_name = request.POST.get('tier_name', '').strip()
            message = request.POST.get('message', '').strip()
            if not all([full_name, email, organization, message]):
                error_message = 'Please provide your name, organization, email, and sponsorship message.'
            else:
                inquiry = InvolvementInquiry.objects.create(
                    role='sponsor',
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    organization=organization,
                    message=f"[Tier: {tier_name or 'General'}]\n{message}",
                )
                route_involvement_inquiry_email(inquiry)
                submitted = True
    return render_page(
        request,
        'festival/sponsorship.html',
        {'tiers': tiers, 'submitted': submitted, 'error_message': error_message},
        'sponsorship',
    )


def associations(request):
    """African Community Association registration page."""
    submitted_name = ''
    error_message = ''
    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return redirect('festival:associations')
        if is_rate_limited(request, 'associations', limit=10, window_seconds=60):
            error_message = 'Too many submissions. Please wait a minute and try again.'
        else:
            association_name = request.POST.get('association_name', '').strip()
            heritage_country = request.POST.get('heritage_country', '').strip()
            contact_name = request.POST.get('contact_name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            city_province = request.POST.get('city_province', '').strip() or 'Regina, SK'
            participation_type = request.POST.get('participation_type', 'cultural_showcase')
            notes = request.POST.get('notes', '').strip()
            try:
                member_count = max(1, int(request.POST.get('member_count', '25')))
            except ValueError:
                member_count = 25

            if not all([association_name, heritage_country, contact_name, email, phone]):
                error_message = 'Please complete all required association and contact fields.'
            else:
                assoc = AssociationRegistration.objects.create(
                    association_name=association_name,
                    heritage_country=heritage_country,
                    contact_name=contact_name,
                    email=email,
                    phone=phone,
                    city_province=city_province,
                    member_count=member_count,
                    participation_type=participation_type,
                    notes=notes,
                )
                send_association_registration_email(assoc)
                submitted_name = assoc.association_name

    approved_associations = AssociationRegistration.objects.filter(is_approved=True)
    return render_page(
        request,
        'festival/associations.html',
        {
            'participation_choices': AssociationRegistration.PARTICIPATION_CHOICES,
            'approved_associations': approved_associations,
            'submitted_name': submitted_name,
            'error_message': error_message,
        },
        'get_involved',
    )


def company_profile(request):
    """Corporate Company Profile page for GhanaFest Saskatchewan Event Productions Inc."""
    return render_page(request, 'festival/company_profile.html', {}, 'about')


def vendors(request):
    """Dedicated Vendor Registration page for food, craft, fashion, and service booths."""
    submitted_vendor = None
    error_message = ''
    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return redirect('festival:vendors')
        if is_rate_limited(request, 'vendors', limit=10, window_seconds=60):
            error_message = 'Too many submissions. Please wait a minute and try again.'
        else:
            business_name = request.POST.get('business_name', '').strip()
            category = request.POST.get('category', 'food')
            contact_name = request.POST.get('contact_name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            city_province = request.POST.get('city_province', '').strip() or 'Regina, SK'
            days_attending = request.POST.get('days_attending', 'saturday')
            products_description = request.POST.get('products_description', '').strip()
            needs_electricity = request.POST.get('needs_electricity') == 'on'
            food_permit_confirmed = request.POST.get('food_permit_confirmed') == 'on'

            if not all([business_name, contact_name, email, phone, products_description]):
                error_message = 'Please complete all required business, contact, and product description fields.'
            else:
                vendor = VendorRegistration.objects.create(
                    business_name=business_name,
                    category=category,
                    contact_name=contact_name,
                    email=email,
                    phone=phone,
                    city_province=city_province,
                    days_attending=days_attending,
                    products_description=products_description,
                    needs_electricity=needs_electricity,
                    food_permit_confirmed=food_permit_confirmed,
                )
                send_vendor_registration_email(vendor)
                submitted_vendor = vendor

    approved_vendors = VendorRegistration.objects.filter(is_approved=True)
    return render_page(
        request,
        'festival/vendors.html',
        {
            'categories': VendorRegistration.CATEGORY_CHOICES,
            'days_choices': VendorRegistration.DAYS_CHOICES,
            'approved_vendors': approved_vendors,
            'submitted_vendor': submitted_vendor,
            'error_message': error_message,
        },
        'vendors',
    )


def visa_invitation(request):
    """International attendee visa invitation letter & $1,000 hospitality package registration."""
    site = SiteSettings.load()
    selected_package = request.GET.get('package', 'invitation_only')
    if selected_package not in ('invitation_only', 'hospitality_package'):
        selected_package = 'invitation_only'
    error_message = ''

    if request.method == 'POST':
        if is_honeypot_triggered(request):
            return redirect('festival:visa_invitation')
        if is_rate_limited(request, 'visa_invitation', limit=10, window_seconds=60):
            error_message = 'Too many submissions. Please wait a minute and try again.'
        else:
            package_type = request.POST.get('package_type', 'invitation_only')
            if package_type not in ('invitation_only', 'hospitality_package'):
                package_type = 'invitation_only'
            selected_package = package_type

            full_name = request.POST.get('full_name', '').strip()
            date_of_birth = request.POST.get('date_of_birth', '').strip()
            nationality = request.POST.get('nationality', '').strip()
            country_of_residence = request.POST.get('country_of_residence', '').strip()
            passport_number = request.POST.get('passport_number', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            residential_address = request.POST.get('residential_address', '').strip()
            purpose_of_attending = request.POST.get('purpose_of_attending', '').strip()
            expected_arrival_date = request.POST.get('expected_arrival_date', '').strip()
            expected_departure_date = request.POST.get('expected_departure_date', '').strip()
            ticket_reference = request.POST.get('ticket_reference', '').strip()
            passport_file = request.FILES.get('passport_biodata_page')
            disclaimer_accepted = request.POST.get('disclaimer_accepted') == 'on'

            required_text = [
                full_name, date_of_birth, nationality, country_of_residence,
                passport_number, email, phone, residential_address,
                purpose_of_attending, expected_arrival_date, expected_departure_date,
            ]
            allowed_exts = {'.jpg', '.jpeg', '.png', '.pdf'}
            max_bytes = 5 * 1024 * 1024
            file_ext = Path(passport_file.name).suffix.lower() if passport_file else ''

            if not all(required_text) or not passport_file:
                error_message = 'Please complete all required passport, travel, and contact fields and upload your passport biodata page.'
            elif file_ext not in allowed_exts or passport_file.size > max_bytes:
                error_message = 'Passport biodata page must be a JPG, PNG, or PDF file under 5 MB.'
            elif not disclaimer_accepted:
                error_message = 'Please acknowledge the IRCC visa disclaimer before proceeding to payment.'
            else:
                amount = (
                    site.hospitality_package_price_cad
                    if package_type == 'hospitality_package'
                    else site.visa_admin_fee_cad
                )
                visa_req = VisaInvitationRequest.objects.create(
                    package_type=package_type,
                    full_name=full_name,
                    date_of_birth=date_of_birth,
                    nationality=nationality,
                    country_of_residence=country_of_residence,
                    passport_number=passport_number,
                    email=email,
                    phone=phone,
                    residential_address=residential_address,
                    purpose_of_attending=purpose_of_attending,
                    expected_arrival_date=expected_arrival_date,
                    expected_departure_date=expected_departure_date,
                    passport_biodata_page=passport_file,
                    ticket_reference=ticket_reference,
                    disclaimer_accepted=True,
                    amount_cad=amount,
                    payment_status='pending' if is_stripe_configured() else 'demo',
                    review_status='submitted' if is_stripe_configured() else 'under_review',
                )
                if is_stripe_configured():
                    try:
                        session = create_visa_checkout_session(request, visa_req)
                        return redirect(session.url)
                    except Exception as exc:
                        visa_req.delete()
                        error_message = f'Could not start Stripe Checkout: {exc}'
                else:
                    issue_hospitality_ticket_pass(visa_req)
                    send_visa_request_confirmation_email(visa_req)
                    return redirect('festival:visa_confirmation', request_code=visa_req.request_code)

    context = {
        'selected_package': selected_package,
        'error_message': error_message,
    }
    return render_page(request, 'festival/visa_invitation.html', context, 'visit')


def visa_confirmation(request, request_code: str):
    """Confirmation page for visa invitation / hospitality package request."""
    visa_req = get_object_or_404(
        VisaInvitationRequest.objects.select_related('linked_ticket_order').prefetch_related('linked_ticket_order__passes'),
        request_code=request_code,
    )
    session_id = request.GET.get('session_id', '')
    if session_id and visa_req.payment_status != 'paid':
        if verify_checkout_session(session_id, 'visa', request_code):
            visa_req.refresh_from_db()
    return render_page(request, 'festival/visa_confirmation.html', {'visa_req': visa_req}, 'visit')


@staff_member_required
def visa_passport_download(request, request_code: str):
    """Staff-only download for sensitive passport biodata uploads."""
    visa_req = get_object_or_404(VisaInvitationRequest, request_code=request_code)
    return FileResponse(visa_req.passport_biodata_page.open('rb'), as_attachment=True, filename=Path(visa_req.passport_biodata_page.name).name)


@staff_member_required
def visa_letter_pdf(request, request_code: str):
    """Staff-only preview/download of the generated PDF invitation letter."""
    visa_req = get_object_or_404(VisaInvitationRequest, request_code=request_code)
    pdf_bytes = generate_visa_invitation_pdf(visa_req)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="GhanaFest_Invitation_{visa_req.request_code}.pdf"'
    return response


def visa_cancel(request, request_code: str):
    """Handle cancelled Stripe Checkout for visa invitation request."""
    visa_req = get_object_or_404(VisaInvitationRequest, request_code=request_code)
    if visa_req.payment_status == 'pending':
        visa_req.payment_status = 'cancelled'
        visa_req.save(update_fields=['payment_status'])
    return render_page(
        request,
        'festival/payment_cancelled.html',
        {'order_code': visa_req.request_code, 'retry_url': 'festival:visa_invitation', 'kind': 'visa invitation'},
        'visit',
    )


def ticket_cancel(request, order_code: str):
    """Handle cancelled Stripe Checkout for tickets."""
    order = get_object_or_404(TicketOrder, order_code=order_code)
    if order.payment_status == 'pending':
        order.payment_status = 'cancelled'
        order.save(update_fields=['payment_status'])
    return render_page(
        request,
        'festival/payment_cancelled.html',
        {'order_code': order.order_code, 'retry_url': 'festival:tickets', 'kind': 'ticket'},
        'tickets',
    )


def shop(request):
    """Festival merchandise storefront."""
    selected_category = request.GET.get('category', 'all')
    products = Product.objects.filter(is_active=True)
    if selected_category != 'all':
        products = products.filter(category=selected_category)

    context = {
        'products': products,
        'categories': Product.CATEGORY_CHOICES,
        'selected_category': selected_category,
    }
    return render_page(request, 'festival/shop.html', context, 'shop')


def _wants_json(request) -> bool:
    return (
        request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        or 'application/json' in request.headers.get('Accept', '')
    )


def _serialize_cart_payload(cart_summary: dict) -> dict:
    return {
        'total_count': cart_summary['total_count'],
        'subtotal': cart_summary['subtotal'],
        'items': [
            {
                'key': item['key'],
                'name': item['name'],
                'size': item['size'],
                'quantity': item['quantity'],
                'unit_price': item['unit_price'],
                'line_total': item['line_total'],
                'image_url': item['image_url'],
            }
            for item in cart_summary['items']
        ],
    }


@require_POST
def cart_add(request):
    """Add a product to the session cart (supports AJAX and standard POST)."""
    product_id = request.POST.get('product_id')
    size = request.POST.get('size', '')
    try:
        quantity = max(1, min(20, int(request.POST.get('quantity', '1'))))
    except ValueError:
        quantity = 1

    product = get_object_or_404(Product, id=product_id)
    summary = add_to_cart(request, product, quantity=quantity, size=size)

    if _wants_json(request):
        return JsonResponse({'ok': True, 'cart': _serialize_cart_payload(summary)})
    return redirect('festival:shop')


@require_POST
def cart_update(request):
    """Update item quantity or remove an item from the session cart."""
    key = request.POST.get('key', '')
    try:
        quantity = int(request.POST.get('quantity', '0'))
    except ValueError:
        quantity = 0

    summary = update_cart_item(request, key, quantity)
    if _wants_json(request):
        return JsonResponse({'ok': True, 'cart': _serialize_cart_payload(summary)})
    return redirect('festival:shop_checkout')


def _calculate_shop_totals(subtotal: Decimal, fulfillment_method: str, site: SiteSettings) -> tuple[Decimal, Decimal, Decimal]:
    """Return (shipping_amount, tax_amount, total_amount) in CAD."""
    if fulfillment_method == 'pickup' or subtotal == Decimal('0.00'):
        shipping = Decimal('0.00')
    elif subtotal >= site.free_shipping_threshold_cad:
        shipping = Decimal('0.00')
    else:
        shipping = site.flat_shipping_cad
    tax = ((subtotal + shipping) * (site.tax_rate_percent / Decimal('100'))).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP
    )
    total = (subtotal + shipping + tax).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return shipping, tax, total


def shop_checkout(request):
    """Review cart and complete merchandise purchase."""
    cart_summary = get_cart_summary(request)
    site = SiteSettings.load()
    subtotal = cart_summary['subtotal_decimal']
    shipping_est, tax_est, total_est = _calculate_shop_totals(subtotal, 'shipping', site)
    error_message = ''

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        fulfillment_method = request.POST.get('fulfillment_method', 'shipping')
        shipping_address = request.POST.get('shipping_address', '').strip()
        city = request.POST.get('city', '').strip() or 'Regina'
        country = request.POST.get('country', 'Canada').strip() or 'Canada'

        if not cart_summary['items']:
            error_message = 'Your bag is empty. Add items from the store before checking out.'
        elif not full_name or not email or (fulfillment_method == 'shipping' and not shipping_address):
            error_message = 'Please fill in all required contact and delivery details.'
        else:
            shipping_amt, tax_amt, grand_total = _calculate_shop_totals(subtotal, fulfillment_method, site)
            with transaction.atomic():
                order = ShopOrder.objects.create(
                    full_name=full_name,
                    email=email,
                    fulfillment_method=fulfillment_method,
                    shipping_address=shipping_address if fulfillment_method == 'shipping' else 'Regina Festival Pickup',
                    city=city,
                    country=country,
                    subtotal_amount=subtotal,
                    shipping_amount=shipping_amt,
                    tax_amount=tax_amt,
                    total_amount=grand_total,
                    payment_status='pending' if is_stripe_configured() else 'demo',
                )
                for item in cart_summary['items']:
                    ShopOrderItem.objects.create(
                        order=order,
                        product=item['product'],
                        size=item['size'],
                        quantity=item['quantity'],
                        unit_price=item['product'].price,
                    )
            if is_stripe_configured():
                try:
                    session = create_shop_checkout_session(request, order)
                    clear_cart(request)
                    return redirect(session.url)
                except Exception as exc:
                    order.delete()
                    error_message = f'Could not start Stripe Checkout: {exc}'
            else:
                with transaction.atomic():
                    for item in cart_summary['items']:
                        prod = Product.objects.select_for_update().get(pk=item['product'].id)
                        prod.stock = max(0, prod.stock - item['quantity'])
                        prod.save(update_fields=['stock'])
                clear_cart(request)
                send_shop_confirmation_email(order)
                return redirect('festival:shop_confirmation', order_code=order.order_code)

    context = {
        'error_message': error_message,
        'shipping_est': shipping_est,
        'tax_est': tax_est,
        'total_est': total_est,
    }
    return render_page(request, 'festival/shop_checkout.html', context, 'shop')


def shop_confirmation(request, order_code: str):
    """Merchandise order receipt view."""
    order = get_object_or_404(
        ShopOrder.objects.prefetch_related('items__product'),
        order_code=order_code,
    )
    session_id = request.GET.get('session_id', '')
    if session_id and order.payment_status != 'paid':
        if verify_checkout_session(session_id, 'shop', order_code):
            order.refresh_from_db()
    return render_page(request, 'festival/shop_confirmation.html', {'order': order}, 'shop')


def shop_cancel(request, order_code: str):
    """Handle cancelled Stripe Checkout for merchandise."""
    order = get_object_or_404(ShopOrder, order_code=order_code)
    if order.payment_status == 'pending':
        order.payment_status = 'cancelled'
        order.save(update_fields=['payment_status'])
    return render_page(
        request,
        'festival/payment_cancelled.html',
        {'order_code': order.order_code, 'retry_url': 'festival:shop_checkout', 'kind': 'shop'},
        'shop',
    )


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Receive and verify Stripe webhook events."""
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
    ok, message = process_webhook_event(request.body, sig_header)
    if not ok:
        return HttpResponse(message, status=400)
    return HttpResponse('ok', status=200)


def robots_txt(request):
    """Serve robots.txt pointing search engines to sitemap.xml."""
    sitemap_url = request.build_absolute_uri(reverse('festival:sitemap_xml'))
    lines = [
        'User-agent: *',
        'Allow: /',
        'Disallow: /admin/',
        'Disallow: /shop/checkout/',
        'Disallow: /tickets/confirmation/',
        'Disallow: /tickets/cancel/',
        'Disallow: /shop/confirmation/',
        'Disallow: /shop/cancel/',
        'Disallow: /stripe/',
        f'Sitemap: {sitemap_url}',
    ]
    return HttpResponse('\n'.join(lines) + '\n', content_type='text/plain')


def sitemap_xml(request):
    """Generate dynamic XML sitemap for all public GhanaFest pages and heritage profiles."""
    static_routes = [
        ('festival:home', '1.0', 'weekly'),
        ('festival:festival_program', '0.9', 'weekly'),
        ('festival:tickets', '0.9', 'weekly'),
        ('festival:store', '0.9', 'weekly'),
        ('festival:explore_africa', '0.8', 'weekly'),
        ('festival:about', '0.8', 'monthly'),
        ('festival:visit', '0.8', 'monthly'),
        ('festival:visa_invitation', '0.8', 'monthly'),
        ('festival:sponsorship', '0.8', 'monthly'),
        ('festival:associations', '0.8', 'monthly'),
        ('festival:vendors', '0.8', 'monthly'),
        ('festival:company_profile', '0.7', 'monthly'),
        ('festival:get_involved', '0.8', 'monthly'),
        ('festival:gallery', '0.7', 'monthly'),
        ('festival:contact', '0.7', 'monthly'),
    ]
    entries = []
    for name, priority, changefreq in static_routes:
        loc = escape(request.build_absolute_uri(reverse(name)))
        entries.append(
            f'  <url><loc>{loc}</loc><changefreq>{changefreq}</changefreq><priority>{priority}</priority></url>'
        )

    for site_obj in HeritageSite.objects.all():
        loc = escape(request.build_absolute_uri(reverse('festival:heritage_detail', kwargs={'slug': site_obj.slug})))
        entries.append(
            f'  <url><loc>{loc}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>'
        )

    for pol in PolicyPage.objects.all():
        loc = escape(request.build_absolute_uri(reverse('festival:policy_detail', kwargs={'slug': pol.slug})))
        entries.append(
            f'  <url><loc>{loc}</loc><changefreq>monthly</changefreq><priority>0.5</priority></url>'
        )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(entries)
        + '\n</urlset>\n'
    )
    return HttpResponse(xml, content_type='application/xml')


def healthz(request):
    """Lightweight health check verifying app and SQLite database connectivity."""
    with connection.cursor() as cursor:
        cursor.execute('SELECT 1')
    return JsonResponse({'status': 'ok'})
