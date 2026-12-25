import io
import uuid
from decimal import Decimal
import qrcode
import qrcode.image.svg
from django.conf import settings
from django.db import models
from django.db.models import Sum
from django.templatetags.static import static
from django.utils import timezone


def generate_order_code(prefix: str) -> str:
    """Generate a short human-readable order code with a prefix."""
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


class SiteSettings(models.Model):
    """Editable global copy, hero, banners, stats, and footer details."""

    # Brand & Footer
    site_name = models.CharField(max_length=80, default='GhanaFest Saskatchewan')
    brand_badge = models.CharField(max_length=6, default='GF')
    brand_short_year = models.CharField(max_length=12, blank=True, default='')
    site_logo = models.ImageField(upload_to='site/', blank=True, null=True)
    site_logo_path = models.CharField(max_length=255, default='festival/images/ghanafest-logo.jpg')
    nav_tickets_cta = models.CharField(max_length=40, default='Buy Tickets')
    footer_description = models.TextField(
        default='GhanaFest Saskatchewan Event Productions Inc. — Three days of Ghanaian culture, African food and music, family activities, and live gospel worship in Regina, Saskatchewan.'
    )
    venue_name = models.CharField(max_length=140, default='Regina, Saskatchewan, Canada')
    festival_dates = models.CharField(max_length=100, default='August 20–22, 2027')
    doors_open_text = models.CharField(max_length=100, default='Fri–Sun • Three-Day Programme')
    contact_email = models.EmailField(default='info@ghanafestsask.ca')
    copyright_text = models.CharField(
        max_length=180,
        default='© 2027 GhanaFest Saskatchewan Event Productions Inc.',
    )
    footer_cities = models.CharField(max_length=140, default='Regina • Saskatoon • Saskatchewan • Diaspora')

    # Official Social Media & Business WhatsApp
    facebook_url = models.URLField(blank=True, default='https://facebook.com/ghanafestsask')
    instagram_url = models.URLField(blank=True, default='https://instagram.com/ghanafestsask')
    youtube_url = models.URLField(blank=True, default='https://youtube.com/@ghanafestsask')
    tiktok_url = models.URLField(blank=True, default='https://tiktok.com/@ghanafestsask')
    whatsapp_url = models.URLField(blank=True, default='https://wa.me/13065550199')
    whatsapp_display = models.CharField(max_length=40, blank=True, default='+1 (306) 555-0199')

    # Corporate Company Profile
    company_legal_name = models.CharField(
        max_length=160,
        default='GhanaFest Saskatchewan Event Productions Inc.',
    )
    company_jurisdiction = models.CharField(
        max_length=120,
        default='Incorporated in Saskatchewan, Canada',
    )
    company_mission = models.TextField(
        default='To celebrate Ghanaian heritage and connect African and Saskatchewan communities through culture, food, music, education, and Christian worship.'
    )
    company_overview = models.TextField(
        default='GhanaFest Saskatchewan Event Productions Inc. is the official organizing body behind GhanaFest Saskatchewan 2027 in Regina. We partner with local associations, artisans, vendors, and sponsors to deliver a welcoming, family-friendly cultural festival.'
    )

    # Home Hero
    hero_eyebrow = models.CharField(max_length=120, default='August 20–22, 2027 • Regina, Saskatchewan')
    hero_title_prefix = models.CharField(max_length=100, default='GhanaFest')
    hero_title_accent = models.CharField(max_length=60, default='Saskatchewan')
    hero_title_suffix = models.CharField(max_length=120, default='')
    hero_lead = models.TextField(
        default='Join us in Regina on August 20–22, 2027 for three days of Ghanaian culture, African food and music, family activities, and live gospel worship.'
    )
    hero_primary_cta = models.CharField(max_length=60, default='Explore the Festival')
    hero_secondary_cta = models.CharField(max_length=60, default='Buy Tickets')
    hero_image = models.ImageField(upload_to='site/', blank=True, null=True)
    hero_image_path = models.CharField(max_length=255, default='festival/images/hero-festival.jpg')

    stat_1_value = models.CharField(max_length=30, default='Aug 20–22')
    stat_1_label = models.CharField(max_length=60, default='2027 Festival Dates')
    stat_2_value = models.CharField(max_length=30, default='3 Days')
    stat_2_label = models.CharField(max_length=60, default='Culture, Market & Worship')
    stat_3_value = models.CharField(max_length=30, default='Regina, SK')
    stat_3_label = models.CharField(max_length=60, default='Host City, Canada')

    ticker_items_text = models.TextField(
        default='August 20–22, 2027 • Regina, SK\nFriday Cultural Day\nSaturday Family & Market Day\nSunday Worship Concert\nExplore Africa Heritage',
        help_text='One ticker phrase per line.',
    )

    # Home Section Headers
    home_lineup_eyebrow = models.CharField(max_length=80, default='2027 Lineup')
    home_lineup_title = models.CharField(max_length=120, default='Performers & Announcements')
    home_gallery_eyebrow = models.CharField(max_length=80, default='Visual Archive')
    home_gallery_title = models.CharField(max_length=120, default='Cultural Highlights')
    home_tickets_eyebrow = models.CharField(max_length=80, default='Festival Passes')
    home_tickets_title = models.CharField(max_length=120, default='Choose Your Experience')
    home_shop_eyebrow = models.CharField(max_length=80, default='Official Merch')
    home_shop_title = models.CharField(max_length=120, default='Shop GhanaFest')

    # Home Extended Sections
    home_about_eyebrow = models.CharField(max_length=80, default='Heritage & Vision')
    home_about_title = models.CharField(max_length=140, default='Three Days Where Ghana Meets Saskatchewan')
    home_about_body = models.TextField(
        default='GhanaFest Saskatchewan brings people together in Regina through Ghanaian culture, African heritage, food, music, family activities, and live gospel worship.'
    )
    home_about_cta = models.CharField(max_length=60, default='Read Our Story')

    home_pillars_eyebrow = models.CharField(max_length=80, default='Cultural Pillars')
    home_pillars_title = models.CharField(max_length=120, default='What to Experience')

    home_stages_eyebrow = models.CharField(max_length=80, default='Venue & Zones')
    home_stages_title = models.CharField(max_length=120, default='Festival Zones in Regina')

    home_schedule_eyebrow = models.CharField(max_length=80, default='Three-Day Programme')
    home_schedule_title = models.CharField(max_length=120, default='Three Days of GhanaFest')

    home_culinary_eyebrow = models.CharField(max_length=80, default='Culinary Courtyard')
    home_culinary_title = models.CharField(max_length=120, default='African Food & Market Flavours')
    home_culinary_body = models.TextField(
        default='Meet local food vendors on Saturday Family & Market Day and enjoy authentic Ghanaian and African dishes, pastries, and refreshing drinks.'
    )
    home_culinary_image = models.ImageField(upload_to='site/', blank=True, null=True)
    home_culinary_image_path = models.CharField(max_length=255, default='festival/images/gallery-food.jpg')

    home_workshops_eyebrow = models.CharField(max_length=80, default='Community & Culture')
    home_workshops_title = models.CharField(max_length=120, default='Activities & Engagement')

    home_impact_eyebrow = models.CharField(max_length=80, default='2027 Overview')
    home_impact_title = models.CharField(max_length=120, default='Planned Festival Highlights')
    impact_1_value = models.CharField(max_length=30, default='Aug 20–22')
    impact_1_label = models.CharField(max_length=80, default='2027 Dates in Regina')
    impact_2_value = models.CharField(max_length=30, default='3 Days')
    impact_2_label = models.CharField(max_length=80, default='Culture, Market & Worship')
    impact_3_value = models.CharField(max_length=30, default='4 Sites')
    impact_3_label = models.CharField(max_length=80, default='Explore Africa Profiles')
    impact_4_value = models.CharField(max_length=30, default='CAD $40+')
    impact_4_label = models.CharField(max_length=80, default='Sunday Worship Concert')

    home_testimonials_eyebrow = models.CharField(max_length=80, default='Community Voices')
    home_testimonials_title = models.CharField(max_length=120, default='Words from Our Community')

    home_partners_eyebrow = models.CharField(max_length=80, default='Partners & Sponsors')
    home_partners_title = models.CharField(max_length=120, default='Confirmed Partners')

    home_newsletter_eyebrow = models.CharField(max_length=80, default='Stay in the Loop')
    home_newsletter_title = models.CharField(max_length=120, default='Get Ticket & Programme Updates')
    home_newsletter_subtitle = models.TextField(
        default='Join our mailing list for 2027 schedule announcements, Regina visitor updates, and ticket alerts.'
    )

    home_final_cta_eyebrow = models.CharField(max_length=80, default='August 20–22, 2027 • Regina, SK')
    home_final_cta_title = models.CharField(max_length=140, default='Celebrate GhanaFest Saskatchewan 2027.')
    home_final_cta_subtitle = models.TextField(
        default='Join us in Regina for three days of Ghanaian culture, family market activities, and live gospel worship.'
    )

    # About Page
    about_banner_eyebrow = models.CharField(max_length=80, default='Our Story & Company Profile')
    about_banner_title = models.CharField(max_length=160, default='GhanaFest Saskatchewan Event Productions Inc.')
    about_banner_subtitle = models.TextField(
        default='GhanaFest Saskatchewan brings people together through Ghanaian culture, African heritage and community celebration in Regina, Saskatchewan.'
    )
    about_story_eyebrow = models.CharField(max_length=80, default='Company Profile & Mission')
    about_story_title = models.CharField(max_length=140, default='Connecting Communities in Saskatchewan')
    about_story_body = models.TextField(
        default='Our festival in Regina creates space for families, artists, African community associations, local businesses, and churches to connect through culture, food, music, and worship.'
    )
    about_story_image = models.ImageField(upload_to='site/', blank=True, null=True)
    about_story_image_path = models.CharField(max_length=255, default='festival/images/gallery-art.jpg')
    about_lineup_eyebrow = models.CharField(max_length=80, default='2027 Programme')
    about_lineup_title = models.CharField(max_length=120, default='Performer Announcements')
    about_lineup_subtitle = models.TextField(
        default='Confirmed artists and stage times for August 20–22, 2027 will be published here as they are approved.'
    )
    about_faq_eyebrow = models.CharField(max_length=80, default='Visitor Info')
    about_faq_title = models.CharField(max_length=120, default='Frequently Asked Questions')

    # Gallery Page
    gallery_banner_eyebrow = models.CharField(max_length=80, default='Visual Archive')
    gallery_banner_title = models.CharField(max_length=140, default='Culture, Craft & Heritage.')
    gallery_banner_subtitle = models.TextField(
        default='Explore cultural drumming, handwoven textiles, African culinary traditions, and heritage highlights. Click any frame to open the lightbox.'
    )

    # Tickets Page
    tickets_banner_eyebrow = models.CharField(max_length=80, default='August 20–22, 2027 • Regina, SK')
    tickets_banner_title = models.CharField(max_length=140, default='Reserve Your Festival Pass.')
    tickets_banner_subtitle = models.TextField(
        default='Select a pass tier below to update your booking summary in real time and receive your instant digital pass.'
    )
    tickets_checkout_title = models.CharField(max_length=100, default='Pass Checkout')

    # Shop & Checkout Pages
    shop_banner_eyebrow = models.CharField(max_length=80, default='Limited Edition Merchandise')
    shop_banner_title = models.CharField(max_length=140, default='The GhanaFest Collection.')
    shop_banner_subtitle = models.TextField(
        default='Heavyweight apparel, Adinkra accessories, limited vinyl pressings, and archival art prints crafted with Ghanaian studios.'
    )
    checkout_banner_eyebrow = models.CharField(max_length=80, default='Merchandise Checkout')
    checkout_banner_title = models.CharField(max_length=140, default='Review Your Festival Bag.')
    checkout_banner_subtitle = models.TextField(
        default='Complete your shipping details below or adjust item quantities before placing your order.'
    )

    # SEO & Social Sharing
    seo_default_description = models.TextField(
        default='GhanaFest Saskatchewan (August 2027 in Regina, SK) — Three days of Ghanaian culture, African food and music, family activities, Explore Africa heritage, and live gospel worship.'
    )
    seo_keywords = models.CharField(
        max_length=255,
        default='GhanaFest Saskatchewan, Regina festival, Ghanaian culture Canada, African food Regina, Worship Concert, Explore Africa',
    )
    seo_og_image = models.ImageField(upload_to='seo/', blank=True, null=True)
    seo_og_image_path = models.CharField(max_length=255, default='festival/images/hero-festival.jpg')
    twitter_handle = models.CharField(max_length=60, blank=True)
    google_analytics_id = models.CharField(
        max_length=40,
        blank=True,
        help_text='Optional GA4 Measurement ID (e.g. G-XXXXXXXXXX). Personal order details are never sent.',
    )

    # Commerce, Tax & Support Routing
    tax_rate_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('11.00'))
    flat_shipping_cad = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('12.00'))
    free_shipping_threshold_cad = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('100.00'))
    tickets_support_email = models.EmailField(default='tickets@ghanafestsask.ca')
    orders_support_email = models.EmailField(default='store@ghanafestsask.ca')
    media_support_email = models.EmailField(default='media@ghanafestsask.ca')

    # Ghana Culture Background Video
    enable_hero_video = models.BooleanField(default=True)
    culture_video = models.FileField(upload_to='videos/', blank=True, null=True)
    culture_video_path = models.CharField(
        max_length=255,
        blank=True,
        default='festival/videos/ghana-culture.mp4',
    )

    # International Visa Invitation & Hospitality Package
    visa_section_eyebrow = models.CharField(max_length=100, default='Join Us in Canada 🇨🇦')
    visa_section_title = models.CharField(max_length=140, default='GhanaFest Saskatchewan 2027')
    visa_section_subtitle = models.CharField(
        max_length=160,
        default='August 20–22, 2027 | Regina, Saskatchewan, Canada',
    )
    visa_section_question = models.CharField(
        max_length=220,
        default='Are you travelling from outside Canada to attend GhanaFest Saskatchewan 2027?',
    )
    visa_section_body = models.TextField(
        default='International attendees requiring a Canadian visitor visa may request an official event invitation letter to support their visa application, subject to registration and verification.'
    )
    visa_section_cta = models.CharField(max_length=80, default='Request Visa Invitation Letter')
    visa_section_note = models.CharField(max_length=160, default='Invitation letters do not guarantee visa approval.')
    visa_admin_fee_cad = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('50.00'))
    hospitality_package_price_cad = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('1000.00'))
    hospitality_inclusions_text = models.TextField(
        default=(
            'Official event invitation letter\n'
            'Three-day festival access\n'
            'VIP gospel concert ticket\n'
            'Four nights of shared accommodation\n'
            'Airport pickup and drop-off\n'
            'Regina sightseeing tour\n'
            'GhanaFest branded jersey\n'
            'Festival souvenir package'
        ),
        help_text='One inclusion per line.',
    )
    visa_steps_text = models.TextField(
        default=(
            'Complete international attendee registration\n'
            'Submit required information and passport biodata document\n'
            'Pay the administrative processing fee or hospitality package\n'
            'GhanaFest team reviews and verifies the application\n'
            'Approved invitation letter is sent by email'
        ),
        help_text='One processing step per line.',
    )
    visa_disclaimer_text = models.TextField(
        default=(
            'GhanaFest Saskatchewan Event Productions Inc. issues event invitation letters to eligible international attendees for the purpose of attending GhanaFest Saskatchewan.\n\n'
            'The administrative processing fee does not constitute a visa application fee or guarantee the issuance of a Canadian visa. All visa decisions are made exclusively by Immigration, Refugees and Citizenship Canada (IRCC).\n\n'
            'Applicants are responsible for their visa applications, travel arrangements, accommodation and other associated expenses. Invitation letters are subject to verification and approval by the GhanaFest organizing team.'
        )
    )

    # Festival 2027, Explore Africa, Visit, Get Involved, Sponsorship, Associations & Contact Banners
    festival_banner_eyebrow = models.CharField(max_length=100, default='August 20–22, 2027 • Regina, Saskatchewan')
    festival_banner_title = models.CharField(max_length=140, default='Three Days of GhanaFest 2027.')
    festival_banner_subtitle = models.TextField(
        default='Friday Cultural Day, Saturday Family & Market Day, and Sunday Worship Concert — explore the planned three-day programme and admission details.'
    )
    explore_banner_eyebrow = models.CharField(max_length=100, default='Heritage & History')
    explore_banner_title = models.CharField(max_length=140, default='Explore Africa.')
    explore_banner_subtitle = models.TextField(
        default='GhanaFest begins with Ghana and opens a window onto the wider African continent. From Atlantic coastal towns to the Ethiopian highlands, these places tell stories of faith, trade, architecture, and remembrance.'
    )
    visit_banner_eyebrow = models.CharField(max_length=100, default='August 20–22, 2027 • Regina, Saskatchewan')
    visit_banner_title = models.CharField(max_length=140, default='Plan Your Visit.')
    visit_banner_subtitle = models.TextField(
        default='Everything you need for a welcoming, family-friendly weekend in Regina: directions, parking, transit, accessibility, and local stays.'
    )
    get_involved_banner_eyebrow = models.CharField(max_length=100, default='Vendors • Sponsors • Volunteers • Performers')
    get_involved_banner_title = models.CharField(max_length=140, default='Get Involved in GhanaFest 2027.')
    get_involved_banner_subtitle = models.TextField(
        default='Join food and craft vendors, community sponsors, volunteers, and performing artists bringing Ghanaian and African heritage to Saskatchewan.'
    )
    sponsorship_banner_eyebrow = models.CharField(max_length=100, default='August 20–22, 2027 • Regina, Saskatchewan')
    sponsorship_banner_title = models.CharField(max_length=140, default='Sponsor GhanaFest Saskatchewan 2027.')
    sponsorship_banner_subtitle = models.TextField(
        default='Align your organization with Regina’s celebration of Ghanaian culture, African heritage, family market activities, and live gospel worship.'
    )
    associations_banner_eyebrow = models.CharField(max_length=100, default='August 20–22, 2027 • Regina, Saskatchewan')
    associations_banner_title = models.CharField(max_length=140, default='African Community Association Registration.')
    associations_banner_subtitle = models.TextField(
        default='GhanaFest Saskatchewan welcomes African cultural associations across Saskatchewan and Canada to participate in showcases, flag ceremonies, and community booths.'
    )
    vendors_banner_eyebrow = models.CharField(max_length=100, default='Saturday Family & Market Day • Aug 21, 2027')
    vendors_banner_title = models.CharField(max_length=140, default='Vendor Registration.')
    vendors_banner_subtitle = models.TextField(
        default='Apply for a food, craft, fashion, or community business booth at GhanaFest Saskatchewan 2027 in Regina.'
    )
    contact_banner_eyebrow = models.CharField(max_length=100, default='Official Support & Routing')
    contact_banner_title = models.CharField(max_length=140, default='Contact GhanaFest Saskatchewan.')
    contact_banner_subtitle = models.TextField(
        default='Reach the right coordinator for ticket help, store orders, media accreditation, or general festival support.'
    )

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def ticker_items(self):
        return [line.strip() for line in self.ticker_items_text.splitlines() if line.strip()]

    @property
    def hero_image_url(self):
        if self.hero_image:
            return self.hero_image.url
        return static(self.hero_image_path)

    @property
    def about_story_image_url(self):
        if self.about_story_image:
            return self.about_story_image.url
        return static(self.about_story_image_path)

    @property
    def home_culinary_image_url(self):
        if self.home_culinary_image:
            return self.home_culinary_image.url
        return static(self.home_culinary_image_path)

    @property
    def seo_og_image_url(self):
        if self.seo_og_image:
            return self.seo_og_image.url
        return static(self.seo_og_image_path)

    @property
    def culture_video_url(self):
        if self.culture_video:
            return self.culture_video.url
        return static(self.culture_video_path) if self.culture_video_path else ''

    @property
    def site_logo_url(self):
        if self.site_logo:
            return self.site_logo.url
        return static(self.site_logo_path)

    @property
    def hospitality_inclusions_list(self):
        return [line.strip() for line in self.hospitality_inclusions_text.splitlines() if line.strip()]

    @property
    def visa_steps_list(self):
        return [line.strip() for line in self.visa_steps_text.splitlines() if line.strip()]

    def __str__(self):
        return f"{self.site_name} Settings"


