# Django API Manager

A comprehensive platform for managing, testing, and monitoring APIs with integrated cryptocurrency payment support, API discovery, and role-based access control.

## Table of Contents
- [Project Overview](#project-overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Setup](#setup)
- [Running the Application](#running-the-application)
- [Key Features](#key-features)
- [API Endpoints](#api-endpoints)
- [Dashboard Access](#dashboard-access)
- [Cryptocurrency Payment Integration](#cryptocurrency-payment-integration)
- [Technical Implementation](#technical-implementation)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Project Overview

The Django API Manager is a comprehensive platform for managing, testing, and monitoring APIs. It includes features for API management, payment gateway integration, and role-based access control. The system features modern UI elements with visual effects (glow, blur, shadows) and responsive design that works across desktop, tablet, and mobile devices.

## Features

### Core API Management
- Full CRUD operations for API endpoints
- Support for all HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Request/response logging with comprehensive details
- API testing functionality with execution time tracking
- Custom headers and body content support

### Authentication & Authorization
- JWT-based authentication with refresh tokens
- Role-based access control for admin and regular users
- Token management with refresh capabilities

### Payment Gateway Integration
- Support for multiple payment providers
- Transaction management (create, refund, track payments)
- Complete payment lifecycle tracking (pending, processing, completed, failed)
- Detailed payment interaction logging

### Advanced API Discovery
- Automated discovery of API endpoints on target websites
- Validation of API credentials and authentication methods
- Comprehensive logging of discovery operations and validation attempts

### Modern Dashboard UI
- Landing page with visual effects (glow, blur, shadows)
- Admin dashboard with advanced controls and management features
- User dashboard with simplified interface focused on core functionality
- Responsive design with card-based layout
- Modern color scheme with vibrant accents

### Cryptocurrency Payment Support
- Integration with major cryptocurrencies (BTC, ETH, BNB, USDT, USDC, LTC, BCH, DAI)
- Support for Binance Pay and Coinbase Commerce
- High precision decimal support for cryptocurrency amounts
- Blockchain transaction tracking and confirmation

## Project Structure

```
api_manager/
├── manage.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── accounts/              # Authentication
│   ├── apis/                  # API CRUD & testing
│   ├── logs/                  # Request logs
│   ├── dashboard/             # UI dashboard
│   ├── landing/               # Landing page
│   ├── payment/               # Payment gateway integration
│   └── discovery/             # API discovery
├── templates/
│   └── dashboard/
│   └── landing/
├── static/
│   └── soft-ui/
└── requirements.txt
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps
1. Navigate to the project directory:
   ```bash
   cd c:\Users\GSMOSTAD\Desktop\Api-Django\api_manager
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Setup

1. Run database migrations:
   ```bash
   python manage.py migrate
   ```

2. Create a superuser (optional, if not already created):
   ```bash
   python manage.py createsuperuser
   ```

3. Load demo data (optional):
   ```bash
   python manage.py load_demo_data
   python manage.py load_payment_demo_data
   ```

## Running the Application

Start the development server:
```bash
python manage.py runserver 8080
```

The application will be available at: http://127.0.0.1:8080/

## Key Features

### Landing Page
- Modern UI with visual effects (glow, blur, shadows)
- Role-based content (Admin/User)
- Responsive design

### API Management
- Full CRUD operations for API endpoints
- Support for all HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Request/response logging
- API testing functionality

### Payment Gateway Integration
- Support for multiple payment providers
- Transaction management
- Payment history tracking

### Authentication
- JWT-based authentication
- Role-based access control
- Token refresh functionality

## API Endpoints

### Authentication
- `POST /api/token/` - Obtain JWT token
- `POST /api/token/refresh/` - Refresh JWT token

### API Management
- `GET /api/apis/` - List all APIs
- `POST /api/apis/` - Create new API
- `GET /api/apis/{id}/` - Get specific API
- `PUT /api/apis/{id}/` - Update API
- `DELETE /api/apis/{id}/` - Delete API
- `POST /api/apis/{id}/test/` - Test API endpoint

### Payment Management
- `GET /api/payments/gateways/` - List payment gateways
- `GET /api/payments/payments/` - List payments
- `POST /api/payments/payments/create_payment/` - Create payment
- `POST /api/payments/payments/refund_payment/` - Refund payment

## Dashboard Access

- Landing Page: http://127.0.0.1:8080/
- Admin Dashboard: http://127.0.0.1:8080/dashboard/admin/
- User Dashboard: http://127.0.0.1:8080/dashboard/user/
- Django Admin: http://127.0.0.1:8080/admin/

## Cryptocurrency Payment Integration

### Core Cryptocurrency Payment Models
- **CryptoPaymentGateway Model**: Represents cryptocurrency payment gateway providers (Binance, Coinbase, etc.), stores API credentials and configuration, supports list of supported cryptocurrencies, includes test mode and active status controls
- **CryptoWallet Model**: Manages user cryptocurrency wallets, supports multiple cryptocurrency types (BTC, ETH, BNB, etc.), stores wallet addresses and public keys, tracks wallet balances with high precision
- **CryptoPayment Model**: Handles cryptocurrency transaction records, supports multiple transaction types (deposit, withdrawal, payment, refund), tracks blockchain transaction IDs, manages payment confirmations and status
- **CryptoPaymentLog Model**: Logs all cryptocurrency payment gateway interactions, records request/response data for debugging, tracks execution times and success status

### API Endpoints
- `/api/payments/crypto-gateways/` - Manage crypto payment gateways
- `/api/payments/crypto-wallets/` - Manage user crypto wallets
- `/api/payments/crypto-payments/` - Handle crypto transactions
- `/api/payments/crypto-logs/` - Access transaction logs
- `/api/payments/crypto-payments/{id}/supported_cryptos/` - Get supported cryptos for a gateway
- `/api/payments/crypto-payments/create_crypto_payment/` - Create new crypto payments
- `/api/payments/crypto-payments/{id}/confirm_crypto_payment/` - Confirm blockchain transactions

### Supported Cryptocurrencies
The system currently supports the following major cryptocurrencies:
- Bitcoin (BTC)
- Ethereum (ETH)
- Binance Coin (BNB)
- Tether (USDT)
- USD Coin (USDC)
- Litecoin (LTC)
- Bitcoin Cash (BCH)
- Dai (DAI)

### Payment Gateway Support
- **Binance Pay Integration**: Full API integration with Binance payment services, support for multiple Binance cryptocurrencies, real-time transaction monitoring
- **Coinbase Commerce Integration**: Integration with Coinbase Commerce API, support for major cryptocurrencies, payment request generation

### API Usage Examples

#### Creating a Cryptocurrency Payment
```
POST /api/payments/crypto-payments/create_crypto_payment/
{
  "gateway_id": 1,
  "crypto_type": "BTC",
  "amount": "0.01",
  "to_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
  "customer_email": "user@example.com",
  "customer_name": "John Doe",
  "description": "Payment for services"
}
```

#### Confirming a Blockchain Transaction
```
POST /api/payments/crypto-payments/{payment_id}/confirm_crypto_payment/
```

#### Getting Supported Cryptocurrencies
```
GET /api/payments/crypto-gateways/{gateway_id}/supported_cryptos/
```

## Technical Implementation

### Backend
- **Framework**: Django 6.0 with Django REST Framework
- **Database**: SQLite (with support for other databases)
- **Authentication**: JWT tokens with refresh capabilities
- **CORS**: Cross-origin resource sharing enabled
- **APIs**: RESTful API endpoints with full CRUD operations

### Frontend
- **Templates**: Django templating system
- **CSS**: Custom styling with modern UI principles
- **JavaScript**: Interactive elements and dynamic content
- **Responsive**: Mobile-first design approach

### Security
- **Authentication**: JWT-based with token refresh
- **Authorization**: Role-based access control
- **Input Validation**: Comprehensive validation for all inputs
- **CORS**: Proper configuration for cross-origin requests

### Database Models
- **Api**: Represents API endpoints with name, endpoint URL, method, headers, body
- **ApiLog**: Logs all API interactions with request/response details
- **PaymentGateway**: Payment provider configurations
- **Payment**: Payment transaction records
- **PaymentLog**: Payment interaction logs
- **DiscoveredEndpoint**: Discovered API endpoints from automated scanning
- **EndpointDiscoveryLog**: Logs of discovery operations
- **APIKeyValidationLog**: Validation attempts for API credentials
- **LandingPage**: Landing page content management

## Testing & Demo Data

The system includes management commands to load demo data:
- `python manage.py load_demo_data` - Load sample APIs
- `python manage.py load_payment_demo_data` - Load payment gateways and transactions

## Performance & Scalability

The application is designed with performance in mind:
- Optimized database queries with proper indexing
- Efficient caching strategies
- Asynchronous processing capabilities
- Scalable architecture patterns

## Troubleshooting

1. If you get a port permission error, try running on a different port:
   ```bash
   python manage.py runserver 8081
   ```

2. If you encounter any dependency issues:
   ```bash
   pip install -r requirements.txt
   ```

3. If database issues occur:
   ```bash
   python manage.py migrate
   ```

## Stopping the Server

Press `CTRL-BREAK` to stop the development server.

## Contributing

We welcome contributions to the Django API Manager project. Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.