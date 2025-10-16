from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.forms import ModelForm, inlineformset_factory
from django.http import JsonResponse
from .models import Profile, Product, Category, ComicSeries, Chapter, Page, CoinPackage, UserCoins, ChapterAccess, ChapterPurchase, Purchase, Comment, Order, Rating, Cart, CartItem
from django.contrib.auth.models import User

# ===== UTILITY FUNCTIONS =====

def is_admin(user):
    try:
        profile = Profile.objects.first()
        return user.is_authenticated and (user.is_superuser or (profile and profile.is_admin and user.email == profile.contact_email))
    except:
        return user.is_authenticated and user.is_superuser

# ===== FORM CLASSES =====

class ComicSeriesForm(ModelForm):
    class Meta:
        model = ComicSeries
        fields = ['title', 'title_english', 'description', 'cover_image', 'status', 'author', 'artist', 'genres', 'is_featured', 'is_active']

class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'price', 'image', 'digital_file', 'is_digital', 'is_active', 'stock']

class ChapterForm(ModelForm):
    class Meta:
        model = Chapter
        fields = ['chapter_number', 'title', 'is_available', 'is_free', 'required_coins']

class ChapterAccessForm(ModelForm):
    class Meta:
        model = Chapter
        fields = ['is_free', 'required_coins']

PageFormSet = inlineformset_factory(Chapter, Page, fields=('page_number', 'image'), extra=1, can_delete=True)

# ===== PUBLIC VIEWS =====

def home_view(request):
    profile = Profile.objects.first()
    featured_comics = ComicSeries.objects.filter(is_featured=True, is_active=True)[:6]
    latest_products = Product.objects.filter(is_active=True)[:4]
    
    
    search_query = request.GET.get('q')
    if search_query:
        return redirect(f'/search/?q={search_query}')
    
    return render(request, 'home.html', {
        'profile': profile,
        'featured_comics': featured_comics,
        'latest_products': latest_products
    })



def about_view(request):
    profile = Profile.objects.first()
    return render(request, 'about.html', {'profile': profile})



