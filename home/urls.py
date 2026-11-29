from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # 1. Trang chủ (Đổi tên thành 'home' cho khớp với settings/middleware)
    path('', views.index, name='home'),
path('index/', views.index, name='index'),
    
    # 2. Hệ thống tài khoản (GIỮ NGUYÊN)
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    
    # 3. Giỏ hàng & Đặt hàng
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('order/', views.order_view, name='order'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('create-order/', views.checkout_view, name='create_order'),
    path('order-success/', views.order_success_view, name='order_success'),
    path('payment-qr/', views.payment_qr_view, name='payment_qr'),
    
    # 4. Chức năng bổ sung
    path('gioi-thieu/', views.about_view, name='about'),

    path('search/', views.search, name='search'),
    path('bao-cao-thong-ke/', views.dashboard_stats, name='admin_stats'),
    path('danh-gia/', views.review_list_view, name='review_list'),
    path("api/ai-chat/", views.ai_chat_api, name="ai_chat_api"),
]

# Cấu hình để hiển thị hình ảnh (Media)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)