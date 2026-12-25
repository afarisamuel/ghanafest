from django.conf import settings
from django.core.mail import EmailMessage, send_mail

from .models import SiteSettings
from .pdf_letters import generate_visa_invitation_pdf


def send_ticket_confirmation_email(order) -> None:
    """Send ticket receipt and individual pass codes to the buyer."""
    passes = order.ensure_passes()
    pass_lines = '\n'.join(f'  - {p.pass_code} ({p.get_status_display()})' for p in passes)
    body = (
        f"Hello {order.full_name},\n\n"
        f"Thank you for your GhanaFest Saskatchewan 2027 ticket order ({order.order_code}).\n"
        f"Pass Tier: {order.ticket_tier.name} x {order.quantity}\n"
        f"Total: CAD ${order.total_amount}\n\n"
        f"Your Individual Gate Pass Codes (1 QR pass per ticket):\n{pass_lines}\n\n"
        f"Need help? Contact {SiteSettings.load().tickets_support_email}\n"
    )
    send_mail(
        subject=f"Your GhanaFest 2027 Passes — {order.order_code}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        fail_silently=True,
    )


def send_shop_confirmation_email(order) -> None:
    """Send merchandise receipt and fulfillment details to the buyer."""
    item_lines = '\n'.join(
        f"  - {i.product.name}{f' ({i.size})' if i.size else ''} x {i.quantity}: CAD ${i.line_total}"
        for i in order.items.select_related('product').all()
    )
    body = (
        f"Hello {order.full_name},\n\n"
        f"Thank you for your GhanaFest Store order ({order.order_code}).\n"
        f"Fulfillment: {order.get_fulfillment_method_display()}\n"
        f"Destination: {order.shipping_address}, {order.city}, {order.country}\n\n"
        f"Items:\n{item_lines}\n\n"
        f"Subtotal: CAD ${order.subtotal_amount}\n"
        f"Shipping: CAD ${order.shipping_amount}\n"
        f"Tax: CAD ${order.tax_amount}\n"
        f"Total: CAD ${order.total_amount}\n\n"
        f"Need help? Contact {SiteSettings.load().orders_support_email}\n"
    )
    send_mail(
        subject=f"GhanaFest Store Order Receipt — {order.order_code}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[order.email],
        fail_silently=True,
    )


def route_contact_message_email(msg) -> None:
    """Route a ContactMessage to the appropriate coordinator inbox."""
    site = SiteSettings.load()
    routing = {
        'tickets': site.tickets_support_email,
        'orders': site.orders_support_email,
        'media': site.media_support_email,
        'general': site.contact_email,
    }
    recipient = routing.get(msg.topic, site.contact_email)
    body = (
        f"Topic: {msg.get_topic_display()}\n"
        f"From: {msg.full_name} <{msg.email}>\n"
        f"Subject: {msg.subject}\n\n"
        f"{msg.message}\n"
    )
    send_mail(
        subject=f"[GhanaFest {msg.get_topic_display()}] {msg.subject}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=True,
    )


def route_involvement_inquiry_email(inquiry) -> None:
    """Notify the festival coordinator when a vendor/sponsor/volunteer/performer applies."""
    site = SiteSettings.load()
    body = (
        f"Role: {inquiry.get_role_display()}\n"
        f"Name: {inquiry.full_name} <{inquiry.email}>\n"
        f"Phone: {inquiry.phone}\n"
        f"Organization: {inquiry.organization}\n\n"
        f"{inquiry.message}\n"
    )
    send_mail(
        subject=f"[GhanaFest Get Involved: {inquiry.get_role_display()}] {inquiry.full_name}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[site.contact_email],
        fail_silently=True,
    )


def send_visa_request_confirmation_email(visa_req) -> None:
    """Send visa invitation / hospitality package registration receipt to applicant and organizer."""
    site = SiteSettings.load()
    body = (
        f"Hello {visa_req.full_name},\n\n"
        f"We have received your {visa_req.get_package_type_display()} application ({visa_req.request_code}).\n"
        f"Amount: CAD ${visa_req.amount_cad}\n"
        f"Payment Status: {visa_req.get_payment_status_display()}\n"
        f"Review Status: {visa_req.get_review_status_display()}\n\n"
        f"Next Steps:\n"
        f"- Our GhanaFest organizing team is reviewing and verifying your submitted documents.\n"
        f"- Once approved, your official invitation letter will be sent to {visa_req.email}.\n\n"
        f"Note: Invitation letters do not guarantee Canadian visa approval. All visa decisions are made exclusively by IRCC.\n"
    )
    send_mail(
        subject=f"GhanaFest 2027 Visa Invitation Request Received — {visa_req.request_code}",
        message=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[visa_req.email],
        fail_silently=True,
    )
    send_mail(
        subject=f"[New Visa Request: {visa_req.request_code}] {visa_req.full_name}",
        message=f"Applicant: {visa_req.full_name} ({visa_req.nationality})\nPackage: {visa_req.get_package_type_display()}\nEmail: {visa_req.email}\nPhone: {visa_req.phone}\n",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[site.contact_email],
        fail_silently=True,
    )


