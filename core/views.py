from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib.auth.decorators import user_passes_test


# ---------------------------
# HOME PAGE
# ---------------------------
def home(request):
    return render(request, "core/home.html")

def products(request):
    all_products = Product.objects.all()
    return render(request, "core/products.html", {"products": all_products})

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, "core/product_detail.html", {"product": product})

def add_to_cart(request, product_id):
    cart = request.session.get("cart", {})

    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session["cart"] = cart

    return redirect("products")   # or redirect back

def view_cart(request):
    cart = request.session.get("cart", {})
    cart_items = []
    total_price = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * qty
        total_price += subtotal
        cart_items.append({
            "product": product,
            "quantity": qty,
            "subtotal": subtotal
        })

    return render(request, "core/cart.html", {
        "cart_items": cart_items,
        "total_price": total_price
    })

@login_required
def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        return redirect("shop_products")

    cart_items = []
    total_price = 0

    for product_id, qty in cart.items():
        product = Product.objects.get(id=product_id)
        subtotal = product.price * qty
        total_price += subtotal
        cart_items.append({
            "product": product,
            "quantity": qty,
            "subtotal": subtotal
        })

    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            total_price=total_price
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                quantity=item["quantity"],
                subtotal=item["subtotal"]
            )

        request.session["cart"] = {}  # Clear cart

        return redirect("shop_home")

    return render(request, "core/checkout.html", {
        "cart_items": cart_items,
        "total_price": total_price
    })



# ---------------------------
# USER SIGNUP
# ---------------------------
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if not username or not password or not confirm:
            messages.error(request, "All fields are required.")
            return redirect("signup")

        if password != confirm:
            messages.error(request, "Passwords do not match!")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("signup")

        User.objects.create_user(username=username, password=password)
        messages.success(request, "Account created successfully!")
        return redirect("login")

    return render(request, "core/signup.html")



# ---------------------------
# USER LOGIN
# ---------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(username=username, password=password)

        if user:
            login(request, user)
            return redirect("home")

        messages.error(request, "Invalid username or password.")
        return redirect("login")

    return render(request, "core/login.html")


def logout_view(request):
    logout(request)
    return redirect('home')
# ---------------------------
# ADMIN LOGIN
# ---------------------------
def admin_login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        admin_user = authenticate(username=username, password=password)

        if admin_user and admin_user.is_staff:
            login(request, admin_user)
            return redirect("admin_dashboard")  # later you create this

        messages.error(request, "Invalid admin credentials.")
        return redirect("admin_login")

    return render(request, "core/admin_login.html")

def admin_dashboard(request):
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()

    return render(request, "core/admin_dashboard.html", {
        "total_products": total_products,
        "total_orders": total_orders,
        "total_users": total_users,
    })

# Allow Only Admin Users
def admin_required(view_func):
    return user_passes_test(lambda u: u.is_staff)(view_func)

@admin_required
def admin_products(request):
    products = Product.objects.all().order_by('-id')
    return render(request, "core/admin_products.html", {
        "products": products
    })

def admin_product_add(request):
    if request.method == "POST":
        name = request.POST["name"]
        price = request.POST["price"]
        description = request.POST["description"]
        image = request.FILES.get("image")

        Product.objects.create(
            name=name,
            price=price,
            description=description,
            image=image
        )

        return redirect("admin_products")

    return render(request, "core/admin_product_form.html")
def admin_product_edit(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        product.name = request.POST["name"]
        product.price = request.POST["price"]
        product.description = request.POST["description"]

        if request.FILES.get("image"):
            product.image = request.FILES.get("image")

        product.save()
        return redirect("admin_products")

    return render(request, "core/admin_product_form.html", {"product": product})

def admin_product_delete(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect("admin_products")


@admin_required
def admin_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, "core/admin_orders.html", {
        "orders": orders
    })

@admin_required
def admin_users(request):
    users = User.objects.filter(is_staff=False).order_by('-id')
    return render(request, "core/admin_users.html", {
        "users": users
    })
