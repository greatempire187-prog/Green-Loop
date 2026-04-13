from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greenloop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-string')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    impact_points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    products = db.relationship('Product', backref='seller', lazy=True)
    transactions_sent = db.relationship('Transaction', foreign_keys='Transaction.sender_id', backref='sender', lazy=True)
    transactions_received = db.relationship('Transaction', foreign_keys='Transaction.receiver_id', backref='receiver', lazy=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    material = db.Column(db.String(50), nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Float, nullable=True)
    trade_for = db.Column(db.String(200), nullable=True)
    donation = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='Available')
    image_url = db.Column(db.String(500), nullable=True)
    carbon_savings = db.Column(db.Float, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    transactions = db.relationship('Transaction', backref='product', lazy=True)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)
    carbon_offset = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Completed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Carbon offset calculation
def calculate_carbon_savings(material, weight_kg):
    carbon_factors = {
        'plastic': 2.5,
        'metal': 6.0,
        'paper': 0.8,
        'glass': 0.9,
        'textile': 3.5,
        'electronics': 15.0,
        'wood': 1.2,
        'rubber': 2.8
    }
    base_factor = carbon_factors.get(material.lower(), 2.0)
    return round(base_factor * weight_kg, 2)

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password'])
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully', 'user_id': user.id}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if user and check_password_hash(user.password_hash, data['password']):
        access_token = create_access_token(identity=user.id)
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'impact_points': user.impact_points
            }
        })
    
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/products', methods=['GET'])
def get_products():
    products = Product.query.filter_by(status='Available').all()
    return jsonify([{
        'id': p.id,
        'title': p.title,
        'description': p.description,
        'category': p.category,
        'material': p.material,
        'weight_kg': p.weight_kg,
        'condition': p.condition,
        'price': p.price,
        'trade_for': p.trade_for,
        'donation': p.donation,
        'status': p.status,
        'image_url': p.image_url,
        'carbon_savings': p.carbon_savings,
        'seller': {
            'id': p.seller.id,
            'username': p.seller.username
        },
        'created_at': p.created_at.isoformat()
    } for p in products])

@app.route('/api/products', methods=['POST'])
@jwt_required()
def create_product():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    carbon_savings = calculate_carbon_savings(data['material'], data['weight_kg'])
    
    product = Product(
        title=data['title'],
        description=data['description'],
        category=data['category'],
        material=data['material'],
        weight_kg=data['weight_kg'],
        condition=data['condition'],
        price=data.get('price'),
        trade_for=data.get('trade_for'),
        donation=data.get('donation', False),
        carbon_savings=carbon_savings,
        user_id=user_id,
        image_url=data.get('image_url')
    )
    
    db.session.add(product)
    db.session.commit()
    
    return jsonify({'message': 'Product created successfully', 'product_id': product.id}), 201

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify({
        'id': product.id,
        'title': product.title,
        'description': product.description,
        'category': product.category,
        'material': product.material,
        'weight_kg': product.weight_kg,
        'condition': product.condition,
        'price': product.price,
        'trade_for': product.trade_for,
        'donation': product.donation,
        'status': product.status,
        'image_url': product.image_url,
        'carbon_savings': product.carbon_savings,
        'seller': {
            'id': product.seller.id,
            'username': product.seller.username
        },
        'created_at': product.created_at.isoformat()
    })

@app.route('/api/transactions', methods=['POST'])
@jwt_required()
def create_transaction():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    product = Product.query.get_or_404(data['product_id'])
    if product.user_id == user_id:
        return jsonify({'error': 'Cannot transact with your own product'}), 400
    
    transaction = Transaction(
        product_id=data['product_id'],
        sender_id=user_id,
        receiver_id=product.user_id,
        transaction_type=data['transaction_type'],
        carbon_offset=product.carbon_savings
    )
    
    product.status = 'Traded'
    
    sender = User.query.get(user_id)
    receiver = User.query.get(product.user_id)
    sender.impact_points += int(product.carbon_savings)
    receiver.impact_points += int(product.carbon_savings)
    
    db.session.add(transaction)
    db.session.commit()
    
    return jsonify({'message': 'Transaction completed successfully', 'transaction_id': transaction.id}), 201

@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_products = Product.query.count()
    available_products = Product.query.filter_by(status='Available').count()
    total_carbon_savings = db.session.query(db.func.sum(Product.carbon_savings)).filter_by(status='Available').scalar() or 0
    total_transactions = Transaction.query.count()
    
    return jsonify({
        'total_products': total_products,
        'available_products': available_products,
        'total_carbon_savings': round(total_carbon_savings, 2),
        'total_transactions': total_transactions
    })

@app.route('/')
def index():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GreenLoop - Sustainable Marketplace</title>
    <link rel="stylesheet" href="/static/css/styles.css">
    <link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>GreenLoop</text></svg>">
