from decimal import Decimal
from .models import Product

CART_SESSION_KEY = 'ghanafest_shop_cart'


def get_raw_cart(request) -> dict:
    """Return the raw session cart dictionary keyed by '<product_id>:<size>'."""
    return request.session.get(CART_SESSION_KEY, {})


def save_raw_cart(request, cart: dict) -> None:
    """Persist the cart dictionary in the user session."""
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True


def make_cart_key(product_id: int, size: str = '') -> str:
    return f"{product_id}:{size.strip()}"


def add_to_cart(request, product: Product, quantity: int = 1, size: str = '') -> dict:
    """Add a product (and optional size) to the session cart."""
    cart = get_raw_cart(request)
    chosen_size = size.strip()
    if product.sizes_list and not chosen_size:
        chosen_size = product.sizes_list[0]
    key = make_cart_key(product.id, chosen_size)
    current_qty = int(cart.get(key, {}).get('quantity', 0))
    new_qty = max(1, min(current_qty + quantity, max(1, product.stock)))
    cart[key] = {
        'product_id': product.id,
        'size': chosen_size,
        'quantity': new_qty,
    }
    save_raw_cart(request, cart)
    return get_cart_summary(request)


def update_cart_item(request, key: str, quantity: int) -> dict:
    """Update quantity or remove item when quantity <= 0."""
    cart = get_raw_cart(request)
    if key in cart:
        if quantity <= 0:
            del cart[key]
        else:
            cart[key]['quantity'] = quantity
        save_raw_cart(request, cart)
    return get_cart_summary(request)


def clear_cart(request) -> None:
    """Empty the session cart."""
    if CART_SESSION_KEY in request.session:
        del request.session[CART_SESSION_KEY]
        request.session.modified = True


def get_cart_summary(request) -> dict:
    """Hydrate session cart items with Product models and computed totals."""
    raw_cart = get_raw_cart(request)
    product_ids = [item['product_id'] for item in raw_cart.values()]
    products = Product.objects.in_bulk(product_ids)

    items = []
    subtotal = Decimal('0.00')
    total_count = 0

    for key, entry in raw_cart.items():
        product = products.get(entry['product_id'])
        if not product:
            continue
        qty = int(entry.get('quantity', 1))
        line_total = product.price * Decimal(qty)
        subtotal += line_total
        total_count += qty
        items.append({
            'key': key,
            'product': product,
            'product_id': product.id,
            'name': product.name,
            'slug': product.slug,
            'size': entry.get('size', ''),
            'quantity': qty,
            'unit_price': float(product.price),
            'line_total': float(line_total),
            'line_total_decimal': line_total,
            'image_url': product.image_url,
        })

    return {
        'items': items,
        'total_count': total_count,
        'subtotal': float(subtotal),
        'subtotal_decimal': subtotal,
    }