def shop_view(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    search_query = request.GET.get('search')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    return render(request, 'shop.html', {
        'products': products,
        'categories': categories
    })



def product_detail_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    return render(request, 'product_detail.html', {'product': product})



def comics_view(request):
    series = ComicSeries.objects.filter(is_active=True).annotate(
        total_chapters=Count('chapters')
    ).order_by('-created_at')
    
    status = request.GET.get('status')
    search_query = request.GET.get('search')
    
    if status:
        series = series.filter(status=status)
    
    if search_query:
        series = series.filter(
            Q(title__icontains=search_query) | 
            Q(title_english__icontains=search_query) |
            Q(author__icontains=search_query)
        )
    
    return render(request, 'comics.html', {
        'series': series,
        'current_status': status
    })



def comic_detail_view(request, series_id):
    comic_series = get_object_or_404(ComicSeries, id=series_id, is_active=True)
    
    comic_series.views += 1
    comic_series.save()
    
    chapters = comic_series.chapters.filter(is_available=True).order_by('chapter_number')
    comments = comic_series.comments.filter(is_approved=True).order_by('-created_at')
    
  
    chapter_status = {}
   
    purchased_chapters = []
    
    if request.user.is_authenticated:
     
        accessed_chapters = ChapterAccess.objects.filter(
            user=request.user, 
            chapter__in=chapters
        )
        
        for access in accessed_chapters:
            chapter_status[access.chapter.id] = {
                'accessed': True,
                'completed': access.is_completed
            }
        
       
        user_purchases = ChapterPurchase.objects.filter(
            user=request.user,
            chapter__in=chapters
        )
        purchased_chapters = [purchase.chapter.id for purchase in user_purchases]
    
    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = Rating.objects.get(user=request.user, comic=comic_series).score
        except Rating.DoesNotExist:
            pass
    
    return render(request, 'comic_detail.html', {
        'comic': comic_series,
        'chapters': chapters,
        'comments': comments,
        'chapter_status': chapter_status,
        'purchased_chapters': purchased_chapters,
        'user_rating': user_rating,
        'user': request.user
    })



def chapter_view(request, series_id, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series_id=series_id, is_available=True)
    
    if not request.user.is_authenticated:
        return render(request, 'chapter_locked.html', {
            'chapter': chapter,
            'login_required': True
        })
    
    if not chapter.can_user_access(request.user):
        user_coins, created = UserCoins.objects.get_or_create(user=request.user)
        
        return render(request, 'chapter_locked.html', {
            'chapter': chapter,
            'user_coins': user_coins,
            'login_required': False
        })
    
    chapter.views += 1
    chapter.save()
    
    access, created = ChapterAccess.objects.get_or_create(
        user=request.user,
        chapter=chapter
    )
    
    pages = chapter.pages.all().order_by('page_number')
    
    all_chapters = list(Chapter.objects.filter(
        comic_series_id=series_id, 
        is_available=True
    ).order_by('chapter_number'))
    
    current_index = None
    for i, chap in enumerate(all_chapters):
        if chap.id == chapter.id:
            current_index = i
            break
    
    prev_chapter = all_chapters[current_index - 1] if current_index is not None and current_index > 0 else None
    next_chapter = all_chapters[current_index + 1] if current_index is not None and current_index < len(all_chapters) - 1 else None
    
    return render(request, 'chapter.html', {
        'chapter': chapter,
        'pages': pages,
        'prev_chapter': prev_chapter,
        'next_chapter': next_chapter,
        'current_page': access.last_page_read or 1
    })




def global_search_view(request):
    search_query = request.GET.get('q', '').strip()
    
    if not search_query:
        messages.info(request, 'لطفاً چیزی برای جستجو وارد کنید.')
        return redirect('home')
    
  
    comics_results = ComicSeries.objects.filter(
        Q(title__icontains=search_query) | 
        Q(title_english__icontains=search_query) |
        Q(author__icontains=search_query) |
        Q(artist__icontains=search_query) |
        Q(genres__icontains=search_query),
        is_active=True
    )[:12]  
    
    
    products_results = Product.objects.filter(
        Q(name__icontains=search_query) | 
        Q(description__icontains=search_query),
        is_active=True
    )[:12]  
    
    
    categories_results = Category.objects.filter(
        Q(name__icontains=search_query) |
        Q(description__icontains=search_query)
    )[:6]  
    
    context = {
        'search_query': search_query,
        'comics_results': comics_results,
        'products_results': products_results,
        'categories_results': categories_results,
        'comics_count': comics_results.count(),
        'products_count': products_results.count(),
        'categories_count': categories_results.count(),
        'total_results': comics_results.count() + products_results.count() + categories_results.count()
    }
    
    return render(request, 'search_results.html', context)




# ===== AUTHENTICATION VIEWS =====

def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')
        
        if not username or not email or not password1:
            messages.error(request, 'لطفاً تمام فیلدها را پر کنید.')
            return render(request, 'signup.html')
        
        if password1 != password2:
            messages.error(request, 'رمز عبور و تکرار آن مطابقت ندارند.')
            return render(request, 'signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'این نام کاربری قبلاً ثبت شده است.')
            return render(request, 'signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'این ایمیل قبلاً ثبت شده است.')
            return render(request, 'signup.html')
        
        try:
            user = User.objects.create_user(username=username, email=email, password=password1)
            UserCoins.objects.create(user=user, balance=100)
            Cart.objects.create(user=user)
            login(request, user)
            messages.success(request, 'ثبت نام با موفقیت انجام شد! ۱۰۰ سکه رایگان به شما هدیه داده شد.')
            return redirect('home')
        except Exception as e:
            messages.error(request, 'خطا در ثبت نام. لطفاً مجدداً تلاش کنید.')
            return render(request, 'signup.html')
    
    return render(request, 'signup.html')




def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'خوش آمدید {username}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'نام کاربری یا رمز عبور نادرست است.')
    
    return render(request, 'login.html')




def logout_view(request):
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید.')
    return redirect('home')




# ===== USER-SPECIFIC VIEWS =====

@login_required(login_url='/login/')
def coin_shop_view(request):
    packages = CoinPackage.objects.filter(is_active=True).order_by('price')
    user_coins, created = UserCoins.objects.get_or_create(user=request.user)
    
    return render(request, 'coin_shop.html', {
        'packages': packages,
        'user_coins': user_coins
    })




@login_required(login_url='/login/')
def purchase_coins_view(request, package_id):
    package = get_object_or_404(CoinPackage, id=package_id, is_active=True)
    
    with transaction.atomic():
        user_coins, created = UserCoins.objects.get_or_create(user=request.user)
        user_coins.balance += package.coins
        user_coins.total_earned += package.coins
        user_coins.save()
        
        Purchase.objects.create(
            user=request.user,
            package=package,
            coins_received=package.coins,
            amount_paid=package.price,
            transaction_id=f"TEMP_{request.user.id}_{package.id}",
            is_successful=True
        )
    
    messages.success(request, f'✅ {package.coins} سکه با موفقیت خریداری شد!')
    return redirect('coin_shop')




@login_required(login_url='/login/')
def purchase_chapter_view(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id, is_available=True)
    
   
    if ChapterPurchase.objects.filter(user=request.user, chapter=chapter).exists():
        messages.info(request, 'شما قبلاً این فصل را خریداری کرده‌اید!')
        return redirect('chapter', series_id=chapter.comic_series.id, chapter_id=chapter.id)
    
    user_coins, created = UserCoins.objects.get_or_create(user=request.user)
    
    if user_coins.balance < chapter.required_coins:
        messages.error(request, f'❌ موجودی سکه شما کافی نیست! نیاز: {chapter.required_coins} سکه، موجودی: {user_coins.balance} سکه')
        return redirect('coin_shop')
    
    try:
        with transaction.atomic():
            
            user_coins.balance -= chapter.required_coins
            user_coins.total_spent += chapter.required_coins
            user_coins.save()
            
          
            ChapterPurchase.objects.create(
                user=request.user,
                chapter=chapter,
                coins_spent=chapter.required_coins
            )
            
        messages.success(request, f'✅ فصل {chapter.chapter_number} با موفقیت خریداری شد! {chapter.required_coins} سکه از حساب شما کسر شد.')
        return redirect('chapter', series_id=chapter.comic_series.id, chapter_id=chapter.id)
    
    except Exception as e:
        messages.error(request, f'❌ خطا در خرید فصل: {str(e)}')
        return redirect('comic_detail', series_id=chapter.comic_series.id)




@login_required(login_url='/login/')
def rate_comic_view(request, series_id):
    comic_series = get_object_or_404(ComicSeries, id=series_id)
    
    if request.method == 'POST':
        score = int(request.POST.get('score', 0))
        
        if 1 <= score <= 5:
            existing_rating = Rating.objects.filter(user=request.user, comic=comic_series).first()
            
            with transaction.atomic():
                if existing_rating:
                    comic_series.total_rating = comic_series.total_rating - existing_rating.score + score
                    existing_rating.score = score
                    existing_rating.save()
                else:
                    comic_series.total_rating += score
                    comic_series.rating_count += 1
                    Rating.objects.create(user=request.user, comic=comic_series, score=score)
                
                comic_series.save()
            
            messages.success(request, 'امتیاز شما ثبت شد!')
            return JsonResponse({'success': True, 'new_rating': comic_series.rating})
    
    return JsonResponse({'success': False})




@login_required(login_url='/login/')
def add_comment_view(request, series_id):
    comic_series = get_object_or_404(ComicSeries, id=series_id)
    
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Comment.objects.create(
                comic_series=comic_series,
                user=request.user,
                text=text
            )
            messages.success(request, 'نظر شما با موفقیت ثبت شد!')
    
    return redirect('comic_detail', series_id=series_id)




@login_required(login_url='/login/')
def update_reading_progress(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id)
    page_number = int(request.POST.get('page_number', 1))
    
    access, created = ChapterAccess.objects.get_or_create(
        user=request.user,
        chapter=chapter
    )
    
    access.last_page_read = page_number
    if page_number >= chapter.pages_count:
        access.is_completed = True
    access.save()
    
    return JsonResponse({'success': True})




# ===== CART VIEWS =====


@login_required(login_url='/login/')
def add_to_cart_view(request, item_type, item_id):
    """
    ویو عمومی برای افزودن هر نوع آیتم به سبد خرید
    """
    
    if item_type == 'product':
        item = get_object_or_404(Product, id=item_id, is_active=True)
    elif item_type == 'coin':
        item = get_object_or_404(CoinPackage, id=item_id, is_active=True)
    else:
        messages.error(request, 'نوع آیتم نامعتبر است!')
        return redirect('shop')
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        if item_type == 'product':
           
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=item,
                defaults={'quantity': quantity}
            )
            item_name = item.name
            redirect_url = 'shop'
        else:
          
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                coin_package=item,
                defaults={'quantity': quantity}
            )
            item_name = item.name
            redirect_url = 'coin_shop'
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        messages.success(request, f'{item_name} به سبد خرید اضافه شد!')
        return redirect(redirect_url)
    
    return redirect('shop')




@login_required(login_url='/login/')
def add_product_to_cart_view(request, product_id):
    """ویو مخصوص افزودن محصول به سبد خرید"""
    return add_to_cart_view(request, item_type='product', item_id=product_id)




@login_required(login_url='/login/')
def add_coins_to_cart_view(request, package_id):
    """ویو مخصوص افزودن پکیج سکه به سبد خرید"""
    return add_to_cart_view(request, item_type='coin', item_id=package_id)




@login_required(login_url='/login/')
def cart_view(request):
    try:
        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.all().select_related('product', 'coin_package')
        total = cart.total_price
    except Cart.DoesNotExist:
        cart_items = []
        total = 0
    
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })




