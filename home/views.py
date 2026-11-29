import os
import re
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.contrib import messages
from .models import Product, Order, OrderItem, Review
import json
from django.views.decorators.http import require_POST

# --- 1. TRANG CHỦ & CÁC TRANG XEM TỰ DO ---
def index(request):
    products = Product.objects.all()
    return render(request, 'home/index.html', {'products': products})


def search(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(name__icontains=query).exclude(name__icontains='Combo')
    else:
        products = Product.objects.none()
    return render(request, 'home/search.html', {'products': products, 'query': query})


def about_view(request):
    return render(request, 'home/about.html')


def chat_with_ai(request):
    return render(request, 'home/chat.html')


def review_list_view(request):
    if request.method == "POST":
        name = request.POST.get('customer_name')
        stars = request.POST.get('stars', 5)
        content = request.POST.get('comment')
        img = request.FILES.get('review_image')

        Review.objects.create(
            customer_name=name,
            rating=stars,
            comment=content,
            image=img
        )
        return redirect('review_list')

    reviews = Review.objects.all().order_by('-created_at')
    return render(request, 'home/reviews.html', {'reviews': reviews})


# --- 2. GIỎ HÀNG & ĐẶT ĐỒ ĂN (YÊU CẦU ĐĂNG NHẬP) ---
@login_required(login_url='login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    p_id = str(product_id)

    if p_id not in cart:
        cart[p_id] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
            'image': product.image.url if product.image else ''
        }

    request.session['cart'] = cart
    request.session.modified = True
    return JsonResponse({
        'status': 'success',
        'total_items': len(cart)
    })


@login_required(login_url='login')
def cart_view(request):
    cart = request.session.get('cart', {})
    total = sum(float(item['price']) * item['quantity'] for item in cart.values())
    return render(request, 'home/cart.html', {'cart': cart, 'total': total})


@login_required(login_url='login')
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


@login_required(login_url='login')
def checkout_view(request):
    if request.method == "POST":
        ten_khach = request.POST.get('customer_name', 'Chưa nhập tên')
        sdt = request.POST.get('customer_phone', 'Chưa có SĐT')
        dia_chi = request.POST.get('customer_address', 'Giao tại quán')
        voucher_code = request.POST.get('applied_voucher', 'Không sử dụng')
        ghi_chu = request.POST.get('order_note', '')
        phuong_thuc = request.POST.get('payment_method', 'TIỀN MẶT').upper()

        tong_tien_raw = request.POST.get('order_total', '0').strip()
        if not tong_tien_raw or tong_tien_raw == '0':
            amount_value = 0
        elif '.' in tong_tien_raw or ',' in tong_tien_raw:
            first_part = re.split(r'[.,]', tong_tien_raw)[0]
            clean_first_part = re.sub(r'\D', '', first_part)
            try:
                amount_value = int(clean_first_part) * 1000
            except ValueError:
                amount_value = 0
        else:
            clean_amount = re.sub(r'\D', '', tong_tien_raw)
            try:
                amount_value = int(clean_amount)
            except ValueError:
                amount_value = 0

        if amount_value > 10000000:
            amount_value = amount_value // 1000

        order = Order.objects.create(
            customer_name=ten_khach,
            phone=sdt,
            address=dia_chi,
            total_amount=amount_value,
            status='pending'
        )

        token = os.environ.get("TELEGRAM_BOT_TOKEN", "8746205636:AAEbWDOEKgHG4LHJchDiKUBcbvh8NQewosM")
        chat_id = os.environ.get("TELEGRAM_CHAT_ID", "5580965524")
        tien_format = "{:,.0f}".format(amount_value).replace(',', '.')

        message = (
            f"🔔 **ĐƠN HÀNG MỚI!**\n"
            f"👤 Khách: {ten_khach}\n"
            f"💰 Tổng: ₫{tien_format}\n"
            f"💳 Thanh toán: {phuong_thuc}\n"
            f"🎟️ Voucher: {voucher_code}"
        )
        try:
            requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                data={'chat_id': chat_id, 'text': message, 'parse_mode': 'Markdown'},
                timeout=5
            )
        except Exception:
            pass

        if 'cart' in request.session:
            del request.session['cart']

        is_transfer = "CHUYỂN" in phuong_thuc or "TRANSFER" in phuong_thuc
        qr_url = ""
        if is_transfer:
            stk = "8860061957"
            ngan_hang = "BIDV"
            qr_url = f"https://img.vietqr.io/image/{ngan_hang}-{stk}-compact.png?amount={amount_value}&addInfo=THANHTOAN_{order.id}"

        return render(request, 'home/order_success.html', {
            'order': order,
            'total': amount_value,
            'qr_url': qr_url,
            'is_transfer': is_transfer
        })

    return redirect('cart')


@login_required(login_url='login')
def order_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        payment_method = request.POST.get('payment_method')

        if 'cart' in request.session:
            request.session['cart'] = {}
            request.session.modified = True

        return render(request, 'home/success.html', {
            'name': name,
            'payment_method': payment_method
        })
    return redirect('cart')


@login_required(login_url='login')
def order_success_view(request):
    order_id = request.GET.get('order_id')
    if order_id:
        try:
            order = Order.objects.get(id=order_id)
            items = OrderItem.objects.filter(order=order)
            return render(request, 'order_success.html', {
                'order': order,
                'items': items,
            })
        except Order.DoesNotExist:
            return redirect('home')
    return redirect('home')


