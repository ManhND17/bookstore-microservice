import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
import requests

# ==========================================
# KHAI BÁO URL CỦA CÁC MICROSERVICES
# ==========================================
BOOK_SERVICE_URL = "http://book-service:8000" 
CART_SERVICE_URL = "http://cart-service:8000" 
CUSTOMER_SERVICE_URL = "http://customer-service:8000"
ORDER_SERVICE_URL = "http://order-service:8000"
VOUCHER_SERVICE_URL = "http://voucher-service:8000"
STAFF_SERVICE_URL = "http://staff-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"
PAY_SERVICE_URL = "http://pay-service:8000"
COMMENT_SERVICE_URL = "http://comment-rate-service:8000"

# ==========================================
# CÁC HÀM TIỆN ÍCH (HELPER)
# ==========================================
def get_book_dict():
    """Lấy danh sách toàn bộ sách từ Book Service và biến thành Dictionary để tra cứu nhanh"""
    try:
        r = requests.get(f"{BOOK_SERVICE_URL}/books/")
        if r.status_code == 200:
            return {book['id']: book for book in r.json()}
    except:
        pass
    return {}

# ==========================================
# --- GÓC DÀNH CHO KHÁCH HÀNG (CUSTOMER) ---
# ==========================================

def book_list(request): 
    r = requests.get(f"{BOOK_SERVICE_URL}/books/") 
    return render(request, "books.html", {"books": r.json()}) 

def view_cart(request, customer_id): 
    r = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/") 
    return render(request, "cart.html", {"items": r.json()}) 

def register_view(request):
    if request.method == "POST":
        raw_name = request.POST.get("name", "").strip()
        name_parts = raw_name.split(" ")
        
        first_name = name_parts[-1] if name_parts else ""
        last_name = name_parts[0] if len(name_parts) > 1 else ""
        middle_name = " ".join(name_parts[1:-1]) if len(name_parts) > 2 else ""

        data = {
            "username": request.POST.get("username"),
            "email": request.POST.get("email"),
            "password": request.POST.get("password"),
            "full_name": {
                "first_name": first_name,
                "last_name": last_name,
                "middle_name": middle_name
            }
        }
        
        r = requests.post(f"{CUSTOMER_SERVICE_URL}/customers/", json=data)
        if r.status_code in [200, 201]:
            return redirect('/login/')
        else:
            return render(request, "register.html", {"error": "Lỗi đăng ký! Có thể email/username đã tồn tại."})
    return render(request, "register.html")

def login_view(request):
    if request.method == "POST":
        data = {
            "email": request.POST.get("email"),
            "password": request.POST.get("password")
        }
        r = requests.post(f"{CUSTOMER_SERVICE_URL}/login/", json=data)
        
        if r.status_code == 200:
            user_data = r.json()
            request.session['customer_id'] = user_data['id']
            request.session['customer_name'] = user_data['name']
            return redirect('/books/') 
        else:
            return render(request, "login.html", {"error": "Sai email hoặc mật khẩu"})
            
    return render(request, "login.html")

def logout_view(request):
    request.session.flush()
    return redirect('/login/')

def add_to_cart(request, book_id):
    if 'customer_id' not in request.session:
        return redirect('/login/') 
        
    data = {
        "customer_id": request.session['customer_id'],
        "book_id": book_id,
        "quantity": 1
    }
    requests.post(f"{CART_SERVICE_URL}/cart-items/", json=data)
    return redirect('/books/')

def my_cart(request):
    if 'customer_id' not in request.session:
        return redirect('/login/')
        
    customer_id = request.session['customer_id']
    
    r_cart = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/")
    cart_items = r_cart.json() if r_cart.status_code == 200 else []
    
    book_dict = get_book_dict()
    enriched_items = []
    total_cart_price = 0
    
    for item in cart_items:
        book_id = item["book_id"]
        quantity = item["quantity"]
        
        if book_id in book_dict:
            book_info = book_dict[book_id]
            unit_price = float(book_info["price"])
            total_item_price = unit_price * quantity
            total_cart_price += total_item_price
            
            enriched_items.append({
                "book_id": book_id,
                "title": book_info["title"],
                "price": unit_price,
                "quantity": quantity,
                "total_price": total_item_price
            })
    
    return render(request, "cart.html", {
        "items": enriched_items,
        "total_cart_price": total_cart_price
    })

