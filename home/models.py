from django.db import models
from django.contrib.auth.models import User


# DANH MỤC
class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# SẢN PHẨM
class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.IntegerField()
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


# ĐƠN HÀNG
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Chờ xử lý'),
        ('approved', 'Đã duyệt'),
        ('rejected', 'Từ chối'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Đơn hàng {self.id}"


# CHI TIẾT ĐƠN HÀNG
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


# BÌNH LUẬN
class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
    
from django.db import models

# --- MODEL ĐƠN HÀNG HỢP NHẤT ---
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Chờ xử lý'),
        ('approved', 'Đã duyệt'),
        ('rejected', 'Từ chối'),
        ('completed', 'Hoàn thành'),
    ]

    # Thông tin khách hàng
    customer_name = models.CharField(max_length=255, verbose_name="Tên khách hàng")
    phone = models.CharField(max_length=20, verbose_name="Số điện thoại")
    address = models.TextField(verbose_name="Địa chỉ giao hàng")
    
    # Dữ liệu cho Thống kê (Dùng FloatField hoặc DecimalField cho tiền tệ)
    total_amount = models.FloatField(default=0, verbose_name="Tổng tiền đơn hàng")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Trạng thái")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày đặt")

    class Meta:
        verbose_name = "Đơn hàng"
        verbose_name_plural = "Danh sách Đơn hàng"

    def __str__(self):
        return f"Đơn hàng #{self.id} - {self.customer_name}"


# --- CHI TIẾT ĐƠN HÀNG ---
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE) # Kết nối trực tiếp với bảng Product
    product_name = models.CharField(max_length=255) # Lưu tên để dự phòng khi xóa Product
    quantity = models.IntegerField(default=1)
    price = models.FloatField() 

    def __str__(self):
        return f"{self.product_name} (x{self.quantity})"
    
from django.db import models

class Review(models.Model):
    customer_name = models.CharField(max_length=100)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    # Thêm trường ảnh ở đây
    image = models.ImageField(upload_to='reviews/', null=True, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)