@login_required(login_url='login')
def payment_qr_view(request):
    total_amount = request.GET.get('amount', '0')
    return render(request, 'home/payment_qr.html', {'total': total_amount})


# --- 3. THỐNG KÊ ---
@login_required(login_url='login')
def dashboard_stats(request):
    total_data = Order.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_revenue_raw = int(total_data)
    total_revenue = "{:,.0f}".format(total_revenue_raw).replace(",", ".")
    total_orders = Order.objects.count()

    stats_raw = Order.objects.annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        count=Count('id'),
        revenue=Sum('total_amount')
    ).order_by('-date')

    daily_stats = [
        {
            'date': item['date'],
            'count': item['count'],
            'revenue': "{:,.0f}".format(item['revenue'] or 0).replace(",", ".")
        }
        for item in stats_raw
    ]

    return render(request, 'home/admin_stats.html', {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'daily_stats': daily_stats,
    })


# --- 4. TÀI KHOẢN ---
def user_register(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        cp = request.POST.get('confirm_password')

        if p != cp:
            return render(request, 'home/register.html', {'error': 'Mật khẩu xác nhận không khớp'})
        if User.objects.filter(username=u).exists():
            return render(request, 'home/register.html', {'error': 'Tài khoản đã tồn tại'})

        User.objects.create_user(username=u, password=p)
        return redirect('login')
    return render(request, 'home/register.html')


def user_login(request):
    next_url = request.POST.get('next') or request.GET.get('next') or 'home'

    if request.user.is_authenticated:
        return redirect(next_url)

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect(next_url)
        return render(request, 'home/login.html', {
            'error': 'Sai tài khoản hoặc mật khẩu',
            'next': next_url
        })

    return render(request, 'home/login.html', {'next': next_url})


def user_logout(request):
    logout(request)
    return redirect('login')

@require_POST
def ai_chat_api(request):
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        payload = {}

    user_text = (payload.get("message") or "").strip()
    if not user_text:
        return JsonResponse({"reply": "Bạn hãy nhập câu hỏi về thực đơn hoặc món ăn nhé!"})

    # Lấy toàn bộ món trong database, sắp xếp theo giá tăng dần
    products = list(Product.objects.order_by("price"))
    if not products:
        return JsonResponse({"reply": "Hiện tại thực đơn của quán chưa có món nào."})

    menu_lines = [
        f"- {p.name}: {int(p.price):,}đ".replace(",", ".")
        for p in products
    ]
    menu_text = "\n".join(menu_lines)

    cohere_key = os.environ.get("COHERE_API_KEY", "").strip()
    if cohere_key:
        try:
            resp = requests.post(
                "https://api.cohere.ai/v1/chat",
                headers={
                    "Authorization": f"Bearer {cohere_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "message": (
                        "Bạn là nhân viên tư vấn của Quán 4F. Hãy trả lời thân thiện, ngắn gọn "
                        "và chính xác dựa trên TOÀN BỘ thực đơn dưới đây (bao gồm đồ ăn, combo, nước uống).\n"
                        f"Thực đơn quán:\n{menu_text}\n\n"
                        f"Khách hỏi: {user_text}"
                    )
                },
                timeout=15,
            )
            data = resp.json()
            reply = (data.get("text") or "").strip()
            if reply:
                return JsonResponse({"reply": reply})
        except Exception:
            pass

    lower_q = user_text.lower()

    # 1. Hỏi món / sản phẩm rẻ nhất hoặc giá thấp nhất
    if any(k in lower_q for k in ["rẻ nhất", "giá thấp", "thấp nhất", "ít tiền"]):
        cheapest = products[0]
        price_str = f"{int(cheapest.price):,}đ".replace(",", ".")
        return JsonResponse({
            "reply": f"Món rẻ nhất trong thực đơn hiện tại là **{cheapest.name}** với giá **{price_str}**."
        })

    # 2. Hỏi món / sản phẩm đắt nhất hoặc giá cao nhất
    if any(k in lower_q for k in ["đắt nhất", "mắc nhất", "giá cao", "cao nhất"]):
        most_expensive = products[-1]
        price_str = f"{int(most_expensive.price):,}đ".replace(",", ".")
        return JsonResponse({
            "reply": f"Món có giá cao nhất hiện tại là **{most_expensive.name}** với giá **{price_str}**."
        })

    # 3. Tìm món theo tên khách nhắc tới (vd: burger, combo, gà, phô mai...)
    matched = [
        p for p in products
        if any(word in p.name.lower() for word in lower_q.split() if len(word) >= 2)
    ]
    if matched and not any(k in lower_q for k in ["menu", "thực đơn", "tất cả", "có những gì"]):
        items_str = ", ".join(
            f"{p.name} ({int(p.price):,}đ)".replace(",", ".") for p in matched[:6]
        )
        return JsonResponse({
            "reply": f"Các món phù hợp với yêu cầu của bạn: {items_str}."
        })

    # 4. Hỏi thực đơn / tất cả món
    if any(k in lower_q for k in ["menu", "thực đơn", "món", "có gì", "bán gì", "tất cả", "danh sách"]):
        all_items_str = ", ".join(
            f"{p.name} ({int(p.price):,}đ)".replace(",", ".") for p in products
        )
        return JsonResponse({
            "reply": f"Thực đơn của quán gồm: {all_items_str}."
        })

    return JsonResponse({
        "reply": "Xin lỗi, mình chưa hiểu ý bạn! Bạn có thể hỏi về thực đơn, món rẻ nhất, món đắt nhất hoặc tên món cụ thể nhé."
    })