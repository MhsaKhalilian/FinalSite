from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Profile, Category, Product, ComicSeries, Chapter, Page, 
    CoinPackage, UserCoins, ChapterAccess, ChapterPurchase, 
    Purchase, Comment, Order, Rating, Cart, CartItem
)

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'contact_email', 'is_admin', 'created_at']
    list_filter = ['is_admin', 'created_at']
    search_fields = ['user__username', 'contact_email', 'skills']
    readonly_fields = ['created_at', 'profile_pic_preview']
    
    def profile_pic_preview(self, obj):
        if obj.profile_pic:
            return format_html('<img src="{}" width="100" height="100" style="border-radius: 50%;" />', obj.profile_pic.url)
        return "بدون تصویر"
    profile_pic_preview.short_description = 'پیش‌نمایش تصویر پروفایل'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_active', 'stock', 'created_at']
    list_filter = ['category', 'is_active', 'is_digital', 'created_at']
    list_editable = ['price', 'is_active', 'stock']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'image_preview']
    
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" height="100" style="object-fit: cover;" />', obj.image.url)
        return "بدون تصویر"
    image_preview.short_description = 'پیش‌نمایش تصویر'

@admin.register(ComicSeries)
class ComicSeriesAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'author', 'views', 'rating', 'is_active', 'is_featured', 'created_at']
    list_filter = ['status', 'is_active', 'is_featured', 'created_at']
    list_editable = ['status', 'is_active', 'is_featured']
    search_fields = ['title', 'title_english', 'author', 'artist', 'genres']
    readonly_fields = ['views', 'total_rating', 'rating_count', 'created_at', 'updated_at', 'cover_preview']
    
    def cover_preview(self, obj):
        if obj.cover_image:
            return format_html('<img src="{}" width="150" height="200" style="object-fit: cover;" />', obj.cover_image.url)
        return "بدون کاور"
    cover_preview.short_description = 'پیش‌نمایش کاور'

class PageInline(admin.TabularInline):
    model = Page
    extra = 1
    readonly_fields = ['page_preview']
    
    def page_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="70" style="object-fit: cover;" />', obj.image.url)
        return "بدون تصویر"
    page_preview.short_description = 'پیش‌نمایش'

@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ['comic_series', 'chapter_number', 'title', 'pages_count', 'views', 'is_available', 'is_free', 'required_coins', 'uploaded_at']
    list_filter = ['is_available', 'is_free', 'uploaded_at', 'comic_series']
    list_editable = ['is_available', 'is_free', 'required_coins']
    search_fields = ['title', 'comic_series__title']
    readonly_fields = ['views', 'uploaded_at', 'created_at']
    inlines = [PageInline]

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['chapter', 'page_number', 'page_preview', 'created_at']
    list_filter = ['chapter__comic_series', 'created_at']
    search_fields = ['chapter__comic_series__title']
    readonly_fields = ['created_at', 'page_preview_large']
    
    def page_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="70" style="object-fit: cover;" />', obj.image.url)
        return "بدون تصویر"
    page_preview.short_description = 'پیش‌نمایش'
    
    def page_preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="200" height="280" style="object-fit: cover;" />', obj.image.url)
        return "بدون تصویر"
    page_preview_large.short_description = 'پیش‌نمایش بزرگ'

@admin.register(CoinPackage)
class CoinPackageAdmin(admin.ModelAdmin):
    list_display = ['name', 'coins', 'price', 'is_popular', 'is_active', 'created_at']
    list_editable = ['coins', 'price', 'is_popular', 'is_active']
    list_filter = ['is_active', 'is_popular', 'created_at']
    readonly_fields = ['created_at']

@admin.register(UserCoins)
class UserCoinsAdmin(admin.ModelAdmin):
    list_display = ['user', 'balance', 'total_earned', 'total_spent', 'last_updated']
    list_filter = ['last_updated']
    search_fields = ['user__username']
    readonly_fields = ['last_updated', 'created_at']

@admin.register(ChapterAccess)
class ChapterAccessAdmin(admin.ModelAdmin):
    list_display = ['user', 'chapter', 'accessed_at', 'is_completed', 'last_page_read']
    list_filter = ['is_completed', 'accessed_at']
    search_fields = ['user__username', 'chapter__comic_series__title']
    readonly_fields = ['accessed_at']

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ['user', 'package', 'coins_received', 'amount_paid', 'is_successful', 'created_at']
    list_filter = ['is_successful', 'created_at', 'package']
    search_fields = ['user__username', 'transaction_id']
    readonly_fields = ['created_at']

@admin.register(ChapterPurchase)
class ChapterPurchaseAdmin(admin.ModelAdmin):
    list_display = ['user', 'chapter', 'coins_spent', 'purchased_at']
    list_filter = ['purchased_at']
    search_fields = ['user__username', 'chapter__comic_series__title']
    readonly_fields = ['purchased_at']

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'comic', 'score', 'created_at']
    list_filter = ['score', 'created_at']
    search_fields = ['user__username', 'comic__title']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'comic_series', 'text_preview', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    list_editable = ['is_approved']
    search_fields = ['user__username', 'comic_series__title', 'text']
    readonly_fields = ['created_at']
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'متن نظر'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    list_editable = ['status']
    search_fields = ['user__username', 'product__name']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_price', 'created_at', 'updated_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product', 'quantity', 'total_price', 'added_at']
    list_filter = ['added_at']
    search_fields = ['cart__user__username', 'product__name']
    readonly_fields = ['added_at']