def send_visa_approved_email(visa_req) -> None:
    """Notify applicant when their official invitation letter is approved, with PDF attached."""
    body = (
        f"Hello {visa_req.full_name},\n\n"
        f"Your GhanaFest Saskatchewan 2027 application ({visa_req.request_code}) for the "
        f"{visa_req.get_package_type_display()} has been verified and approved by the GhanaFest organizing team.\n\n"
        f"Event Dates: August 20–22, 2027 | Regina, Saskatchewan, Canada\n"
        f"Your official invitation letter PDF is attached to this email.\n"
        f"Reference Code: {visa_req.request_code}\n"
    )
    msg = EmailMessage(
        subject=f"Approved: GhanaFest 2027 Invitation Letter — {visa_req.request_code}",
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[visa_req.email],
    )
    pdf_bytes = generate_visa_invitation_pdf(visa_req)
    msg.attach(f'GhanaFest_Invitation_{visa_req.request_code}.pdf', pdf_bytes, 'application/pdf')
    msg.send(fail_silently=True)


def send_association_registration_email(assoc) -> None:
    """Confirm African community association registration and notify organizer."""
    site = SiteSettings.load()
    send_mail(
        subject=f"GhanaFest 2027 Association Registration Received — {assoc.association_name}",
        message=(
            f"Hello {assoc.contact_name},\n\n"
            f"Thank you for registering {assoc.association_name} ({assoc.heritage_country}) for GhanaFest Saskatchewan 2027 (August 20–22, 2027).\n"
            f"Participation Track: {assoc.get_participation_type_display()}\n\n"
            f"Our community outreach coordinator will follow up with you shortly.\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[assoc.email],
        fail_silently=True,
    )
    send_mail(
        subject=f"[Association Registration] {assoc.association_name} ({assoc.heritage_country})",
        message=(
            f"Association: {assoc.association_name}\n"
            f"Country/Heritage: {assoc.heritage_country}\n"
            f"Contact: {assoc.contact_name} <{assoc.email}> ({assoc.phone})\n"
            f"Location: {assoc.city_province} | Members: {assoc.member_count}\n"
            f"Track: {assoc.get_participation_type_display()}\n\n{assoc.notes}\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[site.contact_email],
        fail_silently=True,
    )


def send_vendor_registration_email(vendor) -> None:
    """Confirm vendor registration and notify the festival coordinator."""
    site = SiteSettings.load()
    send_mail(
        subject=f"GhanaFest 2027 Vendor Application Received — {vendor.registration_code}",
        message=(
            f"Hello {vendor.contact_name},\n\n"
            f"Thank you for registering {vendor.business_name} ({vendor.registration_code}) as a vendor for GhanaFest Saskatchewan 2027 (August 20–22, 2027).\n"
            f"Category: {vendor.get_category_display()}\n"
            f"Schedule: {vendor.get_days_attending_display()}\n\n"
            f"Our vendor coordination team will review your application and follow up with booth guidelines and next steps.\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[vendor.email],
        fail_silently=True,
    )
    send_mail(
        subject=f"[Vendor Application: {vendor.registration_code}] {vendor.business_name}",
        message=(
            f"Business: {vendor.business_name}\n"
            f"Category: {vendor.get_category_display()}\n"
            f"Contact: {vendor.contact_name} <{vendor.email}> ({vendor.phone})\n"
            f"Location: {vendor.city_province} | Days: {vendor.get_days_attending_display()}\n"
            f"Electricity: {'Yes' if vendor.needs_electricity else 'No'} | Food Permit Confirmed: {'Yes' if vendor.food_permit_confirmed else 'No'}\n\n"
            f"{vendor.products_description}\n"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[site.contact_email],
        fail_silently=True,
    )