def checkout_view(request):
    if 'customer_id' not in request.session:
        return redirect('/login/')
        
    customer_id = request.session['customer_id']
    
    r_cart = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/")
    cart_items = r_cart.json() if r_cart.status_code == 200 else []
    book_dict = get_book_dict()
    
    total_amount = 0
    enriched_items = [] 
    
    for item in cart_items:
        if item["book_id"] in book_dict:
            b_info = book_dict[item["book_id"]]
            price = float(b_info["price"])
            
            total_p = round(price * item["quantity"], 2) 
            total_amount += total_p
            
            enriched_items.append({
                "title": b_info["title"],
                "quantity": item["quantity"],
                "total_price": total_p
            })

    if total_amount == 0:
        return redirect('/my-cart/') 

    total_amount = round(total_amount, 2)
    return render(request, "checkout.html", {"total_amount": total_amount, "items": enriched_items})

def process_checkout(request):
    if request.method == "POST":
        if 'customer_id' not in request.session:
            return redirect('/login/')
            
        customer_id = request.session['customer_id']
        address = request.POST.get('address')
        voucher_code = request.POST.get('voucher_code') 
        base_amount = float(request.POST.get('total_amount', 0))
        payment_method = request.POST.get('payment_method', 'cod') 
        
        r_cart = requests.get(f"{CART_SERVICE_URL}/carts/{customer_id}/")
        cart_items = r_cart.json() if r_cart.status_code == 200 else []
        book_dict = get_book_dict()

        order_items_payload = []
        for item in cart_items:
            b_id = item["book_id"]
            if b_id in book_dict:
                order_items_payload.append({
                    "book_id": b_id,
                    "quantity": item["quantity"],
                    "price": round(float(book_dict[b_id]["price"]), 2) 
                })

        discount_amount = 0
        applied_voucher = None

        if voucher_code:
            v_resp = requests.post(f"{VOUCHER_SERVICE_URL}/apply-voucher/", json={
                "code": voucher_code,
                "order_value": base_amount
            })
            if v_resp.status_code == 200:
                v_data = v_resp.json()
                if v_data.get('valid'):
                    discount_amount = float(v_data.get('discount_amount', 0))
                    applied_voucher = voucher_code

        final_amount = round(base_amount - discount_amount, 2)

        order_data = {
            "customer_id": customer_id,
            "total_amount": final_amount,
            "discount_amount": round(discount_amount, 2),
            "voucher_code": applied_voucher,
            "address": address,
            "status": "Chờ xác nhận", 
            "items": order_items_payload 
        }
        
        # 1. Gọi Order Service tạo đơn
        r = requests.post(f"{ORDER_SERVICE_URL}/create-order/", json=order_data)
        
        if r.status_code == 201:
            order_id = r.json().get('id')
            
            # 2. Gọi Ship Service tạo Vận đơn
            try:
                requests.post(f"{SHIP_SERVICE_URL}/create/", json={
                    "order_id": order_id,
                    "carrier": "Hỏa tốc 24h" 
                }, timeout=3)
            except Exception as e:
                print(f"Lỗi khi gọi Ship Service: {e}")
                
            # 3. Gọi Pay Service tạo dữ liệu Thanh toán
            try:
                pay_data = {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "amount": final_amount,
                    "payment_method": payment_method,
                    "status": "Pending" if payment_method == 'cod' else "Chờ thanh toán VNPay" 
                }
                requests.post(f"{PAY_SERVICE_URL}/create-payment/", json=pay_data, timeout=3)
            except Exception as e:
                print(f"Lỗi khi gọi Pay Service: {e}")
            
            # 4. Dọn giỏ hàng & chuyển hướng
            requests.delete(f"{CART_SERVICE_URL}/carts/{customer_id}/clear/")
            return redirect('/my-orders/')
        else:
            return render(request, "checkout.html", {
                "success": False,
                "error": "Có lỗi xảy ra khi tạo đơn hàng! Vui lòng thử lại.",
                "total_amount": base_amount
            })
            
    return redirect('/my-cart/')