</head>
<body>
    <header>
        <nav class="container">
            <a href="#" class="logo">GreenLoop</a>
            <ul class="nav-links">
                <li><a href="#home">Home</a></li>
                <li><a href="#products">Marketplace</a></li>
                <li><a href="#about">About</a></li>
                <li><a href="#login" class="login-link">Login</a></li>
                <li><a href="#register" class="login-link">Register</a></li>
                <li class="user-info" style="display: none;"></li>
            </ul>
            <button id="theme-toggle" class="theme-toggle">Dark Mode</button>
        </nav>
    </header>

    <main>
        <section id="home" class="hero">
            <div class="container">
                <h1>Join the Circular Economy</h1>
                <p>Trade, sell, or donate items to reduce waste and track your environmental impact</p>
                <div class="hero-buttons">
                    <a href="#products" class="btn btn-primary">Browse Marketplace</a>
                    <a href="#register" class="btn btn-outline">Get Started</a>
                </div>
            </div>
        </section>

        <section class="stats-section">
            <div class="container">
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number" id="total-products">0</div>
                        <div class="stat-label">Total Items Listed</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number" id="available-products">0</div>
                        <div class="stat-label">Available Now</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number" id="total-carbon-savings">0 kg CO2</div>
                        <div class="stat-label">Carbon Saved</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number" id="total-transactions">0</div>
                        <div class="stat-label">Successful Exchanges</div>
                    </div>
                </div>
            </div>
        </section>

        <section id="products" class="products-section">
            <div class="container">
                <h2>Marketplace</h2>
                
                <div class="search-section">
                    <div class="search-container">
                        <input type="text" id="search-input" class="search-input" placeholder="Search for items...">
                        <select id="category-filter" class="filter-select">
                            <option value="">All Categories</option>
                            <option value="electronics">Electronics</option>
                            <option value="furniture">Furniture</option>
                            <option value="clothing">Clothing</option>
                            <option value="books">Books</option>
                            <option value="sports">Sports & Outdoors</option>
                            <option value="home">Home & Garden</option>
                            <option value="toys">Toys & Games</option>
                            <option value="other">Other</option>
                        </select>
                        <select id="material-filter" class="filter-select">
                            <option value="">All Materials</option>
                            <option value="plastic">Plastic</option>
                            <option value="metal">Metal</option>
                            <option value="paper">Paper</option>
                            <option value="glass">Glass</option>
                            <option value="textile">Textile</option>
                            <option value="electronics">Electronics</option>
                            <option value="wood">Wood</option>
                            <option value="rubber">Rubber</option>
                        </select>
                    </div>
                </div>

                <div id="products-container" class="products-grid">
                    <div class="loading">Loading products...</div>
                </div>
            </div>
        </section>

        <section id="about" class="about-section">
            <div class="container">
                <h2>About GreenLoop</h2>
                <p>GreenLoop is a sustainable marketplace that promotes the circular economy by connecting people who want to reduce waste and environmental impact.</p>
                <div class="features-grid">
                    <div class="feature-card">
                        <h3>Reduce Waste</h3>
                        <p>Give items a second life instead of sending them to landfills</p>
                    </div>
                    <div class="feature-card">
                        <h3>Track Impact</h3>
                        <p>See your carbon savings and environmental contribution</p>
                    </div>
                    <div class="feature-card">
                        <h3>Build Community</h3>
                        <p>Connect with like-minded people in your area</p>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <footer>
        <div class="container">
            <p>&copy; 2024 GreenLoop. Building a more sustainable future, one exchange at a time.</p>
        </div>
    </footer>

    <!-- Login Modal -->
    <div id="login-modal" class="modal">
        <div class="modal-content">
            <button class="close-modal" onclick="app.closeModal()">&times;</button>
            <h2>Login</h2>
            <form id="login-form">
                <div class="form-group">
                    <label class="form-label" for="username">Username</label>
                    <input type="text" id="username" name="username" class="form-input" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="password">Password</label>
                    <input type="password" id="password" name="password" class="form-input" required>
                </div>
                <button type="submit" class="btn btn-primary">Login</button>
            </form>
            <p>Don't have an account? <a href="#register" onclick="app.closeModal()">Register here</a></p>
        </div>
    </div>

    <!-- Register Modal -->
    <div id="register-modal" class="modal">
        <div class="modal-content">
            <button class="close-modal" onclick="app.closeModal()">&times;</button>
            <h2>Register</h2>
            <form id="register-form">
                <div class="form-group">
                    <label class="form-label" for="reg-username">Username</label>
                    <input type="text" id="reg-username" name="username" class="form-input" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="email">Email</label>
                    <input type="email" id="email" name="email" class="form-input" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="reg-password">Password</label>
                    <input type="password" id="reg-password" name="password" class="form-input" required>
                </div>
                <button type="submit" class="btn btn-primary">Register</button>
            </form>
            <p>Already have an account? <a href="#login" onclick="app.closeModal()">Login here</a></p>
        </div>
    </div>

    <!-- Product Details Modal -->
    <div id="product-modal" class="modal">
        <div class="modal-content" id="modal-content">
            <!-- Content will be dynamically inserted -->
        </div>
    </div>

    <!-- Add Product Modal -->
    <div id="add-product-modal" class="modal">
        <div class="modal-content">
            <button class="close-modal" onclick="app.closeModal()">&times;</button>
            <h2>List New Item</h2>
            <form id="product-form">
                <div class="form-group">
                    <label class="form-label" for="title">Title</label>
                    <input type="text" id="title" name="title" class="form-input" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="description">Description</label>
                    <textarea id="description" name="description" class="form-textarea" required></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label" for="category">Category</label>
                    <select id="category" name="category" class="form-select" required>
                        <option value="">Select Category</option>
                        <option value="electronics">Electronics</option>
                        <option value="furniture">Furniture</option>
                        <option value="clothing">Clothing</option>
                        <option value="books">Books</option>
                        <option value="sports">Sports & Outdoors</option>
                        <option value="home">Home & Garden</option>
                        <option value="toys">Toys & Games</option>
                        <option value="other">Other</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label" for="material">Material</label>
                    <select id="material" name="material" class="form-select" required>
                        <option value="">Select Material</option>
                        <option value="plastic">Plastic</option>
                        <option value="metal">Metal</option>
                        <option value="paper">Paper</option>
                        <option value="glass">Glass</option>
                        <option value="textile">Textile</option>
                        <option value="electronics">Electronics</option>
                        <option value="wood">Wood</option>
                        <option value="rubber">Rubber</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label" for="weight">Weight (kg)</label>
                    <input type="number" id="weight" name="weight" class="form-input" step="0.1" min="0.1" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="condition">Condition</label>
                    <select id="condition" name="condition" class="form-select" required>
                        <option value="">Select Condition</option>
                        <option value="New">New</option>
                        <option value="Like New">Like New</option>
                        <option value="Good">Good</option>
                        <option value="Fair">Fair</option>
                        <option value="Poor">Poor</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label" for="price">Price ($)</label>
                    <input type="number" id="price" name="price" class="form-input" step="0.01" min="0">
                </div>
                <div class="form-group">
                    <label class="form-label" for="trade_for">Trade For (optional)</label>
                    <input type="text" id="trade_for" name="trade_for" class="form-input" placeholder="What would you trade for?">
                </div>
                <div class="form-group">
                    <label class="form-label">
                        <input type="checkbox" name="donation"> This is a donation
                    </label>
                </div>
                <div class="form-group">
                    <label class="form-label" for="image_url">Image URL (optional)</label>
                    <input type="url" id="image_url" name="image_url" class="form-input" placeholder="https://...">
                </div>
                <div class="impact-calculator">
                    <h3>Environmental Impact</h3>
                    <div id="impact-result"></div>
                </div>
                <button type="submit" class="btn btn-primary">List Item</button>
            </form>
        </div>
    </div>

    <script src="/static/js/app.js"></script>
    <script>
        // Handle navigation links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const targetId = this.getAttribute('href').substring(1);
                
                if (targetId === 'login') {
                    document.getElementById('login-modal').classList.add('active');
                } else if (targetId === 'register') {
                    document.getElementById('register-modal').classList.add('active');
                } else if (targetId === 'add-product') {
                    document.getElementById('add-product-modal').classList.add('active');
                } else {
                    const targetElement = document.getElementById(targetId);
                    if (targetElement) {
                        targetElement.scrollIntoView({ behavior: 'smooth' });
                    }
                }
            });
        });

        // Close modals when clicking outside
        document.querySelectorAll('.modal').forEach(modal => {
            modal.addEventListener('click', function (e) {
                if (e.target === this) {
                    this.classList.remove('active');
                }
            });
        });

        // Add "List Item" button for logged-in users
        setInterval(() => {
            if (app.token && app.currentUser) {
                const navLinks = document.querySelector('.nav-links');
                const existingAddButton = document.getElementById('add-product-link');
                
                if (!existingAddButton) {
                    const addProductLi = document.createElement('li');
                    addProductLi.innerHTML = '<a href="#add-product" id="add-product-link">List Item</a>';
                    navLinks.appendChild(addProductLi);
                }
            }
        }, 1000);
    </script>
</body>
</html>"""
    return html_content

@app.route('/api/search', methods=['GET'])
def search_products():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    material = request.args.get('material', '')
    
    products_query = Product.query.filter_by(status='Available')
    
    if query:
        products_query = products_query.filter(
            Product.title.contains(query) | Product.description.contains(query)
        )
    
    if category:
        products_query = products_query.filter_by(category=category)
    
    if material:
        products_query = products_query.filter_by(material=material)
    
    products = products_query.all()
    
    return jsonify([{
        'id': p.id,
        'title': p.title,
        'description': p.description,
        'category': p.category,
        'material': p.material,
        'weight_kg': p.weight_kg,
        'condition': p.condition,
        'price': p.price,
        'trade_for': p.trade_for,
        'donation': p.donation,
        'status': p.status,
        'image_url': p.image_url,
        'carbon_savings': p.carbon_savings,
        'seller': {
            'id': p.seller.id,
            'username': p.seller.username
        },
        'created_at': p.created_at.isoformat()
    } for p in products])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
