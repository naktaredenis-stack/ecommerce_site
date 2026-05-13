from .models import Cart

def cart_count(request):
    """
    Context processor to add cart count to all templates
    """
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        if request.session.session_key:
            cart = Cart.objects.filter(session_key=request.session.session_key).first()
        else:
            cart = None
    
    cart_count = cart.get_total_items() if cart else 0
    
    return {
        'cart_count': cart_count
    }