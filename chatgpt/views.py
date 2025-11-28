import base64
from .forms import ImageUploadForm
from .utils import *
from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Order, OrderItem
from decimal import Decimal
from openai import OpenAI

from django.conf import settings
client = OpenAI(api_key=settings.OPENAI_API_KEY)
# Create your views here.

##########################################################################################################################################
							# Explored OpenAI APIs
#############################################################################################################################################								
def index(request):
    response_text = "Hello! How can I help?"
    return render(request, 'chatgpt/index.html', {"response": response_text})

def ask_openai(request):
    """This function respond text to text conversion"""
    response_text = ""
    if request.method == "POST":
        user_input = request.POST.get("prompt")
        if user_input:
            try:
                response = client.chat.completions.create(model="gpt-3.5-turbo",messages=[{"role": "user", "content": user_input}],)
                response_text = response.choices[0].message.content
            except Exception as e:
                response_text = f"Error: {e}"
    return render(request, "chatgpt/ask_openai.html", {"response": response_text})


def analyze_image(request):
    """This function respond Image to text conversion"""
    result = None
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            instance = form.save()
            image_path = instance.image.path
    
            with open(image_path, "rb") as image_file:
                image_bytes = image_file.read()
                encoded_image = base64.b64encode(image_bytes).decode('utf-8')

                response = client.chat.completions.create(
                    model="gpt-4o",  # Or gpt-4-vision-preview if still needed
                    messages=[
                        {"role": "user",
                         "content": [
                            {"type": "text", "text": "Describe the contents of this image."},
                            {"type": "image_url", "image_url": {
                                "url": f"data:image/jpeg;base64,{encoded_image}",
                            }}
                        ]}
                    ],
                    max_tokens=300
                )
                result = response.choices[0].message.content  # ✅ new style
    else:
        form = ImageUploadForm()
    return render(request, 'chatgpt/analyze_image.html', {'form': form, 'result': result})

def internet_completion(request):
    """This function respond text to text conversion"""
    response_text = ""
    submitted = False    
    if request.method == "POST":
	    user_input = request.POST.get("prompt")
	    if user_input:
		    submitted = True
		    try:
			    response = client.chat.completions.create(model="gpt-4o-search-preview",web_search_options={},messages=[{"role": "user", "content": user_input}])
			    full_response = response.choices[0].message.content
			    response_text = summarize_to_one_line(full_response)
		    except Exception as e:
			    response_text = f"Error: {e}"
    return render(request, "chatgpt/ask_internet.html", {"response": response_text,"submitted":submitted})

################################################################################################################################################

def product_list(request):
    products = Product.objects.all()
    return render(request, "chatgpt/product_list.html", {"products": products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, "chatgpt/product_detail.html", {"product": product})

def _cart(request):
    return request.session.setdefault("cart", {})

def cart_add(request, pk):
    c = _cart(request)
    c[str(pk)] = c.get(str(pk), 0) + 1
    request.session.modified = True
    return redirect("cart_view")

def cart_view(request):
    cart = _cart(request)
    items, total = [], Decimal("0.00")
    for pk, qty in cart.items():
        p = Product.objects.get(pk=pk)
        line_total = p.price * qty
        total += line_total
        items.append({"product": p, "qty": qty, "line_total": line_total})
    return render(request, "chatgpt/cart.html", {"items": items, "total": total})

def checkout(request):
    cart = _cart(request)   # session cart
    items, total = [], Decimal("0.00")

    for pk, qty in cart.items():
        p = Product.objects.get(pk=pk)
        line_total = p.price * qty
        total += line_total
        items.append({"product": p, "qty": qty, "line_total": line_total})

    if request.method == "POST" and cart:
        email = request.POST.get("email", "test@example.com")
        order = Order.objects.create(email=email, paid=False)
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                quantity=item["qty"],
                item_price=item["product"].price
            )
        request.session["cart"] = {}  # clear cart after checkout
        return render(request, "chatgpt/thanks.html", {"order": order})

    # 👇 pass items + total so template can render Order Summary
    return render(request, "chatgpt/checkout.html", {
        "items": items,
        "total": total
    })