def my_orders_view(request):
    if 'customer_id' not in request.session:
        return redirect('/login/')
    
    customer_id = request.session['customer_id']
    try:
        r = requests.get(f"{ORDER_SERVICE_URL}/orders/customer/{customer_id}/")
        orders = r.json() if r.status_code == 200 else []
    except:
        orders = []
        
    book_dict = get_book_dict()
    for order in orders:
        for item in order.get('items', []):
            b_info = book_dict.get(item['book_id'])
            item['book_title'] = b_info['title'] if b_info else f"Sách ID {item['book_id']}"
            
        # Lấy thông tin Ship
        try:
            r_ship = requests.get(f"{SHIP_SERVICE_URL}/info/{order['id']}/", timeout=2)
            if r_ship.status_code == 200:
                order['shipment'] = r_ship.json()
        except:
            order['shipment'] = None

    return render(request, "my_orders.html", {"orders": orders})

def order_detail_view(request, order_id):
    if 'customer_id' not in request.session:
        return redirect('/login/')

    try:
        r_order = requests.get(f"{ORDER_SERVICE_URL}/orders-all/") 
        orders = r_order.json() if r_order.status_code == 200 else []
    except:
        orders = []
        
    order = next((o for o in orders if o['id'] == order_id), None)
    if not order:
        return render(request, "404.html", {"message": "Không tìm thấy đơn hàng"})

    book_dict = get_book_dict()
    for item in order.get('items', []):
        b_info = book_dict.get(item['book_id'])
        item['book_title'] = b_info['title'] if b_info else f"Sách ID {item['book_id']}"

    # Lấy thông tin vận chuyển
    try:
        r_ship = requests.get(f"{SHIP_SERVICE_URL}/info/{order_id}/", timeout=2)
        order['shipment'] = r_ship.json() if r_ship.status_code == 200 else None
    except:
        order['shipment'] = None
        
    # Lấy thông tin thanh toán (Từ Pay Service)
    try:
        r_pay = requests.get(f"{PAY_SERVICE_URL}/payment-info/{order_id}/", timeout=2)
        order['payment'] = r_pay.json() if r_pay.status_code == 200 else None
    except:
        order['payment'] = None

    return render(request, "order_detail.html", {"order": order})

def add_review_view(request):
    if request.method == "POST" and 'customer_id' in request.session:
        data = {
            "book_id": request.POST.get("book_id"),
            "customer_id": request.session['customer_id'],
            "customer_name": request.session.get('customer_name', 'Khách hàng'),
            "rating": request.POST.get("rating"),
            "comment": request.POST.get("comment"),
        }
        try:
            requests.post(f"{COMMENT_SERVICE_URL}/add-review/", json=data, timeout=3)
        except Exception as e:
            print("Lỗi khi thêm Đánh giá:", e)
            
    return redirect(request.META.get('HTTP_REFERER', '/my-orders/'))

# ==========================================
# --- GÓC DÀNH CHO NHÂN VIÊN (STAFF) ---
# ==========================================

def staff_login_view(request):
    if request.method == "POST":
        r = requests.post(f"{STAFF_SERVICE_URL}/staff-login/", json=request.POST)
        if r.status_code == 200:
            data = r.json()
            request.session['staff_id'] = data['id']
            request.session['staff_name'] = data['name']
            return redirect('/staff/dashboard/')
        return render(request, "staff_login.html", {"error": "Sai tài khoản hoặc mật khẩu!"})
    return render(request, "staff_login.html")

def staff_logout_view(request):
    if 'staff_id' in request.session:
        del request.session['staff_id']
        del request.session['staff_name']
    return redirect('/staff/login/')

def staff_dashboard(request):
    if 'staff_id' not in request.session:
        return redirect('/staff/login/')

    r_books = requests.get(f"{BOOK_SERVICE_URL}/books/")
    books = r_books.json() if r_books.status_code == 200 else []
    
    r_cat = requests.get(f"{BOOK_SERVICE_URL}/categories/")
    categories = r_cat.json() if r_cat.status_code == 200 else []
    
    r_pub = requests.get(f"{BOOK_SERVICE_URL}/publishers/")
    publishers = r_pub.json() if r_pub.status_code == 200 else []

    r_vouchers = requests.get(f"{VOUCHER_SERVICE_URL}/vouchers/")
    vouchers = r_vouchers.json() if r_vouchers.status_code == 200 else []

    return render(request, "staff_dashboard.html", {
        "books": books, 
        "categories": categories, 
        "publishers": publishers,
        "vouchers": vouchers,
        "staff_name": request.session.get('staff_name')
    })