class CulturalPillar(models.Model):
    """Editable cultural pillar card displayed on the About page."""

    number_label = models.CharField(max_length=12, default='01.')
    title = models.CharField(max_length=100)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.number_label} {self.title}"


class FAQItem(models.Model):
    """Editable FAQ accordion item displayed on the About page."""

    question = models.CharField(max_length=200)
    answer = models.TextField()
    is_expanded = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'FAQ Item'
        verbose_name_plural = 'FAQ Items'

    def __str__(self):
        return self.question


class Artist(models.Model):
    """Festival performer or cultural showcase act."""

    name = models.CharField(max_length=120)
    genre = models.CharField(max_length=80)
    stage = models.CharField(max_length=80)
    day = models.CharField(max_length=40)
    time_slot = models.CharField(max_length=40)
    bio = models.TextField()
    image = models.ImageField(upload_to='artists/', blank=True, null=True)
    image_path = models.CharField(max_length=255, blank=True)
    is_headliner = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(self.image_path) if self.image_path else ''

    def __str__(self):
        return f"{self.name} ({self.day})"


class GalleryItem(models.Model):
    """Curated photography and visual moments from the festival."""

    CATEGORY_CHOICES = [
        ('performances', 'Performances'),
        ('art', 'Art & Craft'),
        ('culinary', 'Culinary'),
        ('crowd', 'Crowd & Vibes'),
    ]

    title = models.CharField(max_length=140)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    year = models.PositiveIntegerField(default=2025)
    photographer = models.CharField(max_length=100, default='GhanaFest Collective')
    caption = models.TextField(blank=True)
    image = models.ImageField(upload_to='gallery/', blank=True, null=True)
    image_path = models.CharField(max_length=255, blank=True)
    featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-year', 'title']

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(self.image_path) if self.image_path else ''

    def __str__(self):
        return self.title


