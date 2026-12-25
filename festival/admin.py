import csv
from django.contrib import admin, messages
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.http import HttpResponse
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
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
from .emails import send_visa_approved_email
from .payments import refund_order


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    """Organized singleton editor for all site-wide copy, hero, banners, and footer."""

    fieldsets = (
        ('Brand & Footer', {
            'fields': (
                'site_name', 'brand_badge', 'brand_short_year', 'nav_tickets_cta',
                'site_logo', 'site_logo_path',
                'footer_description', 'venue_name', 'festival_dates',
                'doors_open_text', 'contact_email', 'copyright_text', 'footer_cities',
            ),
        }),
        ('Official Social Media & Business WhatsApp', {
            'fields': (
                'facebook_url', 'instagram_url', 'youtube_url', 'tiktok_url',
                ('whatsapp_url', 'whatsapp_display'),
            ),
        }),
        ('Corporate Company Profile', {
            'fields': (
                'company_legal_name', 'company_jurisdiction',
                'company_mission', 'company_overview',
            ),
        }),
        ('Home Hero & Ticker', {
            'fields': (
                'hero_eyebrow', 'hero_title_prefix', 'hero_title_accent', 'hero_title_suffix',
                'hero_lead', 'hero_primary_cta', 'hero_secondary_cta',
                'hero_image', 'hero_image_path',
                ('stat_1_value', 'stat_1_label'),
                ('stat_2_value', 'stat_2_label'),
                ('stat_3_value', 'stat_3_label'),
                'ticker_items_text',
            ),
        }),
        ('Home Section Headers', {
            'fields': (
                ('home_lineup_eyebrow', 'home_lineup_title'),
                ('home_gallery_eyebrow', 'home_gallery_title'),
                ('home_tickets_eyebrow', 'home_tickets_title'),
                ('home_shop_eyebrow', 'home_shop_title'),
            ),
        }),
        ('Home Extended Sections (About, Pillars, Stages, Schedule)', {
            'fields': (
                'home_about_eyebrow', 'home_about_title', 'home_about_body', 'home_about_cta',
                ('home_pillars_eyebrow', 'home_pillars_title'),
                ('home_stages_eyebrow', 'home_stages_title'),
                ('home_schedule_eyebrow', 'home_schedule_title'),
            ),
        }),
        ('Home Extended Sections (Culinary, Workshops, Impact, Voices, CTA)', {
            'fields': (
                'home_culinary_eyebrow', 'home_culinary_title', 'home_culinary_body',
                'home_culinary_image', 'home_culinary_image_path',
                ('home_workshops_eyebrow', 'home_workshops_title'),
                ('home_impact_eyebrow', 'home_impact_title'),
                ('impact_1_value', 'impact_1_label'),
                ('impact_2_value', 'impact_2_label'),
                ('impact_3_value', 'impact_3_label'),
                ('impact_4_value', 'impact_4_label'),
                ('home_testimonials_eyebrow', 'home_testimonials_title'),
                ('home_partners_eyebrow', 'home_partners_title'),
                'home_newsletter_eyebrow', 'home_newsletter_title', 'home_newsletter_subtitle',
                'home_final_cta_eyebrow', 'home_final_cta_title', 'home_final_cta_subtitle',
            ),
        }),
        ('About Page', {
            'fields': (
                'about_banner_eyebrow', 'about_banner_title', 'about_banner_subtitle',
                'about_story_eyebrow', 'about_story_title', 'about_story_body',
                'about_story_image', 'about_story_image_path',
                'about_lineup_eyebrow', 'about_lineup_title', 'about_lineup_subtitle',
                'about_faq_eyebrow', 'about_faq_title',
            ),
        }),
        ('Gallery, Tickets & Shop Banners', {
            'fields': (
                'gallery_banner_eyebrow', 'gallery_banner_title', 'gallery_banner_subtitle',
                'tickets_banner_eyebrow', 'tickets_banner_title', 'tickets_banner_subtitle', 'tickets_checkout_title',
                'shop_banner_eyebrow', 'shop_banner_title', 'shop_banner_subtitle',
                'checkout_banner_eyebrow', 'checkout_banner_title', 'checkout_banner_subtitle',
            ),
        }),
        ('Festival, Explore Africa, Visit & Community Banners', {
            'fields': (
                'festival_banner_eyebrow', 'festival_banner_title', 'festival_banner_subtitle',
                'explore_banner_eyebrow', 'explore_banner_title', 'explore_banner_subtitle',
                'visit_banner_eyebrow', 'visit_banner_title', 'visit_banner_subtitle',
                'get_involved_banner_eyebrow', 'get_involved_banner_title', 'get_involved_banner_subtitle',
                'sponsorship_banner_eyebrow', 'sponsorship_banner_title', 'sponsorship_banner_subtitle',
                'associations_banner_eyebrow', 'associations_banner_title', 'associations_banner_subtitle',
                'vendors_banner_eyebrow', 'vendors_banner_title', 'vendors_banner_subtitle',
                'contact_banner_eyebrow', 'contact_banner_title', 'contact_banner_subtitle',
            ),
        }),
        ('SEO, Social Sharing & Analytics', {
            'fields': (
                'seo_default_description', 'seo_keywords',
                'seo_og_image', 'seo_og_image_path',
                'twitter_handle', 'google_analytics_id',
            ),
        }),
        ('Commerce, Tax & Support Routing', {
            'fields': (
                ('tax_rate_percent', 'flat_shipping_cad', 'free_shipping_threshold_cad'),
                ('tickets_support_email', 'orders_support_email', 'media_support_email'),
            ),
        }),
        ('Ghana Culture Video & Visa Invitation', {
            'fields': (
                'enable_hero_video', 'culture_video', 'culture_video_path',
                'visa_section_eyebrow', 'visa_section_title', 'visa_section_subtitle',
                'visa_section_question', 'visa_section_body', 'visa_section_cta', 'visa_section_note',
                ('visa_admin_fee_cad', 'hospitality_package_price_cad'),
                'hospitality_inclusions_text', 'visa_steps_text', 'visa_disclaimer_text',
            ),
        }),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CulturalPillar)
