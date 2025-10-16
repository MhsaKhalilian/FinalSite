from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(verbose_name="بیوگرافی")
    profile_pic = models.ImageField(upload_to='profile/', verbose_name="عکس پروفایل")
    skills = models.TextField(verbose_name="مهارت‌ها")
    contact_email = models.EmailField(verbose_name="ایمیل تماس")
    is_admin = models.BooleanField(default=False, verbose_name="ادمین")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"پروفایل {self.user.username}"

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    description = models.TextField(blank=True, verbose_name="توضیحات")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="دسته‌بندی")
    name = models.CharField(max_length=200, verbose_name="نام محصول")
    description = models.TextField(verbose_name="توضیحات")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت")
    image = models.ImageField(upload_to='products/', verbose_name="تصویر")
    digital_file = models.FileField(upload_to='products/files/', blank=True, null=True, verbose_name="فایل دیجیتال")
    is_digital = models.BooleanField(default=True, verbose_name="دیجیتال")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    stock = models.PositiveIntegerField(default=0, verbose_name="موجودی")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

class ComicSeries(models.Model):
    STATUS_CHOICES = [
        ('ongoing', 'در حال انتشار'),
        ('completed', 'کامل شده'),
        ('hiatus', 'متوقف شده'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="عنوان")
    title_english = models.CharField(max_length=200, blank=True, verbose_name="عنوان انگلیسی")
    description = models.TextField(verbose_name="توضیحات")
    cover_image = models.ImageField(upload_to='comics/covers/', verbose_name="کاور")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ongoing', verbose_name="وضعیت")
    author = models.CharField(max_length=100, verbose_name="نویسنده")
    artist = models.CharField(max_length=100, verbose_name="طراح")
    genres = models.CharField(max_length=200, verbose_name="ژانرها")
    views = models.PositiveIntegerField(default=0, verbose_name="بازدیدها")
    total_rating = models.IntegerField(default=0, verbose_name="مجموع امتیازها")
    rating_count = models.IntegerField(default=0, verbose_name="تعداد امتیازها")
    is_featured = models.BooleanField(default=False, verbose_name="ویژه")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    @property
    def rating(self):
        if self.rating_count > 0:
            return round(self.total_rating / self.rating_count, 1)
        return 0.0
    
    @property
    def chapters_count(self):
        return self.chapters.count()
    
    class Meta:
        verbose_name = "کمیک"
        verbose_name_plural = "کمیک‌ها"

class Chapter(models.Model):
    comic_series = models.ForeignKey(ComicSeries, on_delete=models.CASCADE, related_name='chapters', verbose_name="کمیک")
    chapter_number = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="شماره فصل")
    title = models.CharField(max_length=200, blank=True, verbose_name="عنوان فصل")
    pages_count = models.PositiveIntegerField(default=0, verbose_name="تعداد صفحات")
    views = models.PositiveIntegerField(default=0, verbose_name="بازدیدها")
    uploaded_at = models.DateTimeField(default=timezone.now, verbose_name="تاریخ آپلود")
    is_available = models.BooleanField(default=True, verbose_name="در دسترس")
    is_free = models.BooleanField(default=False, verbose_name="رایگان")
    required_coins = models.PositiveIntegerField(default=0, verbose_name="سکه مورد نیاز")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['chapter_number']
        verbose_name = "فصل"
        verbose_name_plural = "فصل‌ها"

    def __str__(self):
        return f"{self.comic_series.title} - فصل {self.chapter_number}"
    
    def can_user_access(self, user):
        """
        بررسی می‌کند آیا کاربر به این فصل دسترسی دارد یا نه
        """
       
        if self.is_free:
            return True
        
       
        if not user.is_authenticated:
            return False
        
       
        if ChapterPurchase.objects.filter(user=user, chapter=self).exists():
            return True
        
     
        user_coins, created = UserCoins.objects.get_or_create(user=user)
        has_enough_coins = user_coins.balance >= self.required_coins
        
        return has_enough_coins

class Page(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='pages', verbose_name="فصل")
    page_number = models.PositiveIntegerField(verbose_name="شماره صفحه")
    image = models.ImageField(upload_to='comics/pages/%Y/%m/%d/', verbose_name="تصویر")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['page_number']
        verbose_name = "صفحه"
        verbose_name_plural = "صفحات"

    def __str__(self):
        return f"{self.chapter} - صفحه {self.page_number}"