class TicketTier(models.Model):
    """Available festival pass tiers."""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    subtitle = models.CharField(max_length=160)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    badge = models.CharField(max_length=40, blank=True)
    description = models.TextField()
    perks_text = models.TextField(help_text='One perk per line')
    remaining_qty = models.PositiveIntegerField(default=250)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'price']

    @property
    def perks_list(self):
        return [line.strip() for line in self.perks_text.splitlines() if line.strip()]

    @property
    def available_qty(self) -> int:
        """Remaining quantity minus active 15-minute checkout holds."""
        held = (
            self.orders.filter(payment_status='pending', reserved_until__gt=timezone.now())
            .aggregate(total=Sum('quantity'))
            .get('total')
            or 0
        )
        return max(0, self.remaining_qty - held)

    def __str__(self):
        return f"{self.name} (${self.price})"


class TicketOrder(models.Model):
    """Recorded ticket reservation and pass purchase."""

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
        ('demo', 'Demo (No Stripe Key)'),
    ]

    order_code = models.CharField(max_length=24, unique=True, blank=True)
    full_name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    ticket_tier = models.ForeignKey(TicketTier, on_delete=models.PROTECT, related_name='orders')
    quantity = models.PositiveIntegerField(default=1)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    reserved_until = models.DateTimeField(blank=True, null=True)
    stripe_session_id = models.CharField(max_length=255, blank=True)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_code:
            self.order_code = generate_order_code('GF-TIX')
        if not self.total_amount and self.ticket_tier_id:
            self.total_amount = self.ticket_tier.price * Decimal(self.quantity)
        super().save(*args, **kwargs)

    def ensure_passes(self):
        """Create one unique TicketPass per ticket quantity if not already issued."""
        existing = self.passes.count()
        for _ in range(max(0, self.quantity - existing)):
            TicketPass.objects.create(order=self)
        return self.passes.all()

    def __str__(self):
        return f"{self.order_code} - {self.full_name}"