class CulturalPillarAdmin(ModelAdmin):
    list_display = ('number_label', 'title', 'order')
    list_editable = ('order',)


@admin.register(FAQItem)
class FAQItemAdmin(ModelAdmin):
    list_display = ('question', 'is_expanded', 'order')
    list_editable = ('is_expanded', 'order')


@admin.register(Artist)
class ArtistAdmin(ModelAdmin):
    list_display = ('name', 'genre', 'stage', 'day', 'time_slot', 'is_headliner', 'order')
    list_filter = ('day', 'stage', 'is_headliner')
    list_editable = ('is_headliner', 'order')


@admin.register(GalleryItem)
class GalleryItemAdmin(ModelAdmin):
    list_display = ('title', 'category', 'year', 'photographer', 'featured', 'order')
    list_filter = ('category', 'year', 'featured')
    list_editable = ('featured', 'order')


@admin.register(TicketTier)
class TicketTierAdmin(ModelAdmin):
    list_display = ('name', 'price', 'remaining_qty', 'is_featured', 'order')
    list_editable = ('price', 'remaining_qty', 'is_featured', 'order')
    prepopulated_fields = {'slug': ('name',)}


class TicketPassInline(TabularInline):
    model = TicketPass
    extra = 0
    readonly_fields = ('pass_code', 'status', 'checked_in_at', 'checked_in_by')


@admin.action(description='Refund selected orders (Stripe + local status)')
def refund_selected_orders(modeladmin, request, queryset):
    refunded_count = 0
    for order in queryset:
        if refund_order(order):
            refunded_count += 1
    modeladmin.message_user(request, f'Refunded {refunded_count} order(s).', level=messages.SUCCESS)


@admin.action(description='Export selected rows to CSV')
def export_as_csv(modeladmin, request, queryset):
    meta = modeladmin.model._meta
    field_names = [field.name for field in meta.fields]
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename={meta.model_name}_export.csv'
    writer = csv.writer(response)
    writer.writerow(field_names)
    for obj in queryset:
        writer.writerow([getattr(obj, field) for field in field_names])
    return response


@admin.register(TicketOrder)
class TicketOrderAdmin(ModelAdmin):
    list_display = ('order_code', 'full_name', 'email', 'ticket_tier', 'quantity', 'total_amount', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'ticket_tier')
    readonly_fields = ('order_code', 'stripe_session_id', 'stripe_payment_intent_id', 'created_at')
    inlines = [TicketPassInline]
    actions = [refund_selected_orders, export_as_csv]


@admin.register(TicketPass)
class TicketPassAdmin(ModelAdmin):
    list_display = ('pass_code', 'order', 'status', 'checked_in_at', 'checked_in_by')
    list_filter = ('status',)
    search_fields = ('pass_code', 'order__order_code', 'order__email', 'order__full_name')
    readonly_fields = ('pass_code', 'checked_in_at', 'checked_in_by', 'created_at')
    actions = [export_as_csv]


@admin.register(PolicyPage)
class PolicyPageAdmin(ModelAdmin):
    list_display = ('title', 'slug', 'updated_at', 'order')
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ('name', 'sku', 'category', 'price', 'stock', 'stock_status', 'is_featured', 'order')
    list_filter = ('category', 'stock_status', 'is_featured')
    list_editable = ('price', 'stock', 'stock_status', 'is_featured', 'order')
    prepopulated_fields = {'slug': ('name',)}


class ShopOrderItemInline(TabularInline):
    model = ShopOrderItem
    extra = 0


@admin.register(ShopOrder)
class ShopOrderAdmin(ModelAdmin):
    list_display = ('order_code', 'full_name', 'email', 'fulfillment_method', 'city', 'total_amount', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'fulfillment_method', 'country')
    readonly_fields = ('order_code', 'stripe_session_id', 'stripe_payment_intent_id', 'created_at')
    inlines = [ShopOrderItemInline]
    actions = [refund_selected_orders, export_as_csv]


@admin.register(FestivalStage)
class FestivalStageAdmin(ModelAdmin):
    list_display = ('name', 'vibe_tag', 'capacity', 'order')
    list_editable = ('order',)


