from django.conf import settings
from django.shortcuts import redirect
from django.urls import NoReverseMatch, reverse


class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            login_url = reverse("login")
            register_url = reverse("register")
            home_url = reverse("home")
        except NoReverseMatch:
            login_url = "/login/"
            register_url = "/register/"
            home_url = "/"

        path = request.path
        static_url = getattr(settings, "STATIC_URL", "/static/")
        media_url = getattr(settings, "MEDIA_URL", "/media/")

        # 1. Luôn cho phép static, media và trang đăng nhập / đăng ký
        if (
            path.startswith(static_url)
            or path.startswith(media_url)
            or path in (login_url, register_url)
        ):
            return self.get_response(request)

        # 2. Cho phép khách chưa đăng nhập xem trang chủ và các trang tham khảo / tìm kiếm
        public_paths = {
            home_url,
            "/gioi-thieu/",
            "/search/",
            "/danh-gia/",
            "/chat-ai/",
        }
        if path in public_paths:
            return self.get_response(request)

        # 3. Các trang giỏ hàng, đặt món, thanh toán... yêu cầu đăng nhập và giữ ?next=...
        if not request.user.is_authenticated:
            return redirect(f"{login_url}?next={request.get_full_path()}")

        return self.get_response(request)