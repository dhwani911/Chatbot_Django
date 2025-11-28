import json

from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponseNotAllowed
from django.db.models import Q
from openai import OpenAI
from .models import Product

from django.conf import settings
client = OpenAI(api_key=settings.OPENAI_API_KEY)

import json
from decimal import Decimal

# JSONEncoder class is created to avoid TypeError: Object of type Decimal is not JSON serializable
class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return json.JSONEncoder.default(self, obj)
    
def search_products(query: str):
    qs1 = Product.objects.filter(name__icontains=query)
    qs2 = Product.objects.filter(description__icontains=query)

    return list((qs1 | qs2).values("id", "name", "price", "stock", "slug")[:5])


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Search products by name or description; return up to 5 items with id, name, price, stock, slug.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "User search text"}
                },
                "required": ["query"]
            },
        },
    }
]

FUNCTIONS = {"search_products": search_products}

SYSTEM_PROMPT = (
    "You are ShopBot, a helpful store assistant. "
    "If the user asks about availability, prices, or recommendations, "
    "decide whether to call tools to fetch live product data. "
    "Speak concisely and include product links as /p/<slug>/ when relevant."
)

@csrf_exempt
def chat(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    # import pdb; pdb.set_trace()
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    user_text = (payload.get("message") or "").strip()
    if not user_text:
        return JsonResponse({"error": "message is required"}, status=400)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    # First call: allow tool calls
    first = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        temperature=0.2,
    )
    msg = first.choices[0].message

    # If the model called any tools, execute them and send results back
    if getattr(msg, "tool_calls", None):
        # Re-add the assistant message (with its tool_calls) into the conversation:
        assistant_msg = {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in msg.tool_calls
            ],
        }
        messages.append(assistant_msg)

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            result = FUNCTIONS[name](**args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": name,
                "content": json.dumps(result,cls=JSONEncoder),
            })

        second = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2,
        )
        final_text = second.choices[0].message.content
    else:
        final_text = msg.content

    return JsonResponse({"answer": final_text})

