from django.contrib import admin
from .models import Category, Product

admin.site.register(Category)
admin.site.register(Product)

from django.contrib import admin
from .models import Order, OrderItem

admin.site.register(Order)
admin.site.register(OrderItem)

from django.contrib import admin
from .models import Review # Nhập model Review bạn đã tạo

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    # Hiển thị các cột thông tin trong trang danh sách admin cho đẹp
    list_display = ('customer_name', 'rating', 'created_at')
    list_filter = ('rating',) # Bộ lọc theo số sao