@admin.register(ScheduleHighlight)
class ScheduleHighlightAdmin(ModelAdmin):
    list_display = ('day_label', 'date_label', 'headline', 'order')
    list_editable = ('order',)


@admin.register(CulinaryItem)
class CulinaryItemAdmin(ModelAdmin):
    list_display = ('name', 'origin', 'order')
    list_editable = ('order',)


@admin.register(Workshop)
class WorkshopAdmin(ModelAdmin):
    list_display = ('title', 'host', 'schedule', 'order')
    list_editable = ('order',)


@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ('author_name', 'author_role', 'order')
    list_editable = ('order',)


@admin.register(Partner)
class PartnerAdmin(ModelAdmin):
    list_display = ('name', 'category', 'order')
    list_editable = ('order',)


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(ModelAdmin):
    list_display = ('email', 'created_at')
    readonly_fields = ('created_at',)
    actions = [export_as_csv]


@admin.register(HeritageSite)
class HeritageSiteAdmin(ModelAdmin):
    list_display = ('name', 'country', 'featured', 'order')
    list_editable = ('featured', 'order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(InvolvementInquiry)
class InvolvementInquiryAdmin(ModelAdmin):
    list_display = ('role', 'full_name', 'email', 'organization', 'created_at')
    list_filter = ('role',)
    readonly_fields = ('created_at',)


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ('topic', 'subject', 'full_name', 'email', 'created_at')
    list_filter = ('topic',)
    readonly_fields = ('created_at',)


@admin.register(HeroSlide)
class HeroSlideAdmin(ModelAdmin):
    list_display = ('eyebrow', 'title_prefix', 'title_accent', 'is_active', 'order')
    list_editable = ('is_active', 'order')


admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    pass


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.action(description='Approve & email selected Visa Invitation Requests')
def approve_visa_requests(modeladmin, request, queryset):
    approved_count = 0
    for visa_req in queryset:
        if visa_req.review_status != 'approved':
            visa_req.review_status = 'approved'
            visa_req.save(update_fields=['review_status'])
            send_visa_approved_email(visa_req)
            approved_count += 1
    modeladmin.message_user(request, f'Approved and notified {approved_count} request(s).', level=messages.SUCCESS)


@admin.register(VisaInvitationRequest)
class VisaInvitationRequestAdmin(ModelAdmin):
    list_display = (
        'request_code', 'full_name', 'package_type', 'nationality',
        'amount_cad', 'payment_status', 'review_status', 'letter_pdf_link', 'created_at',
    )
    list_filter = ('package_type', 'payment_status', 'review_status', 'country_of_residence')
    search_fields = ('request_code', 'full_name', 'email', 'passport_number', 'ticket_reference')
    readonly_fields = (
        'request_code', 'stripe_session_id', 'stripe_payment_intent_id',
        'linked_ticket_order', 'passport_download_link', 'letter_pdf_link', 'created_at',
    )
    actions = [approve_visa_requests, refund_selected_orders, export_as_csv]

    @admin.display(description='Passport File')
    def passport_download_link(self, obj):
        if obj.pk and obj.passport_biodata_page:
            url = reverse('festival:visa_passport_download', kwargs={'request_code': obj.request_code})
            return format_html('<a href="{}" target="_blank">Download Passport Scan</a>', url)
        return '-'

    @admin.display(description='Invitation PDF')
    def letter_pdf_link(self, obj):
        if obj.pk:
            url = reverse('festival:visa_letter_pdf', kwargs={'request_code': obj.request_code})
            return format_html('<a href="{}" target="_blank">Preview PDF</a>', url)
        return '-'


@admin.register(SponsorshipTier)
class SponsorshipTierAdmin(ModelAdmin):
    list_display = ('name', 'contribution_cad', 'is_featured', 'order')
    list_editable = ('contribution_cad', 'is_featured', 'order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(AssociationRegistration)
class AssociationRegistrationAdmin(ModelAdmin):
    list_display = ('association_name', 'heritage_country', 'contact_name', 'email', 'city_province', 'participation_type', 'is_approved', 'created_at')
    list_filter = ('participation_type', 'is_approved', 'heritage_country')
    list_editable = ('is_approved',)
    search_fields = ('association_name', 'heritage_country', 'contact_name', 'email')
    readonly_fields = ('created_at',)
    actions = [export_as_csv]


@admin.register(VisitGuideCard)
class VisitGuideCardAdmin(ModelAdmin):
    list_display = ('title', 'badge', 'badge_style', 'order')
    list_editable = ('badge_style', 'order')


@admin.register(VendorRegistration)
class VendorRegistrationAdmin(ModelAdmin):
    list_display = (
        'registration_code', 'business_name', 'category', 'contact_name',
        'email', 'days_attending', 'needs_electricity', 'is_approved', 'created_at',
    )
    list_filter = ('category', 'days_attending', 'needs_electricity', 'food_permit_confirmed', 'is_approved')
    list_editable = ('is_approved',)
    search_fields = ('registration_code', 'business_name', 'contact_name', 'email')
    readonly_fields = ('registration_code', 'created_at')
    actions = [export_as_csv]
