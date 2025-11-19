from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='shop_home'),
    path("products/", views.products, name="products"),

    path('product/<int:id>/', views.product_detail, name='shop_product_detail'),

    # Cart
    path('cart/', views.view_cart, name='shop_cart'),
    path("add-to-cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),


    # Checkout
    path('checkout/', views.checkout, name='shop_checkout'),

    path("login/", views.login_view, name="login"),
    path('logout/', views.logout_view, name='logout'),
    path("signup/", views.signup_view, name="signup"),
    path("admin-login/", views.admin_login_view, name="admin_login"),

    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-products/products/", views.admin_products, name="admin_products"),
    path("dashboard/products/add/", views.admin_product_add, name="admin_product_add"),
    path("dashboard/products/edit/<int:id>/", views.admin_product_edit, name="admin_product_edit"),
    path("dashboard/products/delete/<int:id>/", views.admin_product_delete, name="admin_product_delete"),
    
    path("admin-orders/orders/", views.admin_orders, name="admin_orders"),
    path("admin-users/users/", views.admin_users, name="admin_users"),
]