class Product(models.Model):
    """Official festival merchandise and curated craft items."""

    CATEGORY_CHOICES = [
        ('jerseys', 'Jerseys'),
        ('accessories', 'Accessories'),
        ('souvenirs', 'Souvenirs'),
    ]

    STOCK_STATUS_CHOICES = [
        ('in_stock', 'In Stock'),
        ('pre_order', 'Pre-Order (Stock Pending)'),
        ('coming_soon', 'Coming Soon'),
        ('out_of_stock', 'Out of Stock'),
    ]

    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    sku = models.CharField(max_length=40, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    badge = models.CharField(max_length=40, blank=True)
    description = models.TextField()
    sizes_text = models.CharField(max_length=80, blank=True, help_text='Comma-separated sizes, e.g. S,M,L,XL')
    fulfillment_note = models.CharField(max_length=180, blank=True, default='Ships across Canada or Regina festival pickup')
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    image_path = models.CharField(max_length=255, blank=True)
    stock = models.PositiveIntegerField(default=50)
    stock_status = models.CharField(max_length=20, choices=STOCK_STATUS_CHOICES, default='pre_order')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    @property
    def sizes_list(self):
        return [s.strip() for s in self.sizes_text.split(',') if s.strip()]

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(self.image_path) if self.image_path else ''

    def __str__(self):
        return self.name


class ShopOrder(models.Model):
    """Completed merchandise order."""

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
        ('demo', 'Demo (No Stripe Key)'),
    ]

    FULFILLMENT_CHOICES = [
        ('shipping', 'Standard Shipping'),
        ('pickup', 'Regina Pickup'),
    ]

    order_code = models.CharField(max_length=24, unique=True, blank=True)
    full_name = models.CharField(max_length=140)
    email = models.EmailField()
    fulfillment_method = models.CharField(max_length=20, choices=FULFILLMENT_CHOICES, default='shipping')
    shipping_address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, default='Regina')
    country = models.CharField(max_length=100, default='Canada')
    subtotal_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    shipping_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    tax_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    reserved_until = models.DateTimeField(blank=True, null=True)
    stripe_session_id = models.CharField(max_length=255, blank=True)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_code:
            self.order_code = generate_order_code('GF-SHOP')
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_code} - {self.full_name}"


