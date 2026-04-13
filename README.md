# GreenLoop - Sustainable Marketplace

A full-stack web application that facilitates a circular economy by allowing users to list items for trade, sale, or donation, track carbon savings, and build a sustainable community.

## Features

- **User Authentication**: Secure registration and login system with JWT tokens
- **Product Management**: List items for sale, trade, or donation with detailed information
- **Carbon Impact Tracking**: Calculate and display environmental impact of each transaction
- **Real-time Search**: Dynamic search and filtering system
- **Responsive Design**: Mobile-first approach with dark mode support
- **Impact Calculator**: Real-time carbon savings calculation for listed items
- **Statistics Dashboard**: Track overall platform impact

## Technology Stack

### Backend
- **Python 3.8+**
- **Flask** - Web framework
- **Flask-SQLAlchemy** - ORM and database management
- **Flask-JWT-Extended** - Authentication
- **Flask-CORS** - Cross-origin resource sharing
- **SQLite** - Database (development)
- **bcrypt** - Password hashing

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Modern styling with CSS Grid and Flexbox
- **JavaScript (ES6+)** - Client-side logic
- **Fetch API** - HTTP requests

### Design Features
- CSS Variables for theming
- Responsive grid layouts
- Dark mode toggle
- Accessible UI components
- Modern animations and transitions

## Project Structure

```
greenloop/
|-- app.py                 # Main Flask application
|-- requirements.txt       # Python dependencies
|-- env.example           # Environment variables template
|-- static/
|   |-- css/
|   |   `-- styles.css   # Main stylesheet
|   `-- js/
|       `-- app.js       # Frontend JavaScript
|-- templates/
|   `-- index.html        # Main HTML template
`-- README.md            # This file
```

## Installation and Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### 1. Clone the Repository
```bash
git clone <repository-url>
cd greenloop
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
# Copy the environment template
cp env.example .env

