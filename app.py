from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = 'food_delivery_secret_key_2026'

# Menu database
MENU = {
    'burgers': [
        {'id': 1, 'name': 'Classic Burger', 'price': 8.99, 'image': '🍔', 'description': 'Juicy beef patty with lettuce and tomato'},
        {'id': 2, 'name': 'Cheese Burger', 'price': 9.99, 'image': '🧀', 'description': 'Double cheese with bacon'},
        {'id': 3, 'name': 'Deluxe Burger', 'price': 12.99, 'image': '👑', 'description': 'Premium beef with all toppings'},
    ],
    'pizza': [
        {'id': 4, 'name': 'Margherita', 'price': 10.99, 'image': '🍕', 'description': 'Cheese and tomato'},
        {'id': 5, 'name': 'Pepperoni', 'price': 11.99, 'image': '🌶️', 'description': 'Loaded with pepperoni'},
        {'id': 6, 'name': 'Veggie Deluxe', 'price': 12.99, 'image': '🥬', 'description': 'Fresh vegetables and herbs'},
    ],
    'sides': [
        {'id': 7, 'name': 'French Fries', 'price': 3.99, 'image': '🍟', 'description': 'Crispy golden fries'},
        {'id': 8, 'name': 'Chicken Wings', 'price': 7.99, 'image': '🍗', 'description': 'Spicy and delicious'},
        {'id': 9, 'name': 'Onion Rings', 'price': 4.99, 'image': '🧅', 'description': 'Golden crispy rings'},
    ],
    'drinks': [
        {'id': 10, 'name': 'Coke', 'price': 2.49, 'image': '🥤', 'description': 'Ice cold cola'},
        {'id': 11, 'name': 'Lemonade', 'price': 3.49, 'image': '🍋', 'description': 'Fresh lemonade'},
        {'id': 12, 'name': 'Milkshake', 'price': 4.99, 'image': '🥛', 'description': 'Vanilla, chocolate, or strawberry'},
    ]
}

# Store orders
ORDERS = []

@app.route('/')
def home():
    return render_template('home.html', menu=MENU)

@app.route('/menu')
def menu():
    return render_template('menu.html', menu=MENU)

@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/api/add-to-cart', methods=['POST'])
def add_to_cart():
    data = request.json
    item_id = data.get('item_id')
    quantity = data.get('quantity', 1)
    
    # Find item in menu
    for category in MENU.values():
        for item in category:
            if item['id'] == item_id:
                if 'cart' not in session:
                    session['cart'] = []
                
                # Check if item already in cart
                existing_item = next((x for x in session['cart'] if x['id'] == item_id), None)
                if existing_item:
                    existing_item['quantity'] += quantity
                else:
                    item_copy = item.copy()
                    item_copy['quantity'] = quantity
                    session['cart'].append(item_copy)
                
                session.modified = True
                return jsonify({'success': True, 'message': f"{item['name']} added to cart!"})
    
    return jsonify({'success': False, 'message': 'Item not found'})

@app.route('/api/remove-from-cart', methods=['POST'])
def remove_from_cart():
    data = request.json
    item_id = data.get('item_id')
    
    cart = session.get('cart', [])
    session['cart'] = [item for item in cart if item['id'] != item_id]
    session.modified = True
    
    return jsonify({'success': True})

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        data = request.json
        cart_items = session.get('cart', [])
        total = sum(item['price'] * item['quantity'] for item in cart_items)
        
        order = {
            'id': len(ORDERS) + 1001,
            'customer': data.get('name'),
            'email': data.get('email'),
            'phone': data.get('phone'),
            'address': data.get('address'),
            'items': cart_items,
            'total': total,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'Order Confirmed'
        }
        
        ORDERS.append(order)
        session['cart'] = []
        session.modified = True
        
        return jsonify({'success': True, 'order_id': order['id']})
    
    cart_items = session.get('cart', [])
    total = sum(item['price'] * item['quantity'] for item in cart_items)
    return render_template('checkout.html', cart_items=cart_items, total=total)

@app.route('/order-status/<int:order_id>')
def order_status(order_id):
    order = next((o for o in ORDERS if o['id'] == order_id), None)
    if order:
        return render_template('order_status.html', order=order)
    return render_template('order_status.html', order=None)

@app.route('/api/orders')
def get_orders():
    return jsonify(ORDERS)

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
