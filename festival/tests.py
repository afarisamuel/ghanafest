from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch
from django.contrib.auth.models import Group, User
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import (
    AssociationRegistration,
    ContactMessage,
    CulturalPillar,
    FAQItem,
    HeroSlide,
    NewsletterSubscriber,
    PolicyPage,
    Product,
    ShopOrder,
    SiteSettings,
    TicketOrder,
    TicketPass,
    TicketTier,
    VendorRegistration,
    VisaInvitationRequest,
    VisitGuideCard,
)
from .emails import send_visa_approved_email
from .payments import refund_order


class FestivalPagesAndFlowsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_festival')

    def test_all_primary_pages_return_200(self):
        routes = [
            reverse('festival:home'),
            reverse('festival:about'),
            reverse('festival:festival_program'),
            reverse('festival:explore_africa'),
            reverse('festival:heritage_detail', kwargs={'slug': 'cape-coast-castle'}),
            reverse('festival:visit'),
            reverse('festival:visa_invitation'),
            reverse('festival:sponsorship'),
            reverse('festival:associations'),
            reverse('festival:vendors'),
            reverse('festival:company_profile'),
            reverse('festival:get_involved'),
            reverse('festival:contact'),
            reverse('festival:gallery'),
            reverse('festival:tickets'),
            reverse('festival:store'),
            reverse('festival:shop_checkout'),
        ]
        for url in routes:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f'Failed on {url}')

    def test_filters_work_without_error(self):
        self.assertEqual(self.client.get(reverse('festival:about') + '?day=Saturday').status_code, 200)
        self.assertEqual(self.client.get(reverse('festival:gallery') + '?category=art').status_code, 200)
        self.assertEqual(self.client.get(reverse('festival:shop') + '?category=jerseys').status_code, 200)

    def test_ticket_reservation_flow(self):
        tier = TicketTier.objects.get(slug='sunday-regular')
        initial_qty = tier.remaining_qty

        response = self.client.post(
            reverse('festival:tickets'),
            {
                'tier_slug': tier.slug,
                'quantity': 2,
                'full_name': 'Kofi Boateng',
                'email': 'kofi@example.com',
                'phone': '+233240000000',
            },
        )
        self.assertEqual(response.status_code, 302)

        tier.refresh_from_db()
        self.assertEqual(tier.remaining_qty, initial_qty - 2)

        order = TicketOrder.objects.get(email='kofi@example.com')
        self.assertEqual(order.total_amount, tier.price * Decimal('2'))

        confirm_res = self.client.get(response.url)
        self.assertEqual(confirm_res.status_code, 200)
        self.assertContains(confirm_res, order.order_code)

    def test_shop_cart_and_checkout_flow(self):
        product = Product.objects.get(slug='ghanafest-ribbon-jersey')

        # Add item via AJAX
        add_res = self.client.post(
            reverse('festival:cart_add'),
            {'product_id': product.id, 'size': 'L', 'quantity': 2},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(add_res.status_code, 200)
        payload = add_res.json()
        self.assertTrue(payload['ok'])
        self.assertEqual(payload['cart']['total_count'], 2)

        # Complete checkout
        checkout_res = self.client.post(
            reverse('festival:shop_checkout'),
            {
                'full_name': 'Abena Osei',
                'email': 'abena@example.com',
                'shipping_address': '14 Cantonments Rd',
                'city': 'Accra',
                'country': 'Ghana',
            },
        )
        self.assertEqual(checkout_res.status_code, 302)

        order = ShopOrder.objects.get(email='abena@example.com')
        # 2x CAD $65 = $130 (free shipping >= $100) + 11% tax ($14.30) = $144.30
        self.assertEqual(order.subtotal_amount, Decimal('130.00'))
        self.assertEqual(order.shipping_amount, Decimal('0.00'))
        self.assertEqual(order.tax_amount, Decimal('14.30'))
        self.assertEqual(order.total_amount, Decimal('144.30'))
        self.assertEqual(order.items.count(), 1)

        confirm_res = self.client.get(checkout_res.url)
        self.assertEqual(confirm_res.status_code, 200)
        self.assertContains(confirm_res, order.order_code)

    def test_admin_dynamic_content_updates_pages(self):
        slide = HeroSlide.objects.first()
        slide.title_accent = 'Afrofuturism'
        slide.save()

        site = SiteSettings.load()
        site.gallery_banner_title = 'Custom Dynamic Gallery'
        site.save()

        CulturalPillar.objects.create(
            number_label='05.',
            title='Film & Cinema',
            description='Outdoor screenings by Ghanaian directors.',
            order=5,
        )
        FAQItem.objects.create(
            question='Is re-entry allowed?',
            answer='Yes, with your festival wristband.',
            order=4,
        )

        home_res = self.client.get(reverse('festival:home'))
        self.assertContains(home_res, 'Afrofuturism')

        gallery_res = self.client.get(reverse('festival:gallery'))
        self.assertContains(gallery_res, 'Custom Dynamic Gallery')

        about_res = self.client.get(reverse('festival:about'))
        self.assertContains(about_res, 'Film &amp; Cinema')
        self.assertContains(about_res, 'Is re-entry allowed?')

    def test_home_extended_sections_and_newsletter(self):
        home_res = self.client.get(reverse('festival:home'))
        self.assertEqual(HeroSlide.objects.filter(is_active=True).count(), 5)
        self.assertContains(home_res, 'August 20–22, 2027')
        self.assertContains(home_res, 'Cultural Day')
        self.assertContains(home_res, 'Family &amp; Market Day')
        self.assertContains(home_res, 'Worship Concert')
        self.assertNotContains(home_res, 'Independence Square')
        self.assertNotContains(home_res, 'Black Star Square')
        self.assertNotContains(home_res, 'Kojo Antwi')

        sub_res = self.client.post(
            reverse('festival:newsletter_subscribe'),
            {'email': 'fan@ghanafest.org'},
        )
        self.assertEqual(sub_res.status_code, 302)
        self.assertTrue(NewsletterSubscriber.objects.filter(email='fan@ghanafest.org').exists())

    @override_settings(STRIPE_SECRET_KEY='sk_test_mock', STRIPE_WEBHOOK_SECRET='whsec_mock')
    @patch('festival.payments.stripe.Webhook.construct_event')
    @patch('festival.payments.stripe.checkout.Session.create')
    def test_stripe_ticket_checkout_and_webhook(self, mock_session_create, mock_construct_event):
        mock_session_create.return_value = SimpleNamespace(
            id='cs_test_ticket_123',
            url='https://checkout.stripe.com/pay/cs_test_ticket_123',
        )
        tier = TicketTier.objects.get(slug='sunday-early-bird')
        initial_qty = tier.remaining_qty

        res = self.client.post(
            reverse('festival:tickets'),
            {
                'tier_slug': tier.slug,
                'quantity': 2,
                'full_name': 'Ama Serwaa',
                'email': 'ama@example.com',
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.url, 'https://checkout.stripe.com/pay/cs_test_ticket_123')

        order = TicketOrder.objects.get(email='ama@example.com')
        self.assertEqual(order.payment_status, 'pending')
        self.assertEqual(order.stripe_session_id, 'cs_test_ticket_123')

        mock_construct_event.return_value = {
            'type': 'checkout.session.completed',
            'data': {
                'object': {
                    'payment_intent': 'pi_test_123',
                    'metadata': {'order_type': 'ticket', 'order_code': order.order_code},
                }
            },
        }
        wh_res = self.client.post(
            reverse('festival:stripe_webhook'),
            data=b'{}',
            content_type='application/json',
            HTTP_STRIPE_SIGNATURE='t=1,v1=sig',
        )
        self.assertEqual(wh_res.status_code, 200)

        order.refresh_from_db()
        tier.refresh_from_db()
        self.assertEqual(order.payment_status, 'paid')
        self.assertEqual(order.stripe_payment_intent_id, 'pi_test_123')
        self.assertEqual(tier.remaining_qty, initial_qty - 2)

    @override_settings(STRIPE_SECRET_KEY='sk_test_mock')
    @patch('festival.payments.stripe.checkout.Session.retrieve')
    @patch('festival.payments.stripe.checkout.Session.create')
    def test_stripe_shop_checkout_and_success_verification(self, mock_session_create, mock_session_retrieve):
        mock_session_create.return_value = SimpleNamespace(
            id='cs_test_shop_456',
            url='https://checkout.stripe.com/pay/cs_test_shop_456',
        )
        mock_session_retrieve.return_value = SimpleNamespace(
            id='cs_test_shop_456',
            payment_status='paid',
            payment_intent='pi_shop_456',
        )
        product = Product.objects.get(slug='ghanafest-cap-wristband')
        self.client.post(reverse('festival:cart_add'), {'product_id': product.id, 'quantity': 1})

        res = self.client.post(
            reverse('festival:shop_checkout'),
            {
                'full_name': 'Kojo Mensah',
                'email': 'kojo@example.com',
                'shipping_address': '22 Oxford St',
                'city': 'Accra',
                'country': 'Ghana',
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.url, 'https://checkout.stripe.com/pay/cs_test_shop_456')

        order = ShopOrder.objects.get(email='kojo@example.com')
        self.assertEqual(order.payment_status, 'pending')

        confirm_url = reverse('festival:shop_confirmation', kwargs={'order_code': order.order_code})
        confirm_res = self.client.get(confirm_url + '?session_id=cs_test_shop_456')
        self.assertEqual(confirm_res.status_code, 200)

        order.refresh_from_db()
        self.assertEqual(order.payment_status, 'paid')
        self.assertEqual(order.stripe_payment_intent_id, 'pi_shop_456')

    def test_get_involved_and_contact_forms(self):
        gi_res = self.client.post(
            reverse('festival:get_involved'),
            {
                'role': 'vendor',
                'full_name': 'Kofi Boateng',
                'email': 'kofi@vendor.ca',
                'organization': 'Regina Jollof',
                'message': 'Interested in a Saturday food booth.',
            },
        )
        self.assertEqual(gi_res.status_code, 200)
        self.assertContains(gi_res, 'Vendor enquiry has been received')

        c_res = self.client.post(
            reverse('festival:contact'),
            {
                'topic': 'tickets',
                'full_name': 'Abena Osei',
                'email': 'abena@regina.ca',
                'subject': 'Group seating',
                'message': 'Do you offer accessible group seating?',
            },
        )
        self.assertEqual(c_res.status_code, 200)
        self.assertContains(c_res, 'Message received!')

    def test_unfold_admin_login_renders(self):
        admin_res = self.client.get('/admin/login/')
        self.assertEqual(admin_res.status_code, 200)
        self.assertContains(admin_res, 'GhanaFest Saskatchewan Admin')
        self.assertContains(admin_res, '/static/unfold/css/styles.css')

    def test_seo_meta_sitemap_and_robots(self):
        home_res = self.client.get(reverse('festival:home'))
        self.assertContains(home_res, '<link rel="canonical"')
        self.assertContains(home_res, 'property="og:title"')
        self.assertContains(home_res, 'name="twitter:card"')
        self.assertContains(home_res, '"@type": "Festival"')

        checkout_res = self.client.get(reverse('festival:shop_checkout'))
        self.assertContains(checkout_res, 'content="noindex, nofollow"')

        robots_res = self.client.get('/robots.txt')
        self.assertEqual(robots_res.status_code, 200)
        self.assertContains(robots_res, 'Sitemap:')
        self.assertContains(robots_res, 'Disallow: /shop/checkout/')

        sitemap_res = self.client.get('/sitemap.xml')
        self.assertEqual(sitemap_res.status_code, 200)
        self.assertContains(sitemap_res, '<urlset')
        self.assertContains(sitemap_res, '/explore-africa/great-zimbabwe/')
        self.assertContains(sitemap_res, '/policies/privacy/')

    def test_qr_passes_resend_gate_checkin_and_refund(self):
        tier = TicketTier.objects.get(slug='sunday-early-bird')
        res = self.client.post(
            reverse('festival:tickets'),
            {
                'tier_slug': tier.slug,
                'quantity': 2,
                'full_name': 'Yaw Boateng',
                'email': 'yaw@regina.ca',
            },
        )
        self.assertEqual(res.status_code, 302)
        order = TicketOrder.objects.get(email='yaw@regina.ca')
        self.assertEqual(order.passes.count(), 2)
        self.assertGreaterEqual(len(mail.outbox), 1)

        confirm_res = self.client.get(res.url)
        first_pass = order.passes.first()
        self.assertContains(confirm_res, first_pass.pass_code)
        self.assertContains(confirm_res, '<svg')

        # Resend email
        resend_res = self.client.post(reverse('festival:ticket_resend', kwargs={'order_code': order.order_code}))
        self.assertEqual(resend_res.status_code, 302)

        # Staff Gate Check-In & Duplicate Detection
        staff = User.objects.create_user(username='gate', password='pw', is_staff=True)
        self.client.force_login(staff)

        scan_1 = self.client.post(reverse('festival:gate_checkin'), {'pass_code': first_pass.pass_code})
        self.assertContains(scan_1, 'Valid Pass — Checked In')

        scan_2 = self.client.post(reverse('festival:gate_checkin'), {'pass_code': first_pass.pass_code})
        self.assertContains(scan_2, 'Duplicate Scan')

        # Refund invalidates remaining pass
        second_pass = order.passes.last()
        refund_order(order)
        second_pass.refresh_from_db()
        self.assertEqual(second_pass.status, 'refunded')

        scan_3 = self.client.post(reverse('festival:gate_checkin'), {'pass_code': second_pass.pass_code})
        self.assertContains(scan_3, 'Invalid Pass')

    def test_policies_and_staff_groups_seeded(self):
        self.assertEqual(PolicyPage.objects.count(), 5)
        self.assertTrue(Group.objects.filter(name='Content Editors').exists())
        self.assertTrue(Group.objects.filter(name='Fulfilment & Gate Staff').exists())

        pol_res = self.client.get(reverse('festival:policy_detail', kwargs={'slug': 'ticket-policy'}))
        self.assertEqual(pol_res.status_code, 200)
        self.assertContains(pol_res, 'Ticket, Hospitality &amp; Refund Policy')

    def test_stock_decrement_ticket_hold_honeypot_and_favicon(self):
        # Product stock decrement & refund restore
        product = Product.objects.get(slug='ghanafest-ribbon-jersey')
        initial_stock = product.stock
        self.client.post(reverse('festival:cart_add'), {'product_id': product.id, 'size': 'M', 'quantity': 3})
        self.client.post(
            reverse('festival:shop_checkout'),
            {
                'full_name': 'Esi Mensah',
                'email': 'esi@regina.ca',
                'fulfillment_method': 'pickup',
                'city': 'Regina',
            },
        )
        product.refresh_from_db()
        self.assertEqual(product.stock, initial_stock - 3)

        shop_order = ShopOrder.objects.get(email='esi@regina.ca')
        refund_order(shop_order)
        product.refresh_from_db()
        self.assertEqual(product.stock, initial_stock)

        # Ticket 15-min hold reduces available_qty
        tier = TicketTier.objects.get(slug='sunday-regular')
        before_avail = tier.available_qty
        TicketOrder.objects.create(
            full_name='Hold User',
            email='hold@regina.ca',
            ticket_tier=tier,
            quantity=4,
            total_amount=tier.price * 4,
            payment_status='pending',
            reserved_until=timezone.now() + timedelta(minutes=15),
        )
        self.assertEqual(tier.available_qty, before_avail - 4)

        # Honeypot blocks spam contact submission
        self.client.post(
            reverse('festival:contact'),
            {
                'topic': 'general',
                'full_name': 'Bot',
                'email': 'bot@spam.test',
                'subject': 'Spam',
                'message': 'Buy now',
                'website': 'http://spam.example.com',
            },
        )
        self.assertFalse(ContactMessage.objects.filter(email='bot@spam.test').exists())

        # Favicon present in base.html
        home_res = self.client.get(reverse('festival:home'))
        self.assertContains(home_res, 'favicon.svg')

    def test_unfold_dashboard_kpis_and_release_expired_holds(self):
        tier = TicketTier.objects.get(slug='sunday-early-bird')
        expired_order = TicketOrder.objects.create(
            full_name='Expired Buyer',
            email='expired@regina.ca',
            ticket_tier=tier,
            quantity=1,
            total_amount=tier.price,
            payment_status='pending',
            reserved_until=timezone.now() - timedelta(minutes=5),
        )
        active_order = TicketOrder.objects.create(
            full_name='Active Buyer',
            email='active@regina.ca',
            ticket_tier=tier,
            quantity=1,
            total_amount=tier.price,
            payment_status='pending',
            reserved_until=timezone.now() + timedelta(minutes=10),
        )
        call_command('release_expired_holds')
        expired_order.refresh_from_db()
        active_order.refresh_from_db()
        self.assertEqual(expired_order.payment_status, 'cancelled')
        self.assertEqual(active_order.payment_status, 'pending')

        admin_user = User.objects.create_superuser(username='admin', email='admin@ghanafest.ca', password='pw')
        self.client.force_login(admin_user)
        dash_res = self.client.get('/admin/')
        self.assertEqual(dash_res.status_code, 200)
        self.assertContains(dash_res, 'Ticket Revenue (CAD)')
        self.assertContains(dash_res, 'Visa &amp; Hospitality (CAD)')

        health_res = self.client.get('/healthz/')
        self.assertEqual(health_res.status_code, 200)
        self.assertEqual(health_res.json(), {'status': 'ok'})

    def test_tickets_page_auto_cancels_expired_holds(self):
        tier = TicketTier.objects.get(slug='sunday-early-bird')
        stale = TicketOrder.objects.create(
            full_name='Stale Hold',
            email='stale@regina.ca',
            ticket_tier=tier,
            quantity=1,
            total_amount=tier.price,
            payment_status='pending',
            reserved_until=timezone.now() - timedelta(minutes=2),
        )
        self.client.get(reverse('festival:tickets'))
        stale.refresh_from_db()
        self.assertEqual(stale.payment_status, 'cancelled')

    def test_visa_invitation_hospitality_package_and_culture_video(self):
        home_res = self.client.get(reverse('festival:home'))
        self.assertContains(home_res, 'ghana-culture.mp4')
        self.assertContains(home_res, 'ghanafest-logo.jpg')
        self.assertContains(home_res, 'Request Visa Invitation Letter')
        self.assertContains(home_res, '$1,000 Hospitality Package')

        visa_page = self.client.get(reverse('festival:visa_invitation'))
        self.assertContains(visa_page, 'Immigration, Refugees and Citizenship Canada (IRCC)')

        # Invalid passport file extension is rejected
        bad_file = SimpleUploadedFile('notes.txt', b'not-an-image', content_type='text/plain')
        bad_res = self.client.post(
            reverse('festival:visa_invitation'),
            {
                'package_type': 'invitation_only',
                'full_name': 'Bad File',
                'date_of_birth': '1990-01-01',
                'nationality': 'Ghanaian',
                'country_of_residence': 'Ghana',
                'passport_number': 'G0000001',
                'email': 'bad@example.com',
                'phone': '+233240000000',
                'residential_address': 'Accra',
                'purpose_of_attending': 'Festival',
                'expected_arrival_date': '2027-08-19',
                'expected_departure_date': '2027-08-23',
                'passport_biodata_page': bad_file,
                'disclaimer_accepted': 'on',
            },
        )
        self.assertEqual(bad_res.status_code, 200)
        self.assertContains(bad_res, 'JPG, PNG, or PDF')

        passport_file = SimpleUploadedFile('passport.jpg', b'fake-jpeg-bytes', content_type='image/jpeg')
        res = self.client.post(
            reverse('festival:visa_invitation'),
            {
                'package_type': 'hospitality_package',
                'full_name': 'Kofi Mensah',
                'date_of_birth': '1992-05-14',
                'nationality': 'Ghanaian',
                'country_of_residence': 'Ghana',
                'passport_number': 'G1234567',
                'email': 'kofi.visa@example.com',
                'phone': '+233240000111',
                'residential_address': '12 Independence Ave, Accra',
                'purpose_of_attending': 'Attending GhanaFest Saskatchewan 2027 cultural showcase',
                'expected_arrival_date': '2027-08-19',
                'expected_departure_date': '2027-08-24',
                'passport_biodata_page': passport_file,
                'ticket_reference': 'GF-TIX-DEMO123',
                'disclaimer_accepted': 'on',
            },
        )
        self.assertEqual(res.status_code, 302)

        visa_req = VisaInvitationRequest.objects.get(email='kofi.visa@example.com')
        self.assertEqual(visa_req.amount_cad, Decimal('1000.00'))
        self.assertEqual(visa_req.payment_status, 'demo')
        self.assertIsNotNone(visa_req.linked_ticket_order)
        self.assertEqual(visa_req.linked_ticket_order.passes.count(), 1)

        confirm_res = self.client.get(res.url)
        self.assertEqual(confirm_res.status_code, 200)
        self.assertContains(confirm_res, visa_req.request_code)
        self.assertContains(confirm_res, visa_req.linked_ticket_order.passes.first().pass_code)

        # Staff PDF preview & approval email with PDF attachment
        staff = User.objects.create_user(username='visastaff', password='pw', is_staff=True)
        self.client.force_login(staff)
        pdf_res = self.client.get(reverse('festival:visa_letter_pdf', kwargs={'request_code': visa_req.request_code}))
        self.assertEqual(pdf_res.status_code, 200)
        self.assertEqual(pdf_res['Content-Type'], 'application/pdf')

        mail.outbox.clear()
        send_visa_approved_email(visa_req)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(len(mail.outbox[0].attachments), 1)
        self.assertTrue(mail.outbox[0].attachments[0][0].endswith('.pdf'))

    def test_sponsorship_associations_company_profile_social_and_stock_labels(self):
        # Sponsorship submission
        sp_res = self.client.post(
            reverse('festival:sponsorship'),
            {
                'tier_name': 'Title Cultural Patron',
                'organization': 'SaskTel Community',
                'full_name': 'Kwabena Mensah',
                'email': 'kwabena@sasktel.example',
                'message': 'Interested in Title Patronship for August 2027.',
            },
        )
        self.assertEqual(sp_res.status_code, 200)
        self.assertContains(sp_res, 'sponsorship enquiry has been sent')

        # Association registration
        assoc_res = self.client.post(
            reverse('festival:associations'),
            {
                'association_name': 'Ghanaian Association of Regina',
                'heritage_country': 'Ghana',
                'city_province': 'Regina, SK',
                'contact_name': 'Akosua Boateng',
                'email': 'akosua@gar.example',
                'phone': '+13065550123',
                'participation_type': 'cultural_showcase',
                'member_count': '45',
                'notes': 'Traditional dance group.',
            },
        )
        self.assertEqual(assoc_res.status_code, 200)
        self.assertContains(assoc_res, 'Ghanaian Association of Regina has been registered')
        self.assertTrue(AssociationRegistration.objects.filter(association_name='Ghanaian Association of Regina').exists())

        # Company profile & Social/WhatsApp links
        cp_res = self.client.get(reverse('festival:company_profile'))
        self.assertEqual(cp_res.status_code, 200)
        self.assertContains(cp_res, 'GhanaFest Saskatchewan Event Productions Inc.')
        self.assertContains(cp_res, 'https://wa.me/13065550199')

        # Expanded store & unconfirmed stock status labels
        store_res = self.client.get(reverse('festival:store'))
        self.assertEqual(Product.objects.count(), 8)
        self.assertContains(store_res, 'Pre-Order (Stock Pending)')
        self.assertContains(store_res, 'Coming Soon')

        # Admin-editable VisitGuideCard & page banners
        site = SiteSettings.load()
        site.visit_banner_title = 'Custom Admin Visit Title'
        site.nav_tickets_cta = 'Passes 2027'
        site.save()
        VisitGuideCard.objects.create(badge='Custom', title='Shuttle Info', description='Downtown shuttle.', order=99)

        visit_res = self.client.get(reverse('festival:visit'))
        self.assertContains(visit_res, 'Custom Admin Visit Title')
        self.assertContains(visit_res, 'Passes 2027')
        self.assertContains(visit_res, 'Shuttle Info')

    def test_vendor_registration_flow(self):
        vend_res = self.client.post(
            reverse('festival:vendors'),
            {
                'business_name': 'Regina Jollof Kitchen',
                'category': 'food',
                'days_attending': 'saturday',
                'contact_name': 'Yaw Mensah',
                'city_province': 'Regina, SK',
                'email': 'yaw@jollof.example',
                'phone': '+13065550177',
                'products_description': 'Jollof rice, kelewele, and sobolo.',
                'needs_electricity': 'on',
                'food_permit_confirmed': 'on',
            },
        )
        self.assertEqual(vend_res.status_code, 200)
        vendor = VendorRegistration.objects.get(email='yaw@jollof.example')
        self.assertTrue(vendor.registration_code.startswith('GF-VEND-'))
        self.assertContains(vend_res, vendor.registration_code)
        self.assertTrue(vendor.needs_electricity)
        self.assertTrue(vendor.food_permit_confirmed)

    @override_settings(STRIPE_SECRET_KEY='sk_test_mock', STRIPE_WEBHOOK_SECRET='whsec_mock')
    @patch('festival.payments.stripe.Webhook.construct_event')
    @patch('festival.payments.stripe.checkout.Session.create')
    def test_stripe_visa_invitation_checkout_and_webhook(self, mock_session_create, mock_construct_event):
        mock_session_create.return_value = SimpleNamespace(
            id='cs_test_visa_789',
            url='https://checkout.stripe.com/pay/cs_test_visa_789',
        )
        passport_file = SimpleUploadedFile('passport2.jpg', b'fake-jpeg-bytes', content_type='image/jpeg')
        res = self.client.post(
            reverse('festival:visa_invitation'),
            {
                'package_type': 'invitation_only',
                'full_name': 'Ama Boateng',
                'date_of_birth': '1995-03-10',
                'nationality': 'Ghanaian',
                'country_of_residence': 'Ghana',
                'passport_number': 'G7654321',
                'email': 'ama.visa@example.com',
                'phone': '+233240000222',
                'residential_address': '5 Osu Rd, Accra',
                'purpose_of_attending': 'Attending GhanaFest Saskatchewan 2027',
                'expected_arrival_date': '2027-08-19',
                'expected_departure_date': '2027-08-23',
                'passport_biodata_page': passport_file,
                'disclaimer_accepted': 'on',
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res.url, 'https://checkout.stripe.com/pay/cs_test_visa_789')

        visa_req = VisaInvitationRequest.objects.get(email='ama.visa@example.com')
        self.assertEqual(visa_req.amount_cad, Decimal('50.00'))
        self.assertEqual(visa_req.payment_status, 'pending')

        mock_construct_event.return_value = {
            'type': 'checkout.session.completed',
            'data': {
                'object': {
                    'payment_intent': 'pi_visa_789',
                    'metadata': {'order_type': 'visa', 'order_code': visa_req.request_code},
                }
            },
        }
        wh_res = self.client.post(
            reverse('festival:stripe_webhook'),
            data=b'{}',
            content_type='application/json',
            HTTP_STRIPE_SIGNATURE='t=1,v1=sig',
        )
        self.assertEqual(wh_res.status_code, 200)

        visa_req.refresh_from_db()
        self.assertEqual(visa_req.payment_status, 'paid')
        self.assertEqual(visa_req.review_status, 'under_review')
        self.assertEqual(visa_req.stripe_payment_intent_id, 'pi_visa_789')
