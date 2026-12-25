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
    SponsorshipTier,
    Testimonial,
    TicketTier,
    VisitGuideCard,
    Workshop,
)


class Command(BaseCommand):
    help = 'Seed verified GhanaFest Saskatchewan 2027 (August 20-22, 2027) data.'

    def handle(self, *args, **options):
        # Remove unconfirmed artists, testimonials, and partners before public promotion
        Artist.objects.all().delete()
        Testimonial.objects.all().delete()
        Partner.objects.all().delete()

        gallery_items = [
            {
                'title': 'GhanaFest Cultural Stage',
                'category': 'performances',
                'year': 2027,
                'photographer': 'GhanaFest Saskatchewan',
                'caption': 'Celebrating Ghanaian music, dance, and community gathering.',
                'image_path': 'festival/images/hero-festival.jpg',
                'featured': True,
                'order': 1,
            },
            {
                'title': 'Rhythm of the Talking Drums',
                'category': 'performances',
                'year': 2027,
                'photographer': 'GhanaFest Saskatchewan',
                'caption': 'Traditional drumming and cultural performances.',
                'image_path': 'festival/images/gallery-drummers.jpg',
                'featured': True,
                'order': 2,
            },
            {
                'title': 'Art, Craft & Textile Showcase',
                'category': 'art',
                'year': 2027,
                'photographer': 'GhanaFest Saskatchewan',
                'caption': 'Handwoven textiles, crafts, and contemporary African art.',
                'image_path': 'festival/images/gallery-art.jpg',
                'featured': True,
                'order': 3,
            },
            {
                'title': 'African Culinary Flavours',
                'category': 'culinary',
                'year': 2027,
                'photographer': 'GhanaFest Saskatchewan',
                'caption': 'Traditional jollof, kelewele, and suya dishes shared at Family & Market Day.',
                'image_path': 'festival/images/gallery-food.jpg',
                'featured': True,
                'order': 4,
            },
        ]
        GalleryItem.objects.all().delete()
        for data in gallery_items:
            GalleryItem.objects.create(**data)

        tiers = [
            {
                'name': 'Sunday Early Bird',
                'slug': 'sunday-early-bird',
                'subtitle': 'Sunday Worship Concert — August 22, 2027 (Early Bird)',
                'price': Decimal('40.00'),
                'badge': 'Early Bird',
                'description': 'Join us on Sunday, August 22, 2027 for an evening of live gospel music and Christian worship in Regina.',
                'perks_text': 'Sunday Worship Concert admission\nOne unique scannable QR pass per ticket\nAccessible seating available',
                'remaining_qty': 250,
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'Sunday Regular',
                'slug': 'sunday-regular',
                'subtitle': 'Sunday Worship Concert — August 22, 2027 (General Admission)',
                'price': Decimal('50.00'),
                'badge': 'Standard',
                'description': 'General admission for the Sunday evening live gospel worship concert on August 22, 2027.',
                'perks_text': 'Sunday Worship Concert admission\nOne unique scannable QR pass per ticket\nFamily-friendly seating zones',
                'remaining_qty': 400,
                'is_featured': False,
                'order': 2,
            },
            {
                'name': 'Friday & Saturday Registration',
                'slug': 'friday-saturday-free',
                'subtitle': 'August 20–21, 2027 — Cultural Day & Family Market Day',
                'price': Decimal('0.00'),
                'badge': 'Community Days',
                'description': 'Experience traditional music, dance, African food vendors, crafts, and family activities (free admission under final confirmation).',
                'perks_text': 'Friday Cultural Day & Saturday Family Market Day\nAdvance registration for capacity planning\nKids and family activity zones',
                'remaining_qty': 1000,
                'is_featured': False,
                'order': 3,
            },
        ]
        TicketTier.objects.exclude(slug__in=['sunday-early-bird', 'sunday-regular', 'friday-saturday-free']).update(is_active=False)
        for data in tiers:
            data['is_active'] = True
            TicketTier.objects.update_or_create(slug=data['slug'], defaults=data)

        products = [
            {
                'name': 'GhanaFest Ribbon Jersey',
                'slug': 'ghanafest-ribbon-jersey',
                'sku': 'GF-JRS-RIB-01',
                'category': 'jerseys',
                'price': Decimal('65.00'),
                'badge': 'Jerseys',
                'description': 'Breathable athletic jersey featuring GhanaFest ribbon stripes and woven crest.',
                'sizes_text': 'S,M,L,XL,2XL',
                'image_path': 'festival/images/shop-kente-tee.jpg',
                'stock': 80,
                'stock_status': 'pre_order',
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'GhanaFest Diagonal Jersey',
                'slug': 'ghanafest-diagonal-jersey',
                'sku': 'GF-JRS-DIA-02',
                'category': 'jerseys',
                'price': Decimal('65.00'),
                'badge': 'Jerseys',
                'description': 'Bold diagonal Ghana Gold and Deep Green jersey crafted for festival weekend.',
                'sizes_text': 'S,M,L,XL,2XL',
                'image_path': 'festival/images/shop-diagonal-jersey.jpg',
                'stock': 75,
                'stock_status': 'pre_order',
                'is_featured': True,
                'order': 2,
            },
            {
                'name': 'GhanaFest Embroidered Cap',
                'slug': 'ghanafest-cap-wristband',
                'sku': 'GF-ACC-CAP-03',
                'category': 'accessories',
                'price': Decimal('25.00'),
                'badge': 'Accessories',
                'description': 'Structured cotton cap embroidered with the GhanaFest Saskatchewan emblem.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-tote.jpg',
                'stock': 100,
                'stock_status': 'pre_order',
                'is_featured': True,
                'order': 3,
            },
            {
                'name': 'GhanaFest Woven Wristband Pack',
                'slug': 'ghanafest-wristband-pack',
                'sku': 'GF-ACC-WRB-04',
                'category': 'accessories',
                'price': Decimal('12.00'),
                'badge': 'Accessories',
                'description': 'Set of two woven GhanaFest Saskatchewan wristbands in Deep Green and Ghana Gold.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-vinyl.jpg',
                'stock': 150,
                'stock_status': 'pre_order',
                'is_featured': False,
                'order': 4,
            },
            {
                'name': 'Ghana & GhanaFest Commemorative Flag',
                'slug': 'ghanafest-flag',
                'sku': 'GF-ACC-FLG-05',
                'category': 'accessories',
                'price': Decimal('22.00'),
                'badge': 'Accessories',
                'description': 'Lightweight weather-resistant festival flag for cultural parades and celebrations.',
                'sizes_text': '3x5 ft',
                'image_path': 'festival/images/heritage-cape-coast.jpg',
                'stock': 60,
                'stock_status': 'coming_soon',
                'is_featured': False,
                'order': 5,
            },
            {
                'name': 'Adinkra Heritage Canvas Tote',
                'slug': 'adinkra-canvas-tote',
                'sku': 'GF-ACC-TOT-06',
                'category': 'accessories',
                'price': Decimal('32.00'),
                'badge': 'Accessories',
                'description': 'Heavyweight unbleached cotton canvas tote for market day and everyday use.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-tote.jpg',
                'stock': 90,
                'stock_status': 'pre_order',
                'is_featured': False,
                'order': 6,
            },
            {
                'name': 'GhanaFest Heritage Kitchen Apron',
                'slug': 'ghanafest-heritage-apron',
                'sku': 'GF-SOU-APR-07',
                'category': 'souvenirs',
                'price': Decimal('38.00'),
                'badge': 'Souvenirs',
                'description': 'Heavyweight canvas cooking apron with GhanaFest emblem and front utility pockets.',
                'sizes_text': 'One Size',
                'image_path': 'festival/images/shop-print.jpg',
                'stock': 60,
                'stock_status': 'pre_order',
                'is_featured': True,
                'order': 7,
            },
            {
                'name': 'GhanaFest 2027 Commemorative Mug & Pin Set',
                'slug': 'ghanafest-mug-pin-set',
                'sku': 'GF-SOU-MUG-08',
                'category': 'souvenirs',
                'price': Decimal('24.00'),
                'badge': 'Souvenirs',
                'description': 'Limited-edition 2027 ceramic mug and enamel lapel pin celebrating Regina 2027.',
                'sizes_text': 'Standard',
                'image_path': 'festival/images/shop-print.jpg',
                'stock': 50,
                'stock_status': 'coming_soon',
                'is_featured': False,
                'order': 8,
            },
        ]
        Product.objects.exclude(slug__in=[p['slug'] for p in products]).update(is_active=False)
        for data in products:
            data['is_active'] = True
            Product.objects.update_or_create(slug=data['slug'], defaults=data)

        SiteSettings.objects.update_or_create(
            pk=1,
            defaults={
                'site_name': 'GhanaFest Saskatchewan',
                'brand_badge': 'GF',
                'brand_short_year': '',
                'footer_description': 'GhanaFest Saskatchewan Event Productions Inc. — Three days of Ghanaian culture, African food and music, family activities, and live gospel worship in Regina, Saskatchewan.',
                'venue_name': 'Regina, Saskatchewan, Canada',
                'festival_dates': 'August 20–22, 2027',
                'doors_open_text': 'Fri–Sun • Three-Day Programme',
                'contact_email': 'info@ghanafestsask.ca',
                'copyright_text': '© 2027 GhanaFest Saskatchewan Event Productions Inc.',
                'footer_cities': 'Regina • Saskatoon • Saskatchewan • Diaspora',
                'hero_eyebrow': 'August 20–22, 2027 • Regina, Saskatchewan',
                'hero_title_prefix': 'GhanaFest',
                'hero_title_accent': 'Saskatchewan',
                'hero_title_suffix': '',
                'hero_lead': 'Join us in Regina on August 20–22, 2027 for three days of Ghanaian culture, African food and music, family activities, and live gospel worship.',
                'hero_primary_cta': 'Explore the Festival',
                'hero_secondary_cta': 'Buy Tickets',
                'stat_1_value': 'Aug 20–22',
                'stat_1_label': '2027 Festival Dates',
                'stat_2_value': '3 Days',
                'stat_2_label': 'Culture, Market & Worship',
                'stat_3_value': 'Regina, SK',
                'stat_3_label': 'Host City, Canada',
                'ticker_items_text': 'August 20–22, 2027 • Regina, SK\nFriday Cultural Day\nSaturday Family & Market Day\nSunday Worship Concert\nExplore Africa Heritage',
                'home_lineup_eyebrow': '2027 Programme',
                'home_lineup_title': 'Performers & Announcements',
                'home_gallery_eyebrow': 'Visual Archive',
                'home_gallery_title': 'Cultural Highlights',
                'home_tickets_eyebrow': 'Festival Passes',
                'home_tickets_title': 'Choose Your Experience',
                'home_shop_eyebrow': 'Official Merch',
                'home_shop_title': 'Shop GhanaFest',
                'home_about_eyebrow': 'Heritage & Vision',
                'home_about_title': 'Three Days Where Ghana Meets Saskatchewan',
                'home_about_body': 'GhanaFest Saskatchewan brings people together in Regina through Ghanaian culture, African heritage, food, music, family activities, and live gospel worship.',
                'home_stages_eyebrow': 'Festival Grounds',
                'home_stages_title': 'Planned Festival Zones',
                'home_schedule_eyebrow': 'Three-Day Programme',
                'home_schedule_title': 'Three Days of GhanaFest',
                'home_culinary_eyebrow': 'Culinary Courtyard',
                'home_culinary_title': 'African Food & Market Flavours',
                'home_culinary_body': 'Meet local food vendors on Saturday Family & Market Day and enjoy authentic Ghanaian and African dishes, pastries, and refreshing drinks.',
                'home_workshops_eyebrow': 'Community & Culture',
                'home_workshops_title': 'Planned Activities & Engagement',
                'home_impact_eyebrow': '2027 Overview',
                'home_impact_title': 'Festival at a Glance',
                'impact_1_value': 'Aug 20–22',
                'impact_1_label': '2027 Dates in Regina',
                'impact_2_value': '3 Days',
                'impact_2_label': 'Culture, Market & Worship',
                'impact_3_value': '4 Sites',
                'impact_3_label': 'Explore Africa Profiles',
                'impact_4_value': 'CAD $40+',
                'impact_4_label': 'Sunday Worship Concert',
                'home_newsletter_title': 'Get Ticket & Programme Updates',
                'home_newsletter_subtitle': 'Join our mailing list for 2027 schedule announcements, Regina visitor updates, and ticket alerts.',
                'home_final_cta_eyebrow': 'August 20–22, 2027 • Regina, SK',
                'home_final_cta_title': 'Celebrate GhanaFest Saskatchewan 2027.',
                'home_final_cta_subtitle': 'Join us in Regina for three days of Ghanaian culture, family market activities, and live gospel worship.',
                'about_banner_eyebrow': 'Our Story & Company Profile',
                'about_banner_title': 'GhanaFest Saskatchewan Event Productions Inc.',
                'about_banner_subtitle': 'GhanaFest Saskatchewan brings people together through Ghanaian culture, African heritage and community celebration in Regina, Saskatchewan.',
                'about_story_eyebrow': 'Company Profile & Mission',
                'about_story_title': 'Connecting Communities in Saskatchewan',
                'about_story_body': 'Our festival in Regina creates space for families, artists, African community associations, local businesses, and churches to connect through culture, food, music, and worship.',
                'about_lineup_eyebrow': '2027 Programme',
                'about_lineup_title': 'Performer Announcements',
                'about_lineup_subtitle': 'Confirmed artists and stage times for August 20–22, 2027 will be published here once approved.',
                'tickets_banner_eyebrow': 'August 20–22, 2027 • Regina, SK',
            },
        )

        pillars = [
            {
                'number_label': '01.',
                'title': 'Ghanaian Culture',
                'description': 'Traditional music, drumming, dance, and cultural heritage showcases.',
                'order': 1,
            },
            {
                'number_label': '02.',
                'title': 'Family & Market Day',
                'description': 'Local African food vendors, craft booths, and activities for children and families.',
                'order': 2,
            },
            {
                'number_label': '03.',
                'title': 'Live Gospel Worship',
                'description': 'An uplifting Sunday evening of live gospel music and Christian worship.',
                'order': 3,
            },
            {
                'number_label': '04.',
                'title': 'Explore Africa',
                'description': 'Educational heritage profiles highlighting historic places across the African continent.',
                'order': 4,
            },
        ]
        CulturalPillar.objects.all().delete()
        for data in pillars:
            CulturalPillar.objects.create(**data)

        faqs = [
            {
                'question': 'When and where is GhanaFest Saskatchewan 2027 hosted?',
                'answer': 'GhanaFest Saskatchewan 2027 takes place August 20–22, 2027 in Regina, Saskatchewan, Canada. Exact venue address and door times will be published once confirmed.',
                'is_expanded': True,
                'order': 1,
            },
            {
                'question': 'What is the planned three-day programme?',
                'answer': 'Friday (Aug 20) is Cultural Day, Saturday (Aug 21) is Family & Market Day, and Sunday (Aug 22) is the evening Worship Concert.',
                'is_expanded': False,
                'order': 2,
            },
            {
                'question': 'How do I receive my festival tickets and QR pass?',
                'answer': 'After completing checkout on the Tickets page, you receive a confirmation receipt and one unique scannable QR pass code (GF-PASS-...) per ticket.',
                'is_expanded': False,
                'order': 3,
            },
            {
                'question': 'Can international guests request a visa invitation letter?',
                'answer': 'Yes. International attendees can register on the Visa Invitation page (CAD $50 administrative fee or the $1,000 Hospitality Package). Invitation letters do not guarantee visa approval by IRCC.',
                'is_expanded': False,
                'order': 4,
            },
        ]
        FAQItem.objects.all().delete()
        for data in faqs:
            FAQItem.objects.create(**data)

        stages = [
            {
                'name': 'Main Cultural & Concert Stage',
                'vibe_tag': 'Culture & Worship',
                'capacity': 'Regina, SK',
                'description': 'Home to Friday Cultural Day performances and the Sunday evening Worship Concert.',
                'order': 1,
            },
            {
                'name': 'African Food & Market Village',
                'vibe_tag': 'Vendors & Cuisine',
                'capacity': 'Saturday Market',
                'description': 'Local food vendors, handcrafted textiles, and community association booths.',
                'order': 2,
            },
            {
                'name': 'Family & Youth Activity Zone',
                'vibe_tag': 'Kids & Families',
                'capacity': 'All Ages',
                'description': 'Games, storytelling, and welcoming shaded spaces for children and families.',
                'order': 3,
            },
            {
                'name': 'Merch & Guest Services Pavilion',
                'vibe_tag': 'Pickup & Check-In',
                'capacity': 'Support Hub',
                'description': 'Regina store order pickup, QR pass help, and guest welcome desk.',
                'order': 4,
            },
        ]
        FestivalStage.objects.all().delete()
        for data in stages:
            FestivalStage.objects.create(**data)

        schedule_days = [
            {
                'day_label': 'Friday • Aug 20, 2027',
                'date_label': 'Cultural Day',
                'headline': 'Cultural Day',
                'highlights_text': 'Experience traditional music, dance and performances\nRepresenting Ghanaian and other African communities\nOpening cultural welcome in Regina',
                'order': 1,
            },
            {
                'day_label': 'Saturday • Aug 21, 2027',
                'date_label': 'Family & Market Day',
                'headline': 'Family & Market Day',
                'highlights_text': 'Meet local vendors and try African food\nBrowse crafts and African community booths\nEnjoy activities for children and families',
                'order': 2,
            },
            {
                'day_label': 'Sunday • Aug 22, 2027',
                'date_label': 'Worship Concert',
                'headline': 'Worship Concert',
                'highlights_text': 'Join us for an evening of live gospel music\nCommunity Christian worship gathering\nEarly Bird CAD $40 • Regular CAD $50',
                'order': 3,
            },
        ]
        ScheduleHighlight.objects.all().delete()
        for data in schedule_days:
            ScheduleHighlight.objects.create(**data)

        culinary_items = [
            {
                'name': 'Jollof Rice & Grilled Plates',
                'origin': 'Ghanaian & West African',
                'description': 'Classic spiced tomato jollof served by local Saskatchewan food vendors.',
                'order': 1,
            },
            {
                'name': 'Kelewele & Plantain Snacks',
                'origin': 'Market Favourite',
                'description': 'Ginger-spiced fried sweet plantains and savoury festival bites.',
                'order': 2,
            },
            {
                'name': 'Waakye & Suya Skewers',
                'origin': 'Community Kitchens',
                'description': 'Traditional rice-and-beans plates and seasoned grilled skewers.',
                'order': 3,
            },
            {
                'name': 'Sobolo & Ginger Drinks',
                'origin': 'Refreshments',
                'description': 'Chilled hibiscus (sobolo) and spiced ginger beverages for summer weather.',
                'order': 4,
            },
        ]
        CulinaryItem.objects.all().delete()
        for data in culinary_items:
            CulinaryItem.objects.create(**data)

        workshops = [
            {
                'title': 'African Community Association Showcases',
                'host': 'Participating Associations',
                'schedule': 'Fri & Sat • Aug 20–21',
                'description': 'Cultural presentations, flag ceremonies, and community showcases.',
                'order': 1,
            },
            {
                'title': 'Children & Family Craft Corner',
                'host': 'Family Zone Team',
                'schedule': 'Saturday • Aug 21',
                'description': 'Hands-on kids’ cultural crafts, games, and family activities.',
                'order': 2,
            },
            {
                'title': 'Explore Africa Heritage Exhibit',
                'host': 'Education & Culture Team',
                'schedule': 'All Weekend',
                'description': 'Illustrated profiles of Cape Coast Castle, Giza, Lalibela, and Great Zimbabwe.',
                'order': 3,
            },
            {
                'title': 'Sunday Gospel Worship Gathering',
                'host': 'Worship Concert Team',
                'schedule': 'Sunday • Aug 22',
                'description': 'An evening of live gospel music and Christian worship in Regina.',
                'order': 4,
            },
        ]
        Workshop.objects.all().delete()
        for data in workshops:
            Workshop.objects.create(**data)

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
                'eyebrow': 'August 20–22, 2027 • Regina, Saskatchewan',
                'title_prefix': 'GhanaFest',
                'title_accent': 'Saskatchewan',
                'title_suffix': '',
                'lead': 'Join us in Regina on August 20–22, 2027 for three days of Ghanaian culture, African food and music, family activities, and live gospel worship.',
                'primary_cta_label': 'Explore the Festival',
                'primary_cta_url': '/festival/',
                'secondary_cta_label': 'Buy Tickets',
                'secondary_cta_url': '/tickets/',
                'image_path': 'festival/images/hero-festival.jpg',
                'is_active': True,
                'order': 1,
            },
            {
                'eyebrow': 'Friday • August 20, 2027',
                'title_prefix': 'Cultural',
                'title_accent': 'Day',
                'title_suffix': ' in Regina.',
                'lead': 'Experience traditional music, dance and performances from Ghanaian and other African communities.',
                'primary_cta_label': 'View 3-Day Programme',
                'primary_cta_url': '/festival/',
                'secondary_cta_label': 'Plan Your Visit',
                'secondary_cta_url': '/visit/',
                'image_path': 'festival/images/gallery-drummers.jpg',
                'is_active': True,
                'order': 2,
            },
            {
                'eyebrow': 'Saturday • August 21, 2027',
                'title_prefix': 'Family &',
                'title_accent': 'Market',
                'title_suffix': ' Day.',
                'lead': 'Meet local vendors, try African food, browse crafts and enjoy activities for children and families.',
                'primary_cta_label': 'Get Involved',
                'primary_cta_url': '/get-involved/',
                'secondary_cta_label': 'Shop GhanaFest',
                'secondary_cta_url': '/store/',
                'image_path': 'festival/images/gallery-food.jpg',
                'is_active': True,
                'order': 3,
            },
            {
                'eyebrow': 'Sunday • August 22, 2027',
                'title_prefix': 'Live Gospel',
                'title_accent': 'Worship Concert',
                'title_suffix': '.',
                'lead': 'Join us for an evening of live gospel music and Christian worship. Early Bird passes available at CAD $40.',
                'primary_cta_label': 'Buy Sunday Tickets',
                'primary_cta_url': '/tickets/',
                'secondary_cta_label': 'Festival Details',
                'secondary_cta_url': '/festival/',
                'image_path': 'festival/images/gallery-art.jpg',
                'is_active': True,
                'order': 4,
            },
            {
                'eyebrow': 'Join Us in Canada 🇨🇦',
                'title_prefix': 'Visa Invitation &',
                'title_accent': 'Hospitality',
                'title_suffix': ' Package.',
                'lead': 'Travelling from outside Canada? Request an official event invitation letter or book the $1,000 all-inclusive Hospitality Package.',
                'primary_cta_label': 'Request Invitation',
                'primary_cta_url': '/visa-invitation/',
                'secondary_cta_label': 'Explore Africa',
                'secondary_cta_url': '/explore-africa/',
                'image_path': 'festival/images/heritage-cape-coast.jpg',
                'is_active': True,
                'order': 5,
            },
        ]
        for data in hero_slides:
            HeroSlide.objects.update_or_create(order=data['order'], defaults=data)

        sponsorship_tiers = [
            {
                'name': 'Title Cultural Patron',
                'slug': 'title-cultural-patron',
                'contribution_cad': Decimal('5000.00'),
                'badge': 'Premier Partner',
                'summary': 'Lead recognition across all three days of GhanaFest Saskatchewan 2027 (August 20–22, 2027).',
                'benefits_text': 'Premier logo placement on main stage & digital channels\n10 VIP Worship Concert passes\nDedicated exhibition booth on Saturday Family & Market Day\nStage recognition during Cultural Day and Worship Concert',
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'Gold Stage & Worship Sponsor',
                'slug': 'gold-stage-sponsor',
                'contribution_cad': Decimal('2500.00'),
                'badge': 'High Visibility',
                'summary': 'Support Cultural Day or the Sunday Worship Concert with prominent brand recognition.',
                'benefits_text': 'Logo recognition on stage banners and programme\n6 VIP Worship Concert passes\nVendor/information booth on Saturday Market Day',
                'is_featured': False,
                'order': 2,
            },
            {
                'name': 'Family & Market Zone Sponsor',
                'slug': 'family-market-sponsor',
                'contribution_cad': Decimal('1000.00'),
                'badge': 'Family Focus',
                'summary': 'Champion children’s activities, family games, and local vendor showcases.',
                'benefits_text': 'Signage at Family & Market Zone\n4 Worship Concert passes\nWebsite and social media recognition',
                'is_featured': False,
                'order': 3,
            },
            {
                'name': 'Community Supporter',
                'slug': 'community-supporter',
                'contribution_cad': Decimal('500.00'),
                'badge': 'Community',
                'summary': 'Support African cultural programming and community accessibility in Regina.',
                'benefits_text': 'Recognition on the Sponsorship page\n2 Worship Concert passes',
                'is_featured': False,
                'order': 4,
            },
        ]
        for data in sponsorship_tiers:
            SponsorshipTier.objects.update_or_create(slug=data['slug'], defaults=data)

        visit_cards = [
            {
                'badge': 'Directions & Parking',
                'badge_style': 'default',
                'title': 'Venue Access & Parking',
                'description': 'Marked festival parking lots, volunteer-guided drop-off lanes, and bike racks are located steps from the main gate.',
                'order': 1,
            },
            {
                'badge': 'Public Transit',
                'badge_style': 'default',
                'title': 'Regina Transit',
                'description': 'Frequent Regina Transit routes serve the festival corridor Friday through Sunday, with evening service after the Worship Concert.',
                'order': 2,
            },
            {
                'badge': 'Accessibility',
                'badge_style': 'emerald',
                'title': 'Step-Free & Assisted Seating',
                'description': 'Paved pathways, accessible washrooms, and reserved stage-side seating are available. Contact us ahead for specific accommodations.',
                'order': 3,
            },
            {
                'badge': 'Families',
                'badge_style': 'terracotta',
                'title': 'Family & Kids Zones',
                'description': 'Saturday Family & Market Day features supervised youth craft tables, storytelling, and shaded family picnic areas.',
                'order': 4,
            },
            {
                'badge': 'Accommodation',
                'badge_style': 'default',
                'title': 'Partner Hotels in Regina',
                'description': 'Out-of-town guests from Saskatoon, Winnipeg, Calgary, and beyond can access weekend group blocks in downtown Regina.',
                'order': 5,
            },
            {
                'badge': 'Gate Check-In',
                'badge_style': 'emerald',
                'title': 'QR Pass Entry',
                'description': 'Bring your digital or printed QR pass code. Each ticket scans once at the gate, with backup manual lookup on site.',
                'order': 6,
            },
        ]
        VisitGuideCard.objects.all().delete()
        for data in visit_cards:
            VisitGuideCard.objects.create(**data)

        policies = [
            {
                'slug': 'privacy',
                'title': 'Privacy Policy',
                'summary': 'How GhanaFest Saskatchewan Event Productions Inc. collects, uses, and protects your contact, passport, and order details.',
                'body': 'We collect only the information needed to issue festival passes, fulfil store orders, review visa invitation applications, and respond to your enquiries. Payment card details are processed directly by Stripe and never stored on our servers. Passport biodata uploads are restricted to authorized organizing staff.',
                'order': 1,
            },
            {
                'slug': 'terms',
                'title': 'Website Terms',
                'summary': 'Terms of use for the GhanaFest Saskatchewan 2027 website and online services.',
                'body': 'All festival schedules, performers, and merchandise availability for August 20–22, 2027 are subject to official updates by GhanaFest Saskatchewan Event Productions Inc. Unauthorized resale of passes is prohibited.',
                'order': 2,
            },
            {
                'slug': 'ticket-policy',
                'title': 'Ticket, Hospitality & Refund Policy',
                'summary': 'Admission rules, QR pass scanning, transfers, hospitality package terms, and refund/cancellation guidelines.',
                'body': 'Each paid ticket generates one unique scannable QR code valid for a single entry scan. Refunds or cancellations for Sunday Worship Concert tickets may be requested up to 14 days before August 20, 2027 by contacting tickets@ghanafestsask.ca. For the $1,000 Hospitality Package, cancellations requested at least 30 days prior to arrival are eligible for a partial refund less non-refundable administrative and accommodation booking costs. The CAD $50 Visa Invitation administrative processing fee is non-refundable once application review has begun, and visa decisions rest solely with IRCC.',
                'order': 3,
            },
            {
                'slug': 'shipping-returns',
                'title': 'Shipping & Returns',
                'summary': 'Canadian shipping rates, Regina Festival Pickup, pre-order stock, and merchandise exchanges.',
                'body': 'Items marked Pre-Order (Stock Pending) will be fulfilled according to confirmed production dates prior to or at GhanaFest Saskatchewan 2027. Store orders ship across Canada via tracked delivery (free over CAD $100) or can be collected free at the Regina Festival Merch Pavilion. Unworn items may be exchanged within 14 days by contacting store@ghanafestsask.ca.',
                'order': 4,
            },
            {
                'slug': 'accessibility',
                'title': 'Accessibility & Family Info',
                'summary': 'Step-free access, assisted seating, and family amenities at GhanaFest Saskatchewan.',
                'body': 'GhanaFest provides step-free venue pathways, accessible washrooms, designated concert viewing areas, and shaded family zones. Reach out ahead of August 20–22, 2027 if your party requires specific accommodations.',
                'order': 5,
            },
        ]
        for data in policies:
            PolicyPage.objects.update_or_create(slug=data['slug'], defaults=data)

        content_group, _ = Group.objects.get_or_create(name='Content Editors')
        content_models = [
            'sitesettings', 'heroslide', 'artist', 'heritagesite', 'galleryitem',
            'festivalstage', 'schedulehighlight', 'culturalpillar', 'culinaryitem',
            'workshop', 'testimonial', 'partner', 'faqitem', 'policypage', 'sponsorshiptier', 'visitguidecard',
        ]
        content_perms = Permission.objects.filter(content_type__app_label='festival', content_type__model__in=content_models)
        content_group.permissions.set(content_perms)

        staff_group, _ = Group.objects.get_or_create(name='Fulfilment & Gate Staff')
        staff_models = ['ticketorder', 'ticketpass', 'shoporder', 'shoporderitem', 'product', 'visainvitationrequest', 'associationregistration', 'vendorregistration']
        staff_perms = Permission.objects.filter(content_type__app_label='festival', content_type__model__in=staff_models)
        staff_group.permissions.set(staff_perms)

        self.stdout.write(self.style.SUCCESS('Successfully seeded GhanaFest Saskatchewan 2027 data.'))