class ShopOrderItem(models.Model):
    """Individual line item inside a merchandise order."""

    order = models.ForeignKey(ShopOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    size = models.CharField(max_length=20, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def line_total(self):
        return self.unit_price * Decimal(self.quantity)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"


class FestivalStage(models.Model):
    """Editable festival stage/venue zone displayed on the Home page."""

    name = models.CharField(max_length=100)
    vibe_tag = models.CharField(max_length=60)
    capacity = models.CharField(max_length=40, default='5,000 Guests')
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class ScheduleHighlight(models.Model):
    """Editable day-by-day highlight card for the Home page."""

    day_label = models.CharField(max_length=40)
    date_label = models.CharField(max_length=40)
    headline = models.CharField(max_length=120)
    highlights_text = models.TextField(help_text='One highlight per line')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    @property
    def highlights_list(self):
        return [line.strip() for line in self.highlights_text.splitlines() if line.strip()]

    def __str__(self):
        return f"{self.day_label} — {self.headline}"


class CulinaryItem(models.Model):
    """Editable dish/drink spotlight for the Home Culinary Courtyard section."""

    name = models.CharField(max_length=100)
    origin = models.CharField(max_length=80)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Workshop(models.Model):
    """Editable workshop or panel session displayed on the Home page."""

    title = models.CharField(max_length=120)
    host = models.CharField(max_length=100)
    schedule = models.CharField(max_length=80)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    """Editable guest or artist quote displayed on the Home page."""

    quote = models.TextField()
    author_name = models.CharField(max_length=100)
    author_role = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.author_name} ({self.author_role})"


class Partner(models.Model):
    """Editable festival partner or sponsor displayed on the Home page."""

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=60)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class NewsletterSubscriber(models.Model):
    """Newsletter signups captured from the Home page."""

    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.email