# Edit .env with your configuration
# Use a strong secret key in production
```

### 5. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## API Documentation

### Authentication Endpoints

#### POST /api/register
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

**Response (201):**
```json
{
  "message": "User created successfully",
  "user_id": 1
}
```

**Response (400):**
```json
{
  "error": "Username already exists"
}
```

#### POST /api/login
Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200):**
```json
{
  "access_token": "jwt_token_here",
  "user": {
    "id": 1,
    "username": "username",
    "email": "email@example.com",
    "impact_points": 0
  }
}
```

**Response (401):**
```json
{
  "error": "Invalid credentials"
}
```

### Product Endpoints

#### GET /api/products
Retrieve all available products.

**Response (200):**
```json
[
  {
    "id": 1,
    "title": "Vintage Desk Lamp",
    "description": "Beautiful vintage desk lamp in working condition",
    "category": "electronics",
    "material": "metal",
    "weight_kg": 2.5,
    "condition": "Good",
    "price": 25.00,
    "trade_for": null,
    "donation": false,
    "status": "Available",
    "image_url": null,
    "carbon_savings": 15.0,
    "seller": {
      "id": 1,
      "username": "seller_name"
    },
    "created_at": "2024-01-15T10:30:00.000000"
  }
]
```

#### POST /api/products
Create a new product listing (requires authentication).

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request Body:**
```json
{
  "title": "string",
  "description": "string",
  "category": "electronics|furniture|clothing|books|sports|home|toys|other",
  "material": "plastic|metal|paper|glass|textile|electronics|wood|rubber",
  "weight_kg": "number",
  "condition": "New|Like New|Good|Fair|Poor",
  "price": "number (optional)",
  "trade_for": "string (optional)",
  "donation": "boolean",
  "image_url": "string (optional)"
}
```

**Response (201):**
```json
{
  "message": "Product created successfully",
  "product_id": 1
}
```

#### GET /api/products/<id>
Retrieve details of a specific product.

**Response (200):**
```json
{
  "id": 1,
  "title": "string",
  "description": "string",
  "category": "string",
  "material": "string",
  "weight_kg": 2.5,
  "condition": "string",
  "price": 25.00,
  "trade_for": null,
  "donation": false,
  "status": "Available",
  "image_url": null,
  "carbon_savings": 15.0,
  "seller": {
    "id": 1,
    "username": "seller_name"
  },
  "created_at": "2024-01-15T10:30:00.000000"
}
```

### Search and Filtering

#### GET /api/search
Search and filter products.

**Query Parameters:**
- `q` (optional): Search query string
- `category` (optional): Filter by category
- `material` (optional): Filter by material

**Example:**
```
GET /api/search?q=lamp&category=electronics&material=metal
```

**Response (200):**
```json
[
  {
    "id": 1,
    "title": "Vintage Desk Lamp",
    "description": "Beautiful vintage desk lamp",
    "category": "electronics",
    "material": "metal",
    "weight_kg": 2.5,
    "condition": "Good",
    "price": 25.00,
    "trade_for": null,
    "donation": false,
    "status": "Available",
    "image_url": null,
    "carbon_savings": 15.0,
    "seller": {
      "id": 1,
      "username": "seller_name"
    },
    "created_at": "2024-01-15T10:30:00.000000"
  }
]
```

### Transaction Endpoints

#### POST /api/transactions
Create a transaction for a product (requires authentication).

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request Body:**
```json
{
  "product_id": 1,
  "transaction_type": "exchange"
}
```

**Response (201):**
```json
{
  "message": "Transaction completed successfully",
  "transaction_id": 1
}
```

### Statistics Endpoints

#### GET /api/stats
Retrieve platform statistics.

**Response (200):**
```json
{
  "total_products": 150,
  "available_products": 89,
  "total_carbon_savings": 1245.67,
  "total_transactions": 61
}
```

## Carbon Impact Calculation

The application calculates carbon savings based on material type and weight:

| Material | Carbon Factor (kg CO2/kg) |
|----------|-------------------------|
| Plastic  | 2.5                     |
| Metal    | 6.0                     |
| Paper    | 0.8                     |
| Glass    | 0.9                     |
| Textile  | 3.5                     |
| Electronics | 15.0                 |
| Wood     | 1.2                     |
| Rubber   | 2.8                     |

**Formula:** `Carbon Savings = Material Factor × Weight (kg)`

## Database Schema

### Users Table
- `id` (Primary Key)
- `username` (Unique)
- `email` (Unique)
- `password_hash` (Hashed)
- `impact_points` (Integer)
- `created_at` (Timestamp)

### Products Table
- `id` (Primary Key)
- `title` (String)
- `description` (Text)
- `category` (String)
- `material` (String)
- `weight_kg` (Float)
- `condition` (String)
- `price` (Float, Optional)
- `trade_for` (String, Optional)
- `donation` (Boolean)
- `status` (String)
- `image_url` (String, Optional)
- `carbon_savings` (Float)
- `user_id` (Foreign Key)
- `created_at` (Timestamp)

### Transactions Table
- `id` (Primary Key)
- `product_id` (Foreign Key)
- `sender_id` (Foreign Key)
- `receiver_id` (Foreign Key)
- `transaction_type` (String)
- `carbon_offset` (Float)
- `status` (String)
- `created_at` (Timestamp)

## Frontend Components

### Key JavaScript Classes and Functions

- `GreenLoopApp`: Main application class
- `calculateCarbonSavings()`: Carbon impact calculation
- `searchProducts()`: Real-time search functionality
- `renderProducts()`: Dynamic product rendering
- `setupThemeToggle()`: Dark mode management

### CSS Features

- CSS Variables for theming
- Responsive Grid layouts
- Dark mode support
- Smooth animations and transitions
- Mobile-first responsive design

## Development

### Running in Development Mode
```bash
python app.py
```

The application runs with debug mode enabled by default.

### Database Initialization
The database is automatically created on first run with all necessary tables.

## Production Deployment

### Environment Variables
Set the following environment variables in production:

```bash
SECRET_KEY=your-strong-secret-key
DATABASE_URL=your-production-database-url
JWT_SECRET_KEY=your-jwt-secret-key
```

### Security Considerations
- Use strong secret keys
- Enable HTTPS
- Use a production-grade database (PostgreSQL recommended)
- Implement rate limiting
- Set up proper CORS policies

## Contributing

### Git Workflow
1. Create feature branch from `develop`
2. Make changes with descriptive commits
3. Test thoroughly
4. Submit pull request to `develop`
5. Merge to `main` after review

### Commit Message Format
```
type(scope): description

feat(api): add user authentication
fix(frontend): resolve modal display issue
docs(readme): update API documentation
```

## License

This project is licensed under the MIT License.

## Contact

For questions or support, please open an issue on the GitHub repository.

---

**GreenLoop** - Building a more sustainable future, one exchange at a time.
