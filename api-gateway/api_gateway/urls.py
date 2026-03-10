from django.contrib import admin
from django.urls import path
from app.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ================================
    # KHU VỰC KHÁCH HÀNG (CUSTOMER)
    # ================================
    path('books/', book_list),
    path('cart/<int:customer_id>/', view_cart),
    path('register/', register_view),
    path('login/', login_view),
    path('logout/', logout_view),
    path('add-to-cart/<int:book_id>/', add_to_cart),
    path('my-cart/', my_cart),
    path('checkout/', checkout_view),
    path('process-checkout/', process_checkout),
    path('check-voucher-api/', check_voucher_api),
    path('my-orders/', my_orders_view), # Trang xem lịch sử đơn hàng
    path('order-detail/<int:order_id>/', order_detail_view),
    # ================================
    # KHU VỰC NHÂN VIÊN (STAFF)
    # ================================
    path('staff/login/', staff_login_view),
    path('staff/logout/', staff_logout_view),
    path('staff/dashboard/', staff_dashboard),
    path('staff/add-book/', add_book_view),
    path('staff/update-price/<int:book_id>/', update_price_view),
    path('staff/delete-book/<int:book_id>/', delete_book_view),
    path('staff/add-voucher/', add_voucher_view),
    path('staff/orders/', staff_orders_management), # Trang quản lý đơn hàng
    path('staff/ship-order/<int:order_id>/', ship_order), # Nút bấm chuyển trạng thái
    
    path('add-review/', add_review_view)
]