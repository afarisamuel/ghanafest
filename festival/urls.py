from django.urls import path
from . import views

app_name = 'festival'

urlpatterns = [
    path('', views.home, name='home'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
    path('about/', views.about, name='about'),
    path('festival/', views.festival_program, name='festival_program'),
    path('explore-africa/', views.explore_africa, name='explore_africa'),
    path('explore-africa/<slug:slug>/', views.heritage_detail, name='heritage_detail'),
    path('visit/', views.plan_visit, name='visit'),
    path('visa-invitation/', views.visa_invitation, name='visa_invitation'),
    path('visa-invitation/confirmation/<str:request_code>/', views.visa_confirmation, name='visa_confirmation'),
    path('visa-invitation/cancel/<str:request_code>/', views.visa_cancel, name='visa_cancel'),
    path('visa-invitation/passport/<str:request_code>/', views.visa_passport_download, name='visa_passport_download'),
    path('visa-invitation/letter/<str:request_code>/', views.visa_letter_pdf, name='visa_letter_pdf'),
    path('get-involved/', views.get_involved, name='get_involved'),
    path('contact/', views.contact, name='contact'),
    path('gallery/', views.gallery, name='gallery'),
    path('tickets/', views.tickets, name='tickets'),
    path('tickets/confirmation/<str:order_code>/', views.ticket_confirmation, name='ticket_confirmation'),
    path('tickets/confirmation/<str:order_code>/resend/', views.ticket_resend, name='ticket_resend'),
    path('tickets/cancel/<str:order_code>/', views.ticket_cancel, name='ticket_cancel'),
    path('check-in/', views.gate_checkin, name='gate_checkin'),
    path('policies/<slug:slug>/', views.policy_detail, name='policy_detail'),
    path('store/', views.shop, name='store'),
    path('shop/', views.shop, name='shop'),
    path('shop/cart/add/', views.cart_add, name='cart_add'),
    path('shop/cart/update/', views.cart_update, name='cart_update'),
    path('shop/checkout/', views.shop_checkout, name='shop_checkout'),
    path('shop/confirmation/<str:order_code>/', views.shop_confirmation, name='shop_confirmation'),
    path('shop/cancel/<str:order_code>/', views.shop_cancel, name='shop_cancel'),
    path('stripe/webhook/', views.stripe_webhook, name='stripe_webhook'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('sitemap.xml', views.sitemap_xml, name='sitemap_xml'),
    path('healthz/', views.healthz, name='healthz'),
]