def add_book_view(request):
    if request.method == "POST" and 'staff_id' in request.session:
        data = {
            "title": request.POST.get("title"),
            "author": request.POST.get("author"),
            "price": request.POST.get("price"),
            "stock": request.POST.get("stock"),
            "category": request.POST.get("category") or None,
            "publisher": request.POST.get("publisher") or None,
        }
        requests.post(f"{BOOK_SERVICE_URL}/books/", json=data)
    return redirect('/staff/dashboard/')

def update_price_view(request, book_id):
    if request.method == "POST" and 'staff_id' in request.session:
        new_price = request.POST.get('new_price')
        requests.put(f"{BOOK_SERVICE_URL}/books/{book_id}/", json={"price": new_price})
    return redirect('/staff/dashboard/')

def delete_book_view(request, book_id):
    if 'staff_id' in request.session:
        requests.delete(f"{BOOK_SERVICE_URL}/books/{book_id}/")
    return redirect('/staff/dashboard/')

def add_voucher_view(request):
    if request.method == "POST" and 'staff_id' in request.session:
        data = {
            "code": request.POST.get("code"),
            "discount_percent": request.POST.get("discount_percent") or 0,
            "discount_amount": request.POST.get("discount_amount") or 0,
            "min_order_value": request.POST.get("min_order_value") or 0,
            "expiry_date": request.POST.get("expiry_date"),
        }
        requests.post(f"{VOUCHER_SERVICE_URL}/vouchers/", json=data)
    return redirect('/staff/dashboard/')

def check_voucher_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            code = data.get('code', '').strip()
            order_value = float(data.get('order_value', 0))

            r = requests.post(f"{VOUCHER_SERVICE_URL}/apply-voucher/", json={
                "code": code,
                "order_value": order_value
            })
            
            return JsonResponse(r.json(), status=r.status_code)
            
        except Exception as e:
            return JsonResponse({"valid": False, "message": f"Lỗi hệ thống: {str(e)}"}, status=400)
            
    return JsonResponse({"error": "Invalid request"}, status=400)

def staff_orders_management(request):
    if 'staff_id' not in request.session: 
        return redirect('/staff/login/')
    try:
        r = requests.get(f"{ORDER_SERVICE_URL}/orders-all/") 
        orders = r.json() if r.status_code == 200 else []
    except:
        orders = []
        
    book_dict = get_book_dict()
    for order in orders:
        for item in order.get('items', []):
            b_info = book_dict.get(item['book_id'])
            item['book_title'] = b_info['title'] if b_info else f"Sách ID {item['book_id']}"
            
        try:
            r_ship = requests.get(f"{SHIP_SERVICE_URL}/info/{order['id']}/", timeout=2)
            if r_ship.status_code == 200:
                order['shipment'] = r_ship.json()
        except:
            order['shipment'] = None
            
    return render(request, "staff_orders.html", {"orders": orders})

def ship_order(request, order_id):
    if request.method == "POST" and 'staff_id' in request.session:
        order_status = request.POST.get('order_status')
        ship_status = request.POST.get('ship_status')

        if order_status:
            requests.put(f"{ORDER_SERVICE_URL}/update-status/{order_id}/", json={"status": order_status})
        
        if ship_status:
            try:
                requests.put(f"{SHIP_SERVICE_URL}/update/{order_id}/", json={"status": ship_status})
            except Exception as e:
                print("Lỗi khi update Ship:", e)
                
    return redirect('/staff/orders/')

def add_review_view(request):
    if request.method == "POST" and 'customer_id' in request.session:
        data = {
            "book_id": request.POST.get("book_id"),
            "customer_id": request.session['customer_id'],
            "customer_name": request.session.get('customer_name', 'Khách hàng'),
            "rating": request.POST.get("rating"),
            "comment": request.POST.get("comment"),
        }
        try:
            requests.post(f"{COMMENT_SERVICE_URL}/add/", json=data, timeout=3)
        except Exception as e:
            print("Lỗi khi gọi Comment Service:", e)
            
    # Xong việc thì F5 lại trang Chi tiết đơn hàng
    return redirect(request.META.get('HTTP_REFERER', '/my-orders/'))