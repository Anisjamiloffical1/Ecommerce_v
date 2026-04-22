from decimal import Decimal

from products.models import Product


class Cart:
    SESSION_KEY = "cart"

    def __init__(self, session):
        self.session = session
        cart = session.get(self.SESSION_KEY)
        if cart is None:
            cart = session[self.SESSION_KEY] = {}
        self.cart = cart

    def add(self, product: Product, quantity: int = 1, override_quantity: bool = False) -> None:
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {"quantity": 0, "price": str(product.price)}
        if override_quantity:
            self.cart[product_id]["quantity"] = quantity
        else:
            self.cart[product_id]["quantity"] += quantity
        self.save()

    def remove(self, product: Product) -> None:
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        products_map = {str(p.id): p for p in products}
        for product_id, item in self.cart.items():
            product = products_map.get(product_id)
            if product is None:
                continue
            price = Decimal(item["price"])
            quantity = int(item["quantity"])
            yield {
                "product": product,
                "price": price,
                "quantity": quantity,
                "total_price": price * quantity,
            }

    def __len__(self) -> int:
        return sum(int(item["quantity"]) for item in self.cart.values())

    def clear(self) -> None:
        self.session[self.SESSION_KEY] = {}
        self.save()

    def get_subtotal(self) -> Decimal:
        return sum(Decimal(item["price"]) * int(item["quantity"]) for item in self.cart.values())

    def save(self) -> None:
        self.session.modified = True