class CoinPackage(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام پکیج")
    coins = models.PositiveIntegerField(verbose_name="تعداد سکه")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت (تومان)")
    is_popular = models.BooleanField(default=False, verbose_name="پرفروش")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.coins} سکه"
    
    @property
    def price_per_coin(self):
        return round(self.price / self.coins, 2)
    
    class Meta:
        verbose_name = "پکیج سکه"
        verbose_name_plural = "پکیج‌های سکه"

class UserCoins(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='coins', verbose_name="کاربر")
    balance = models.PositiveIntegerField(default=0, verbose_name="موجودی سکه")
    total_earned = models.PositiveIntegerField(default=0, verbose_name="کل سکه‌های کسب شده")
    total_spent = models.PositiveIntegerField(default=0, verbose_name="کل سکه‌های خرج شده")
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.balance} سکه"
    
    class Meta:
        verbose_name = "موجودی سکه کاربر"
        verbose_name_plural = "موجودی‌های سکه کاربران"

class ChapterAccess(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chapter_accesses', verbose_name="کاربر")
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='accesses', verbose_name="فصل")
    accessed_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ دسترسی")
    is_completed = models.BooleanField(default=False, verbose_name="خوانده شده")
    last_page_read = models.PositiveIntegerField(default=0, verbose_name="آخرین صفحه خوانده شده")
    
    class Meta:
        unique_together = ['user', 'chapter']
        verbose_name = "دسترسی به فصل"
        verbose_name_plural = "دسترسی‌ها به فصل‌ها"
    
    def __str__(self):
        return f"{self.user.username} - {self.chapter}"

class Purchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases', verbose_name="کاربر")
    package = models.ForeignKey(CoinPackage, on_delete=models.CASCADE, verbose_name="پکیج")
    coins_received = models.PositiveIntegerField(verbose_name="سکه دریافتی")
    amount_paid = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="مبلغ پرداختی")
    transaction_id = models.CharField(max_length=100, blank=True, verbose_name="شناسه تراکنش")
    is_successful = models.BooleanField(default=False, verbose_name="موفق")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.coins_received} سکه"
    
    class Meta:
        verbose_name = "خرید سکه"
        verbose_name_plural = "خریدهای سکه"

class ChapterPurchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chapter_purchases', verbose_name="کاربر")
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, verbose_name="فصل")
    coins_spent = models.PositiveIntegerField(verbose_name="سکه خرج شده")
    purchased_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ خرید")
    
    class Meta:
        unique_together = ['user', 'chapter']
        verbose_name = "خرید فصل"
        verbose_name_plural = "خریدهای فصل"
    
    def __str__(self):
        return f"{self.user.username} - {self.chapter}"

class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings', verbose_name="کاربر")
    comic = models.ForeignKey(ComicSeries, on_delete=models.CASCADE, related_name='ratings', verbose_name="کمیک")
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name="امتیاز")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'comic']
        verbose_name = "امتیاز"
        verbose_name_plural = "امتیازها"
    
    def __str__(self):
        return f"{self.user.username} - {self.comic.title} - {self.score}"

class Comment(models.Model):
    comic_series = models.ForeignKey(ComicSeries, on_delete=models.CASCADE, related_name='comments', verbose_name="کمیک")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")
    text = models.TextField(verbose_name="متن نظر")
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True, verbose_name="تایید شده")
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "نظر"
        verbose_name_plural = "نظرات"
    
    def __str__(self):
        return f"{self.user.username} - {self.comic_series.title}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('shipped', 'ارسال شده'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name="کاربر")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول")
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")
    total_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت کل")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', verbose_name="وضعیت")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
    
    class Meta:
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart', verbose_name="کاربر")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"سبد خرید {self.user.username}"
    
    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())
    
    class Meta:
        verbose_name = "سبد خرید"
        verbose_name_plural = "سبدهای خرید"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name="سبد خرید")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="محصول", null=True, blank=True)
    coin_package = models.ForeignKey(CoinPackage, on_delete=models.CASCADE, verbose_name="پکیج سکه", null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")
    added_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.product:
            return f"{self.product.name} - {self.quantity}"
        else:
            return f"{self.coin_package.name} - {self.quantity}"
    
    @property
    def total_price(self):
        if self.product:
            return self.product.price * self.quantity
        else:
            return self.coin_package.price * self.quantity
    
    @property
    def item_type(self):
        return 'coin' if self.coin_package else 'product'