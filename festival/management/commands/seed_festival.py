from decimal import Decimal
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from festival.models import (
    Artist,
    CulinaryItem,
    CulturalPillar,
    FAQItem,
    FestivalStage,
    GalleryItem,
    HeritageSite,
    HeroSlide,
    Partner,
    PolicyPage,
    Product,
    ScheduleHighlight,
    SiteSettings,
    Testimonial,
    TicketTier,
    Workshop,
)


class Command(BaseCommand):
    help = 'Seed initial GhanaFest 2026 lineup, gallery, ticket tiers, and merchandise.'

    def handle(self, *args, **options):
        artists = [
            {
                'name': 'Kojo Antwi & The Gold Brass',
                'genre': 'Highlife Legends',
                'stage': 'Black Star Main Stage',
                'day': 'Friday',
                'time_slot': '9:30 PM',
                'bio': 'Ten-piece brass and guitar ensemble celebrating five decades of Ghanaian Highlife.',
                'is_headliner': True,
                'order': 1,
            },
            {
                'name': 'Amaarae & Palm Ensemble',
                'genre': 'Alté / Afro-Fusion',
                'stage': 'Black Star Main Stage',
                'day': 'Saturday',
                'time_slot': '10:15 PM',
                'bio': 'Genre-bending alté pop with live percussion, strings, and choreographed visuals.',
                'is_headliner': True,
                'order': 2,
            },
            {
                'name': 'Gyedu-Blay Ambolley',
                'genre': 'Simigwa Funk',
                'stage': 'Independence Pavilion',
                'day': 'Saturday',
                'time_slot': '7:45 PM',
                'bio': 'Pioneering Ghanaian funk-rap icon bringing electric horns and infectious grooves.',
                'is_headliner': True,
                'order': 3,
            },
            {
                'name': 'Shatta & Accra Sound System',
                'genre': 'Afrobeats / Dancehall',
                'stage': 'Black Star Main Stage',
                'day': 'Sunday',
                'time_slot': '10:00 PM',
                'bio': 'Closing-night anthem set backed by Accra’s heavyweight sound system collective.',
                'is_headliner': True,
                'order': 4,
            },
            {
                'name': 'Bonwire Talking Drum Guild',
                'genre': 'Traditional Percussion',
                'stage': 'Heritage Courtyard',
                'day': 'Friday',
                'time_slot': '4:30 PM',
                'bio': 'Master drummers and dancers presenting royal Ashanti rhythms and storytelling.',
                'is_headliner': False,
                'order': 5,
            },
            {
                'name': 'DJ Mensah & Diaspora Collective',
                'genre': 'Afro-House / Amapiano',
                'stage': 'Palm Grove Deck',
                'day': 'Sunday',
                'time_slot': '6:30 PM',
                'bio': 'Sunset vinyl and electronic showcase bridging Accra, London, and Johannesburg.',
                'is_headliner': False,
                'order': 6,
            },
        ]

        for data in artists:
            Artist.objects.update_or_create(name=data['name'], defaults=data)

        gallery_items = [
            {
                'title': 'Golden Hour at Black Star Stage',
                'category': 'performances',
                'year': 2025,
                'photographer': 'Kofi Boateng',
                'caption': 'Thousands gather as the sun dips behind the Independence Arch.',
                'image_path': 'festival/images/hero-festival.jpg',
                'featured': True,
                'order': 1,
            },
            {
                'title': 'Rhythm of the Talking Drums',
                'category': 'performances',
                'year': 2025,
                'photographer': 'Nana Ama',
                'caption': 'Bonwire percussionists opening the Saturday cultural procession.',
                'image_path': 'festival/images/gallery-drummers.jpg',
                'featured': True,
                'order': 2,
            },
            {
                'title': 'The Woven & Sculpted Pavilion',
                'category': 'art',
                'year': 2025,
                'photographer': 'Esi Mensah',
                'caption': 'Contemporary Ghanaian painters and Kente weavers in the sunlit gallery.',
                'image_path': 'festival/images/gallery-art.jpg',
                'featured': True,
                'order': 3,
            },
            {
                'title': 'Smoky Jollof & Kelewele Table',
                'category': 'culinary',
                'year': 2025,
                'photographer': 'Yaw Asante',
                'caption': 'Open-fire regional dishes served in handmade terracotta bowls.',
                'image_path': 'festival/images/gallery-food.jpg',
                'featured': True,
                'order': 4,
            },
            {
                'title': 'Twilight Encore Crowd',
                'category': 'crowd',
                'year': 2024,
                'photographer': 'Kofi Boateng',
                'caption': 'Festival guests singing along during the closing Highlife brass finale.',
                'image_path': 'festival/images/hero-festival.jpg',
                'featured': False,
                'order': 5,
            },
            {
                'title': 'Adinkra & Textile Looms',
                'category': 'art',
                'year': 2024,
                'photographer': 'Esi Mensah',
                'caption': 'Live weaving demonstrations and hand-printed geometric canvases.',
                'image_path': 'festival/images/gallery-art.jpg',
                'featured': False,
                'order': 6,
            },
        ]

        for data in gallery_items:
            GalleryItem.objects.update_or_create(title=data['title'], defaults=data)

        tiers = [
            {
                'name': 'Sunday Early Bird',
                'slug': 'sunday-early-bird',
                'subtitle': 'Sunday Worship Concert — Early Bird Admission',
                'price': Decimal('40.00'),
                'badge': 'Early Bird',
                'description': 'An evening of live gospel music and Christian worship in Regina.',
                'perks_text': 'Sunday Worship Concert admission\nOne unique scannable QR pass per ticket\nAccessible seating available',
                'remaining_qty': 250,
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'Sunday Regular',
                'slug': 'sunday-regular',
                'subtitle': 'Sunday Worship Concert — General Admission',
                'price': Decimal('50.00'),
                'badge': 'Standard',
                'description': 'General admission for the Sunday evening live gospel worship concert.',
                'perks_text': 'Sunday Worship Concert admission\nOne unique scannable QR pass per ticket\nFamily-friendly seating zones',
                'remaining_qty': 400,
                'is_featured': False,
                'order': 2,
            },
            {
                'name': 'Friday & Saturday Registration',
                'slug': 'friday-saturday-free',
                'subtitle': 'Cultural Day & Family Market Day (Free Admission Pending Approval)',
                'price': Decimal('0.00'),
                'badge': 'Community Days',
                'description': 'Experience traditional music, dance, African food vendors, crafts, and family activities.',
                'perks_text': 'Friday Cultural Day & Saturday Family Market Day\nAdvance registration for capacity planning\nKids and family activity zones',
                'remaining_qty': 1000,
                'is_featured': False,
                'order': 3,
            },
        ]

        for data in tiers:
            TicketTier.objects.update_or_create(slug=data['slug'], defaults=data)

        products = [
            {
                'name': 'GhanaFest Ribbon Jersey',
                'slug': 'ghanafest-ribbon-jersey',
                'sku': 'GF-JRS-RIB-01',
                'category': 'jerseys',
                'price': Decimal('65.00'),
                'badge': 'Ribbon Design',
                'description': 'Breathable athletic jersey featuring GhanaFest ribbon stripes and woven crest.',
                'sizes_text': 'S,M,L,XL,2XL',
                'image_path': 'festival/images/shop-kente-tee.jpg',
                'stock': 80,
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'GhanaFest Diagonal Jersey',
                'slug': 'ghanafest-diagonal-jersey',
                'sku': 'GF-JRS-DIA-02',
                'category': 'jerseys',
                'price': Decimal('65.00'),
                'badge': 'Diagonal Design',
                'description': 'Bold diagonal Ghana Gold and Deep Green jersey crafted for festival weekend.',
                'sizes_text': 'S,M,L,XL,2XL',
                'image_path': 'festival/images/shop-diagonal-jersey.jpg',
                'stock': 75,
                'is_featured': True,
                'order': 2,
            },
            {
                'name': 'GhanaFest Embroidered Cap & Wristband Set',
                'slug': 'ghanafest-cap-wristband',
                'sku': 'GF-ACC-CAP-03',
                'category': 'accessories',
                'price': Decimal('28.00'),
                'badge': 'Accessories',
                'description': 'Structured cotton cap paired with a woven GhanaFest Saskatchewan wristband.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-tote.jpg',
                'stock': 120,
                'is_featured': True,
                'order': 3,
            },
            {
                'name': 'GhanaFest Heritage Kitchen Apron',
                'slug': 'ghanafest-heritage-apron',
                'sku': 'GF-SOU-APR-04',
                'category': 'souvenirs',
                'price': Decimal('38.00'),
                'badge': 'Souvenir',
                'description': 'Heavyweight canvas cooking apron with GhanaFest emblem and front utility pockets.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-print.jpg',
                'stock': 60,
                'is_featured': True,
                'order': 4,
            },
        ]

        for data in products:
            Product.objects.update_or_create(slug=data['slug'], defaults=data)

        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                'site_name': 'GhanaFest Saskatchewan',
                'brand_badge': 'GF',
                'brand_short_year': '2027',
                'footer_description': 'GhanaFest Saskatchewan Event Productions Inc. — Three days of Ghanaian culture, African food and music, family activities, and live gospel worship in Regina.',
                'venue_name': 'Regina, Saskatchewan',
                'festival_dates': 'August 2027',
                'doors_open_text': 'Fri–Sun • Full Weekend',
                'contact_email': 'info@ghanafestsask.ca',
                'copyright_text': '© 2027 GhanaFest Saskatchewan Event Productions Inc.',
                'footer_cities': 'Regina • Saskatoon • Saskatchewan • Diaspora',
                'hero_eyebrow': 'August 2027 • Regina, Saskatchewan',
                'hero_title_prefix': 'GhanaFest',
                'hero_title_accent': 'Saskatchewan',
                'hero_title_suffix': '',
                'hero_lead': 'Join us in Regina in August 2027 for three days of Ghanaian culture, African food and music, family activities, and live gospel worship.',
                'hero_primary_cta': 'Explore the Festival',
                'hero_secondary_cta': 'Buy Tickets',
                'ticker_items_text': 'August 2027 Regina SK\nFriday Cultural Day\nSaturday Family & Market Day\nSunday Worship Concert\nExplore Africa Heritage',
                'home_shop_title': 'Shop GhanaFest',
            },
        )

        heritage_profiles = [
            {
                'name': 'Cape Coast Castle',
                'slug': 'cape-coast-castle',
                'country': 'Ghana',
                'summary': 'Overlooking the Atlantic, Cape Coast Castle is a place of remembrance tied to the transatlantic trade in enslaved people.',
                'historical_account': 'Built on Ghana’s central coast and designated a UNESCO World Heritage site, Cape Coast Castle stands as a solemn monument to the resilience of African peoples and the history of the transatlantic slave trade.',
                'image_path': 'festival/images/heritage-cape-coast.jpg',
                'photo_credit': 'UNESCO World Heritage Centre',
                'alt_text': 'Historic whitewashed coastal fort overlooking the Atlantic Ocean at Cape Coast Castle, Ghana.',
                'source_url': 'https://whc.unesco.org/en/list/34/',
                'featured': True,
                'order': 1,
            },
            {
                'name': 'Pyramids of Giza',
                'slug': 'pyramids-of-giza',
                'country': 'Egypt',
                'summary': 'The pyramid fields preserve royal funerary monuments from ancient Egypt.',
                'historical_account': 'Constructed over 4,500 years ago on the Giza Plateau, the Great Pyramids and the Sphinx remain enduring feats of ancient African engineering and royal architecture.',
                'image_path': 'festival/images/hero-festival.jpg',
                'photo_credit': 'UNESCO World Heritage Centre',
                'alt_text': 'Ancient stone pyramids rising above golden desert sands at Giza, Egypt.',
                'source_url': 'https://whc.unesco.org/en/list/86/',
                'featured': True,
                'order': 2,
            },
            {
                'name': 'Lalibela',
                'slug': 'lalibela',
                'country': 'Ethiopia',
                'summary': 'Eleven medieval churches carved out of rock remain a place of pilgrimage and worship.',
                'historical_account': 'Hewn downward from solid volcanic rock in the 12th and 13th centuries, the Rock-Hewn Churches of Lalibela are a living center of Ethiopian Christian pilgrimage and craftsmanship.',
                'image_path': 'festival/images/gallery-drummers.jpg',
                'photo_credit': 'UNESCO World Heritage Centre',
                'alt_text': 'Monolithic rock-hewn church carved into volcanic stone in Lalibela, Ethiopia.',
                'source_url': 'https://whc.unesco.org/en/list/18/',
                'featured': True,
                'order': 3,
            },
            {
                'name': 'Great Zimbabwe',
                'slug': 'great-zimbabwe',
                'country': 'Zimbabwe',
                'summary': 'Dry-stone walls and enclosures mark the remains of a major medieval trading centre associated with Shona history.',
                'historical_account': 'Flourishing between the 11th and 15th centuries, Great Zimbabwe’s mortarless granite walls bear witness to a prosperous Shona kingdom connected to Indian Ocean trade networks.',
                'image_path': 'festival/images/heritage-zimbabwe.jpg',
                'photo_credit': 'UNESCO World Heritage Centre',
                'alt_text': 'Curved dry-stone granite enclosures at Great Zimbabwe National Monument.',
                'source_url': 'https://whc.unesco.org/en/list/364/',
                'featured': True,
                'order': 4,
            },
        ]
        for data in heritage_profiles:
            HeritageSite.objects.update_or_create(slug=data['slug'], defaults=data)

        hero_slides = [
            {
                'eyebrow': 'August 2027 • Regina, Saskatchewan',
                'title_prefix': 'GhanaFest',
                'title_accent': 'Saskatchewan',
                'title_suffix': '',
                'lead': 'Join us in Regina in August 2027 for three days of Ghanaian culture, African food and music, family activities, and live gospel worship.',
                'primary_cta_label': 'Explore the Festival',
                'primary_cta_url': '/festival/',
                'secondary_cta_label': 'Buy Tickets',
                'secondary_cta_url': '/tickets/',
                'image_path': 'festival/images/hero-festival.jpg',
                'is_active': True,
                'order': 1,
            },
            {
                'eyebrow': 'Day 01 • Friday Cultural Day',
                'title_prefix': 'Rhythm,',
                'title_accent': 'Drums',
                'title_suffix': ' & Royal Heritage.',
                'lead': 'Experience traditional Ghanaian drumming, ceremonial dance, and cultural showcases from communities across Saskatchewan.',
                'primary_cta_label': 'View Friday Program',
                'primary_cta_url': '/festival/',
                'secondary_cta_label': 'Plan Your Visit',
                'secondary_cta_url': '/visit/',
                'image_path': 'festival/images/gallery-drummers.jpg',
                'is_active': True,
                'order': 2,
            },
            {
                'eyebrow': 'Day 02 • Saturday Family & Market Day',
                'title_prefix': 'African Food,',
                'title_accent': 'Crafts',
                'title_suffix': ' & Family Fun.',
                'lead': 'Meet local vendors, taste smoky jollof and kelewele, browse handcrafted textiles, and enjoy dedicated kids and family activities.',
                'primary_cta_label': 'Explore Vendors',
                'primary_cta_url': '/get-involved/',
                'secondary_cta_label': 'Shop GhanaFest',
                'secondary_cta_url': '/store/',
                'image_path': 'festival/images/gallery-food.jpg',
                'is_active': True,
                'order': 3,
            },
            {
                'eyebrow': 'Day 03 • Sunday Worship Concert',
                'title_prefix': 'An Evening of',
                'title_accent': 'Gospel Worship',
                'title_suffix': '.',
                'lead': 'Close the weekend together with uplifting live gospel music and Christian worship in Regina. Early Bird passes available at CAD $40.',
                'primary_cta_label': 'Get Sunday Tickets',
                'primary_cta_url': '/tickets/',
                'secondary_cta_label': 'Festival Details',
                'secondary_cta_url': '/festival/',
                'image_path': 'festival/images/gallery-art.jpg',
                'is_active': True,
                'order': 4,
            },
            {
                'eyebrow': 'Heritage & Official Collection',
                'title_prefix': 'Explore Africa &',
                'title_accent': 'Shop Official',
                'title_suffix': ' Merch.',
                'lead': 'Discover iconic African landmarks from Cape Coast Castle to Lalibela, and rep the festival with Ribbon and Diagonal jerseys.',
                'primary_cta_label': 'Explore Africa',
                'primary_cta_url': '/explore-africa/',
                'secondary_cta_label': 'Visit the Store',
                'secondary_cta_url': '/store/',
                'image_path': 'festival/images/shop-kente-tee.jpg',
                'is_active': True,
                'order': 5,
            },
        ]
        for data in hero_slides:
            HeroSlide.objects.update_or_create(order=data['order'], defaults=data)

        policies = [
            {
                'slug': 'privacy',
                'title': 'Privacy Policy',
                'summary': 'How GhanaFest Saskatchewan Event Productions Inc. collects, uses, and protects your contact and order details.',
                'body': 'We collect only the information needed to issue festival passes, fulfil store orders, and respond to your enquiries. Payment card details are processed directly by Stripe and never stored on our servers. Analytics never include personal order details.',
                'order': 1,
            },
            {
                'slug': 'terms',
                'title': 'Website Terms',
                'summary': 'Terms of use for the GhanaFest Saskatchewan 2027 website and online services.',
                'body': 'All festival schedules, performers, and merchandise availability are subject to official updates by GhanaFest Saskatchewan Event Productions Inc. Unauthorized resale of passes is prohibited.',
                'order': 2,
            },
            {
                'slug': 'ticket-policy',
                'title': 'Ticket Policy',
                'summary': 'Admission rules, QR pass scanning, transfers, and refund guidelines.',
                'body': 'Each paid ticket generates one unique scannable QR code valid for a single entry scan. Refunded or cancelled passes are automatically deactivated at the gate. Contact tickets@ghanafestsask.ca for transfer or accessibility assistance.',
                'order': 3,
            },
            {
                'slug': 'shipping-returns',
                'title': 'Shipping & Returns',
                'summary': 'Canadian shipping rates, Regina Festival Pickup, and merchandise exchanges.',
                'body': 'Store orders ship across Canada via tracked delivery (free over CAD $100) or can be collected free at the Regina Festival Merch Pavilion. Unworn items may be exchanged within 14 days by contacting store@ghanafestsask.ca.',
                'order': 4,
            },
            {
                'slug': 'accessibility',
                'title': 'Accessibility & Family Info',
                'summary': 'Step-free access, assisted seating, and family amenities at GhanaFest Saskatchewan.',
                'body': 'GhanaFest provides step-free venue pathways, accessible washrooms, designated concert viewing areas, and shaded family zones. Reach out ahead of the festival if your party requires specific accommodations.',
                'order': 5,
            },
        ]
        for data in policies:
            PolicyPage.objects.update_or_create(slug=data['slug'], defaults=data)

        content_group, _ = Group.objects.get_or_create(name='Content Editors')
        content_models = [
            'sitesettings', 'heroslide', 'artist', 'heritagesite', 'galleryitem',
            'festivalstage', 'schedulehighlight', 'culturalpillar', 'culinaryitem',
            'workshop', 'testimonial', 'partner', 'faqitem', 'policypage',
        ]
        content_perms = Permission.objects.filter(content_type__app_label='festival', content_type__model__in=content_models)
        content_group.permissions.set(content_perms)

        staff_group, _ = Group.objects.get_or_create(name='Fulfilment & Gate Staff')
        staff_models = ['ticketorder', 'ticketpass', 'shoporder', 'shoporderitem', 'product', 'visainvitationrequest']
        staff_perms = Permission.objects.filter(content_type__app_label='festival', content_type__model__in=staff_models)
        staff_group.permissions.set(staff_perms)

        pillars = [
            {
                'number_label': '01.',
                'title': 'Sound & Highlife',
                'description': 'Live brass bands, talking drums, Afrobeats, and late-night electronic sets.',
                'order': 1,
            },
            {
                'number_label': '02.',
                'title': 'Textile & Craft',
                'description': 'Hands-on Adinkra stamping, beadwork, and contemporary sculpture pavilions.',
                'order': 2,
            },
            {
                'number_label': '03.',
                'title': 'Culinary Courtyard',
                'description': 'Smoky jollof, waakye, kelewele, palm wine tastings, and chef pop-ups.',
                'order': 3,
            },
            {
                'number_label': '04.',
                'title': 'Diaspora Forum',
                'description': 'Daytime panels on music, design, and creative tech across Africa.',
                'order': 4,
            },
        ]
        for data in pillars:
            CulturalPillar.objects.update_or_create(title=data['title'], defaults=data)

        faqs = [
            {
                'question': 'Where is GhanaFest 2026 hosted?',
                'answer': 'All stages, art pavilions, and food markets take place at Black Star Square (Independence Square), Osu, Accra, from December 18 to December 20, 2026.',
                'is_expanded': True,
                'order': 1,
            },
            {
                'question': 'How do I receive my festival pass?',
                'answer': 'Immediately after completing your booking on the Tickets page, you receive a unique digital pass code (GF-TIX-...) that can be presented at the gate.',
                'is_expanded': False,
                'order': 2,
            },
            {
                'question': 'Can I pick up official shop merchandise at the festival?',
                'answer': 'Yes! You can order online for Accra or international delivery, or present your GF-SHOP-... order code at the Merch Pavilion inside the venue.',
                'is_expanded': False,
                'order': 3,
            },
        ]
        for data in faqs:
            FAQItem.objects.update_or_create(question=data['question'], defaults=data)

        stages = [
            {
                'name': 'Black Star Main Stage',
                'vibe_tag': 'Headliners & Brass',
                'capacity': '12,000 Capacity',
                'description': 'Open-air amphitheater beneath the Independence Arch with full live-band production.',
                'order': 1,
            },
            {
                'name': 'Independence Pavilion',
                'vibe_tag': 'Funk & Alté',
                'capacity': '3,500 Capacity',
                'description': 'Intimate twilight stage spotlighting Simigwa funk, alté vocals, and horn sections.',
                'order': 2,
            },
            {
                'name': 'Heritage Courtyard',
                'vibe_tag': 'Drums & Dance',
                'capacity': '2,000 Capacity',
                'description': 'Traditional talking drum guilds, ceremonial dance, and acoustic storytelling.',
                'order': 3,
            },
            {
                'name': 'Palm Grove Deck',
                'vibe_tag': 'Vinyl & Electronic',
                'capacity': '1,800 Capacity',
                'description': 'Shaded coastal sound-system deck for Afro-house, Amapiano, and sunset DJ sets.',
                'order': 4,
            },
        ]
        for data in stages:
            FestivalStage.objects.update_or_create(name=data['name'], defaults=data)

        schedule_days = [
            {
                'day_label': 'Day 01 • Friday',
                'date_label': 'Dec 18',
                'headline': 'Highlife Homecoming',
                'highlights_text': 'Bonwire Talking Drum Opening\nKente Loom & Adinkra Market\nKojo Antwi & The Gold Brass',
                'order': 1,
            },
            {
                'day_label': 'Day 02 • Saturday',
                'date_label': 'Dec 19',
                'headline': 'Art, Spice & Alté Night',
                'highlights_text': 'Diaspora Creative Forum\nSmoky Jollof Tasting Courtyard\nAmaarae & Palm Ensemble',
                'order': 2,
            },
            {
                'day_label': 'Day 03 • Sunday',
                'date_label': 'Dec 20',
                'headline': 'Black Star Grand Finale',
                'highlights_text': 'Youth Brass Showcase\nDJ Mensah Sunset Vinyl Deck\nShatta & Accra Sound System',
                'order': 3,
            },
        ]
        for data in schedule_days:
            ScheduleHighlight.objects.update_or_create(day_label=data['day_label'], defaults=data)

        culinary_items = [
            {
                'name': 'Firewood Party Jollof',
                'origin': 'Accra Kitchens',
                'description': 'Slow-smoked jasmine rice with charred tomato-pepper stew and roasted guinea fowl.',
                'order': 1,
            },
            {
                'name': 'Spiced Kelewele & Suya',
                'origin': 'Kumasi & Tamale',
                'description': 'Ginger-clove fried plantains paired with peanut-crusted beef skewers.',
                'order': 2,
            },
            {
                'name': 'Chilled Palm Wine Bar',
                'origin': 'Eastern Region',
                'description': 'Freshly tapped sweet palm wine served in calabash cups with hibiscus infusions.',
                'order': 3,
            },
            {
                'name': 'Heritage Waakye Table',
                'origin': 'Osu Collective',
                'description': 'Sorghum-leaf rice and black-eyed peas with shito, gari, and avocado.',
                'order': 4,
            },
        ]
        for data in culinary_items:
            CulinaryItem.objects.update_or_create(name=data['name'], defaults=data)

        workshops = [
            {
                'title': 'Bonwire Kente Weaving',
                'host': 'Master Weaver Kwaku Boateng',
                'schedule': 'Fri & Sat • 2:00 PM',
                'description': 'Learn double-weave silk patterns and the proverbs behind royal strip designs.',
                'order': 1,
            },
            {
                'title': 'Adinkra Block Printing',
                'host': 'Ntonso Craft Guild',
                'schedule': 'Daily • 3:30 PM',
                'description': 'Carve calabash stamps and print your own symbolic cotton bandana to take home.',
                'order': 2,
            },
            {
                'title': 'Highlife Guitar & Horn Clinic',
                'host': 'Accra Brass Collective',
                'schedule': 'Sat • 4:00 PM',
                'description': 'Interactive breakdown of classic palm-wine guitar picking and brass arrangements.',
                'order': 3,
            },
            {
                'title': 'Diaspora Design & Tech',
                'host': 'Osu Creative Lab',
                'schedule': 'Sun • 1:30 PM',
                'description': 'Panel on building independent music, fashion, and digital studios in West Africa.',
                'order': 4,
            },
        ]
        for data in workshops:
            Workshop.objects.update_or_create(title=data['title'], defaults=data)

        testimonials = [
            {
                'quote': 'Standing at Black Star Square watching a 10-piece Highlife brass band at sunset was the highlight of my year in Accra.',
                'author_name': 'Efua Sutherland-Mensah',
                'author_role': 'London Diaspora Guest',
                'order': 1,
            },
            {
                'quote': 'The Art Pavilion and Kente weavers gave our studio a global stage. We sold out every hand-printed piece by Sunday.',
                'author_name': 'Yaw Darko',
                'author_role': 'Textile Artist, Kumasi',
                'order': 2,
            },
            {
                'quote': 'Between the smoky jollof courtyard and the Palm Grove vinyl sets, GhanaFest feels like a true family reunion.',
                'author_name': 'Nii Armah',
                'author_role': 'Music Curator, Accra',
                'order': 3,
            },
        ]
        for data in testimonials:
            Testimonial.objects.update_or_create(author_name=data['author_name'], defaults=data)

        partners = [
            {'name': 'Accra Arts Council', 'category': 'Cultural Patron', 'order': 1},
            {'name': 'Bonwire Weavers Guild', 'category': 'Craft Partner', 'order': 2},
            {'name': 'Gold Coast Sound', 'category': 'Audio Production', 'order': 3},
            {'name': 'Osu Culinary Collective', 'category': 'Food & Beverage', 'order': 4},
        ]
        for data in partners:
            Partner.objects.update_or_create(name=data['name'], defaults=data)

        self.stdout.write(self.style.SUCCESS('Successfully seeded GhanaFest 2026 data.'))