@login_required(login_url='/login/')
def remove_from_cart_view(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    messages.success(request, 'محصول از سبد خرید حذف شد!')
    return redirect('cart')




@login_required(login_url='/login/')
def checkout_view(request):
    try:
        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.all().select_related('product', 'coin_package')
        
        if not cart_items.exists():
            messages.error(request, 'سبد خرید شما خالی است!')
            return redirect('shop')
        
        total = cart.total_price
        
        if request.method == 'POST':
            with transaction.atomic():
                for item in cart_items:
                    if item.product:
                       
                        Order.objects.create(
                            user=request.user,
                            product=item.product,
                            quantity=item.quantity,
                            total_price=item.total_price,
                            status='paid'
                        )
                    else:
                        
                        user_coins, created = UserCoins.objects.get_or_create(user=request.user)
                        user_coins.balance += item.coin_package.coins * item.quantity
                        user_coins.total_earned += item.coin_package.coins * item.quantity
                        user_coins.save()
                        
                        Purchase.objects.create(
                            user=request.user,
                            package=item.coin_package,
                            coins_received=item.coin_package.coins * item.quantity,
                            amount_paid=item.total_price,
                            transaction_id=f"CART_{request.user.id}_{item.id}",
                            is_successful=True
                        )
                
                
                cart.items.all().delete()
            
            messages.success(request, 'سفارش شما با موفقیت ثبت و پرداخت شد!')
            return redirect('home')
        
        return render(request, 'checkout.html', {
            'cart_items': cart_items,
            'total': total
        })
    
    except Cart.DoesNotExist:
        messages.error(request, 'سبد خرید شما خالی است!')
        return redirect('shop')




# ===== ADMIN VIEWS =====


@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_comics = ComicSeries.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.filter(status='paid').count()
    total_users = User.objects.count()
    total_revenue = Order.objects.filter(status='paid').aggregate(total=Sum('total_price'))['total'] or 0
    
    recent_orders = Order.objects.select_related('user', 'product').order_by('-created_at')[:10]
    popular_comics = ComicSeries.objects.annotate(total_views=Count('chapters__views')).order_by('-total_views')[:5]
    
    return render(request, 'admin/dashboard.html', {
        'total_comics': total_comics,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'popular_comics': popular_comics
    })




# ===== ADMIN COMICS MANAGEMENT =====


@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_comics_list(request):
    comics = ComicSeries.objects.all().annotate(
        total_chapters=Count('chapters')
    ).order_by('-created_at')
    
    return render(request, 'admin/comics_list.html', {'comics': comics})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_comic_add(request):
    if request.method == 'POST':
        form = ComicSeriesForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'کمیک با موفقیت اضافه شد!')
            return redirect('admin_comics_list')
    else:
        form = ComicSeriesForm()
    return render(request, 'admin/comic_form.html', {'form': form, 'title': 'اضافه کردن کمیک'})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_comic_edit(request, comic_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    if request.method == 'POST':
        form = ComicSeriesForm(request.POST, request.FILES, instance=comic)
        if form.is_valid():
            form.save()
            messages.success(request, 'کمیک با موفقیت ویرایش شد!')
            return redirect('admin_comics_list')
    else:
        form = ComicSeriesForm(instance=comic)
    return render(request, 'admin/comic_form.html', {'form': form, 'title': 'ویرایش کمیک'})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_comic_delete(request, comic_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    if request.method == 'POST':
        comic.delete()
        messages.success(request, 'کمیک با موفقیت حذف شد!')
        return redirect('admin_comics_list')
    return render(request, 'admin/comic_confirm_delete.html', {'comic': comic})




# ===== ADMIN PRODUCTS MANAGEMENT =====


@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_products_list(request):
    products = Product.objects.all().select_related('category').order_by('-created_at')
    return render(request, 'admin/products_list.html', {'products': products})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'محصول با موفقیت اضافه شد!')
            return redirect('admin_products_list')
    else:
        form = ProductForm()
    return render(request, 'admin/product_form.html', {'form': form, 'title': 'اضافه کردن محصول'})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'محصول با موفقیت ویرایش شد!')
            return redirect('admin_products_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'admin/product_form.html', {'form': form, 'title': 'ویرایش محصول'})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'محصول با موفقیت حذف شد!')
        return redirect('admin_products_list')
    return render(request, 'admin/product_confirm_delete.html', {'product': product})




# ===== ADMIN CHAPTERS MANAGEMENT =====


@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapters_list(request, comic_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapters = comic.chapters.all().order_by('-chapter_number')
    return render(request, 'admin/chapters_list.html', {'comic': comic, 'chapters': chapters})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapter_add(request, comic_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    if request.method == 'POST':
        form = ChapterForm(request.POST)
        if form.is_valid():
            chapter = form.save(commit=False)
            chapter.comic_series = comic
            chapter.save()
            
            messages.success(request, 'فصل با موفقیت اضافه شد!')
            return redirect('admin_chapter_pages', comic_id=comic_id, chapter_id=chapter.id)
    else:
        form = ChapterForm(initial={'comic_series': comic})
    return render(request, 'admin/chapter_form.html', {'form': form, 'title': 'اضافه کردن فصل', 'comic': comic})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapter_edit(request, comic_id, chapter_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series=comic)
    if request.method == 'POST':
        form = ChapterForm(request.POST, instance=chapter)
        if form.is_valid():
            form.save()
            messages.success(request, 'فصل با موفقیت ویرایش شد!')
            return redirect('admin_chapters_list', comic_id=comic_id)
    else:
        form = ChapterForm(instance=chapter)
    return render(request, 'admin/chapter_form.html', {'form': form, 'title': 'ویرایش فصل', 'comic': comic})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapter_delete(request, comic_id, chapter_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series=comic)
    if request.method == 'POST':
        chapter.delete()
        messages.success(request, 'فصل با موفقیت حذف شد!')
        return redirect('admin_chapters_list', comic_id=comic_id)
    return render(request, 'admin/chapter_confirm_delete.html', {'comic': comic, 'chapter': chapter})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapter_access(request, comic_id, chapter_id):
    """مدیریت دسترسی فصل"""
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series=comic)
    
    if request.method == 'POST':
        is_free = request.POST.get('is_free') == 'on'
        required_coins = int(request.POST.get('required_coins', 0))
        
        chapter.is_free = is_free
        chapter.required_coins = required_coins if not is_free else 0
        chapter.save()
        
        messages.success(request, 'تنظیمات دسترسی فصل با موفقیت به‌روزرسانی شد!')
        return redirect('admin_chapters_list', comic_id=comic_id)
    
    form = ChapterAccessForm(instance=chapter)
    return render(request, 'admin/chapter_access.html', {
        'form': form,
        'comic': comic,
        'chapter': chapter,
        'title': 'مدیریت دسترسی فصل'
    })




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_chapter_pages(request, comic_id, chapter_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series=comic)
    
    if request.method == 'POST':
        formset = PageFormSet(request.POST, request.FILES, instance=chapter)
        if formset.is_valid():
            formset.save()
            chapter.pages_count = chapter.pages.count()
            chapter.save()
            messages.success(request, 'صفحات فصل با موفقیت به‌روزرسانی شد!')
            return redirect('admin_chapter_pages', comic_id=comic_id, chapter_id=chapter_id)
    else:
        formset = PageFormSet(instance=chapter)
    
    return render(request, 'admin/chapter_pages.html', {
        'formset': formset,
        'comic': comic,
        'chapter': chapter,
        'title': 'مدیریت صفحات فصل'
    })





@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_page_delete(request, comic_id, chapter_id, page_id):
    comic = get_object_or_404(ComicSeries, id=comic_id)
    chapter = get_object_or_404(Chapter, id=chapter_id, comic_series=comic)
    page = get_object_or_404(Page, id=page_id, chapter=chapter)
    
    if request.method == 'POST':
        page.delete()
        chapter.pages_count = chapter.pages.count()
        chapter.save()
        messages.success(request, 'صفحه با موفقیت حذف شد!')
    
    return redirect('admin_chapter_pages', comic_id=comic_id, chapter_id=chapter_id)




# ===== ADMIN ORDERS & USERS MANAGEMENT =====


@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_orders_list(request):
    orders = Order.objects.all().select_related('user', 'product').order_by('-created_at')
    return render(request, 'admin/orders_list.html', {'orders': orders})




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_order_update(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, 'وضعیت سفارش با موفقیت به‌روزرسانی شد!')
        else:
            messages.error(request, 'وضعیت نامعتبر است!')
    
    return redirect('admin_orders_list')




@login_required(login_url='/login/')
@user_passes_test(is_admin)
def admin_users_list(request):
    users = User.objects.all().annotate(
        orders_count=Count('orders')
    )
    
    for user in users:
        try:
            user_coins = UserCoins.objects.get(user=user)
            user.coins_balance = user_coins.balance
        except UserCoins.DoesNotExist:
            user.coins_balance = 0
    
    return render(request, 'admin/users_list.html', {'users': users})