class HeritageSite(models.Model):
    """Illustrated African heritage profile for Explore Africa."""

    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    country = models.CharField(max_length=80)
    summary = models.TextField()
    historical_account = models.TextField()
    image = models.ImageField(upload_to='heritage/', blank=True, null=True)
    image_path = models.CharField(max_length=255, blank=True)
    photo_credit = models.CharField(max_length=120, default='UNESCO World Heritage Centre')
    alt_text = models.CharField(max_length=200)
    source_url = models.URLField(blank=True)
    featured = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(self.image_path) if self.image_path else ''

    def __str__(self):
        return f"{self.name}, {self.country}"


class InvolvementInquiry(models.Model):
    """Vendor, sponsor, volunteer, or performer enquiry from Get Involved."""

    ROLE_CHOICES = [
        ('vendor', 'Vendor'),
        ('sponsor', 'Sponsor'),
        ('volunteer', 'Volunteer'),
        ('performer', 'Performer'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    full_name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    organization = models.CharField(max_length=140, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Involvement Inquiries'

    def __str__(self):
        return f"[{self.get_role_display()}] {self.full_name}"


class ContactMessage(models.Model):
    """General, ticket, order, or media support enquiry from Contact page."""

    TOPIC_CHOICES = [
        ('tickets', 'Tickets & Admission'),
        ('orders', 'Store & Orders'),
        ('media', 'Media & Press'),
        ('general', 'General Support'),
    ]

    topic = models.CharField(max_length=20, choices=TOPIC_CHOICES, default='general')
    full_name = models.CharField(max_length=140)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_topic_display()}] {self.subject}"


class HeroSlide(models.Model):
    """Dynamic hero carousel slide editable in Django Admin."""

    eyebrow = models.CharField(max_length=120)
    title_prefix = models.CharField(max_length=100)
    title_accent = models.CharField(max_length=60, blank=True)
    title_suffix = models.CharField(max_length=120, blank=True)
    lead = models.TextField()
    primary_cta_label = models.CharField(max_length=60, default='Explore the Festival')
    primary_cta_url = models.CharField(max_length=200, default='/festival/')
    secondary_cta_label = models.CharField(max_length=60, blank=True, default='Buy Tickets')
    secondary_cta_url = models.CharField(max_length=200, blank=True, default='/tickets/')
    image = models.ImageField(upload_to='hero/', blank=True, null=True)
    image_path = models.CharField(max_length=255, blank=True, default='festival/images/hero-festival.jpg')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static(self.image_path) if self.image_path else static('festival/images/hero-festival.jpg')

    def __str__(self):
        return f"{self.title_prefix} {self.title_accent}".strip()


class TicketPass(models.Model):
    """Individual scannable QR pass issued for each ticket in an order."""

    STATUS_CHOICES = [
        ('valid', 'Valid'),
        ('used', 'Checked In'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    order = models.ForeignKey(TicketOrder, on_delete=models.CASCADE, related_name='passes')
    pass_code = models.CharField(max_length=28, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='valid')
    checked_in_at = models.DateTimeField(blank=True, null=True)
    checked_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='checked_in_passes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        if not self.pass_code:
            self.pass_code = generate_order_code('GF-PASS')
        super().save(*args, **kwargs)

    @property
    def qr_svg(self) -> str:
        """Render an inline SVG QR code encoding the unique pass_code."""
        img = qrcode.make(self.pass_code, image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=2)
        buf = io.BytesIO()
        img.save(buf)
        return buf.getvalue().decode('utf-8')

    def __str__(self):
        return f"{self.pass_code} ({self.get_status_display()})"


class PolicyPage(models.Model):
    """Editable legal, accessibility, ticket, and store policy pages."""

    title = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    summary = models.TextField()
    body = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return self.title


class VisaInvitationRequest(models.Model):
    """International attendee visa invitation letter or $1,000 hospitality package request."""

    PACKAGE_CHOICES = [
        ('invitation_only', 'Official Visa Invitation Letter'),
        ('hospitality_package', '$1,000 Hospitality Package'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
        ('demo', 'Demo (No Stripe Key)'),
    ]

    REVIEW_STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved — Letter Sent'),
        ('rejected', 'Not Approved'),
    ]

    request_code = models.CharField(max_length=24, unique=True, blank=True)
    package_type = models.CharField(max_length=30, choices=PACKAGE_CHOICES, default='invitation_only')
    full_name = models.CharField(max_length=160, help_text='Full name as shown on passport')
    date_of_birth = models.DateField()
    nationality = models.CharField(max_length=100)
    country_of_residence = models.CharField(max_length=100)
    passport_number = models.CharField(max_length=60)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    residential_address = models.TextField()
    purpose_of_attending = models.TextField()
    expected_arrival_date = models.DateField()
    expected_departure_date = models.DateField()
    passport_biodata_page = models.FileField(upload_to='visa_passports/')
    ticket_reference = models.CharField(max_length=80, blank=True)
    disclaimer_accepted = models.BooleanField(default=False)
    amount_cad = models.DecimalField(max_digits=8, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    review_status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES, default='submitted')
    stripe_session_id = models.CharField(max_length=255, blank=True)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    linked_ticket_order = models.OneToOneField(
        TicketOrder,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='visa_request',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Visa Invitation Request'
        verbose_name_plural = 'Visa Invitation Requests'

    def save(self, *args, **kwargs):
        if not self.request_code:
            self.request_code = generate_order_code('GF-VISA')
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.request_code} — {self.full_name} ({self.get_package_type_display()})"


class SponsorshipTier(models.Model):
    """Editable sponsorship packages displayed on /sponsorship/."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    contribution_cad = models.DecimalField(max_digits=10, decimal_places=2)
    badge = models.CharField(max_length=40, blank=True)
    summary = models.TextField()
    benefits_text = models.TextField(help_text='One benefit per line')
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', '-contribution_cad']

    @property
    def benefits_list(self):
        return [line.strip() for line in self.benefits_text.splitlines() if line.strip()]

    def __str__(self):
        return f"{self.name} (CAD ${self.contribution_cad})"


class AssociationRegistration(models.Model):
    """African community association registration for GhanaFest Saskatchewan."""

    PARTICIPATION_CHOICES = [
        ('cultural_showcase', 'Cultural Dance / Music Showcase'),
        ('booth_market', 'Community Info / Food / Craft Booth'),
        ('parade_flags', 'Flag Ceremony & Community Parade'),
        ('general_partner', 'General Community Partnership'),
    ]

    association_name = models.CharField(max_length=160)
    heritage_country = models.CharField(max_length=100, help_text='Country or region represented')
    contact_name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    city_province = models.CharField(max_length=120, default='Regina, SK')
    member_count = models.PositiveIntegerField(default=25)
    participation_type = models.CharField(max_length=30, choices=PARTICIPATION_CHOICES, default='cultural_showcase')
    notes = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Association Registration'
        verbose_name_plural = 'Association Registrations'

    def __str__(self):
        return f"{self.association_name} ({self.heritage_country})"


class VisitGuideCard(models.Model):
    """Editable visitor guide cards displayed on /visit/."""

    BADGE_STYLE_CHOICES = [
        ('default', 'Default Green'),
        ('emerald', 'Emerald'),
        ('terracotta', 'Terracotta'),
    ]

    badge = models.CharField(max_length=60)
    badge_style = models.CharField(max_length=20, choices=BADGE_STYLE_CHOICES, default='default')
    title = models.CharField(max_length=120)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class VendorRegistration(models.Model):
    """Dedicated vendor booth registration for GhanaFest Saskatchewan."""

    CATEGORY_CHOICES = [
        ('food', 'African Food & Beverage Vendor'),
        ('crafts', 'Arts, Crafts & Textiles'),
        ('fashion', 'Fashion, Apparel & Accessories'),
        ('services', 'Community / Business Services'),
    ]

    DAYS_CHOICES = [
        ('saturday', 'Saturday Family & Market Day (Aug 21, 2027)'),
        ('weekend', 'All 3 Days (Aug 20–22, 2027)'),
    ]

    registration_code = models.CharField(max_length=24, unique=True, blank=True)
    business_name = models.CharField(max_length=160)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='food')
    contact_name = models.CharField(max_length=140)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    city_province = models.CharField(max_length=120, default='Regina, SK')
    days_attending = models.CharField(max_length=20, choices=DAYS_CHOICES, default='saturday')
    products_description = models.TextField(help_text='Describe food items, crafts, or services you plan to offer')
    needs_electricity = models.BooleanField(default=False)
    food_permit_confirmed = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Vendor Registration'
        verbose_name_plural = 'Vendor Registrations'

    def save(self, *args, **kwargs):
        if not self.registration_code:
            self.registration_code = generate_order_code('GF-VEND')
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.registration_code} — {self.business_name}"
