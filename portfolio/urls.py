from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
   
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('shop/', views.shop_view, name='shop'),
    path('shop/product/<int:product_id>/', views.product_detail_view, name='product_detail'),
    

    path('add-to-cart/<str:item_type>/<int:item_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
 
    path('shop/add-to-cart/<int:product_id>/', views.add_product_to_cart_view, name='add_product_to_cart_old'),
    

    path('comics/', views.comics_view, name='comics'),
    path('comics/<int:series_id>/', views.comic_detail_view, name='comic_detail'),
    path('comics/<int:series_id>/comment/', views.add_comment_view, name='add_comment'),
    path('comics/<int:series_id>/chapter/<int:chapter_id>/', views.chapter_view, name='chapter'),
    path('comics/<int:series_id>/rate/', views.rate_comic_view, name='rate_comic'),
    path('update-reading-progress/<int:chapter_id>/', views.update_reading_progress, name='update_reading_progress'),
    

    path('coins/shop/', views.coin_shop_view, name='coin_shop'),
    path('coins/purchase/<int:package_id>/', views.purchase_coins_view, name='purchase_coins'),
    path('coins/add-to-cart/<int:package_id>/', views.add_coins_to_cart_view, name='add_coins_to_cart'),
    path('chapter/purchase/<int:chapter_id>/', views.purchase_chapter_view, name='purchase_chapter'),
    
    path('search/', views.global_search_view, name='global_search'),
    
  
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    

    path('manage/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage/comics/', views.admin_comics_list, name='admin_comics_list'),
    path('manage/comics/add/', views.admin_comic_add, name='admin_comic_add'),
    path('manage/comics/edit/<int:comic_id>/', views.admin_comic_edit, name='admin_comic_edit'),
    path('manage/comics/delete/<int:comic_id>/', views.admin_comic_delete, name='admin_comic_delete'),
    
    path('manage/products/', views.admin_products_list, name='admin_products_list'),
    path('manage/products/add/', views.admin_product_add, name='admin_product_add'),
    path('manage/products/edit/<int:product_id>/', views.admin_product_edit, name='admin_product_edit'),
    path('manage/products/delete/<int:product_id>/', views.admin_product_delete, name='admin_product_delete'),
    
    path('manage/orders/', views.admin_orders_list, name='admin_orders_list'),
    path('manage/orders/update/<int:order_id>/', views.admin_order_update, name='admin_order_update'),
    
    path('manage/users/', views.admin_users_list, name='admin_users_list'),
    
    path('manage/comics/<int:comic_id>/chapters/', views.admin_chapters_list, name='admin_chapters_list'),
    path('manage/comics/<int:comic_id>/chapters/add/', views.admin_chapter_add, name='admin_chapter_add'),
    path('manage/comics/<int:comic_id>/chapters/edit/<int:chapter_id>/', views.admin_chapter_edit, name='admin_chapter_edit'),
    path('manage/comics/<int:comic_id>/chapters/delete/<int:chapter_id>/', views.admin_chapter_delete, name='admin_chapter_delete'),
    path('manage/comics/<int:comic_id>/chapters/<int:chapter_id>/access/', views.admin_chapter_access, name='admin_chapter_access'),
    path('manage/comics/<int:comic_id>/chapters/<int:chapter_id>/pages/', views.admin_chapter_pages, name='admin_chapter_pages'),
    path('manage/comics/<int:comic_id>/chapters/<int:chapter_id>/pages/delete/<int:page_id>/', views.admin_page_delete, name='admin_page_delete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)