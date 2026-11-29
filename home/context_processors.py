def cart_count(request):
    count = 0
    # Lấy giỏ hàng từ session, nếu không có thì trả về dict trống
    cart = request.session.get('cart', {})
    
    # Duyệt qua từng món trong giỏ
    for item in cart.values():
        # Kiểm tra nếu item là dictionary và có key 'quantity'
        if isinstance(item, dict):
            count += item.get('quantity', 0)
            
    # Trả về biến cart_total để dùng ở TẤT CẢ các file HTML
    return {'cart_total': count}