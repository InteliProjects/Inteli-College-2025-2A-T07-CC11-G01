# FastAPI CRUD SQLite

This project is a simple CRUD (Create, Read, Update, Delete) application built with FastAPI and SQLite. It provides a RESTful API for managing various resources such as clients, orders, products, order items, partners, and intentions.

## Project Structure

```
fastapi-crud-sqlite
├── app
│   ├── __init__.py          # Marks the app directory as a Python package
│   ├── main.py              # Entry point of the FastAPI application
│   ├── db.py                # Database connection logic and initialization
│   ├── schemas.py           # Pydantic models for data validation and serialization
│   ├── crud.py              # Functions for interacting with the database
│   ├── utils.py             # Utility functions for the application
│   └── routers               # Directory containing API route definitions
│       ├── __init__.py      # Marks the routers directory as a Python package
│       ├── clientes.py       # API routes for managing clients
│       ├── pedidos.py        # API routes for managing orders
│       ├── produtos.py       # API routes for managing products
│       ├── itens_pedido.py   # API routes for managing order items
│       ├── parceiros.py      # API routes for managing partners
│       └── intencoes.py      # API routes for managing intentions
├── tests                     # Directory containing test cases for the API
│   └── test_api.py          # Test cases for ensuring CRUD operations work as expected
├── requirements.txt          # Lists dependencies required for the project
├── .gitignore                # Specifies files and directories to ignore by Git
└── README.md                 # Documentation for the project
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd fastapi-crud-sqlite
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the API:**
   Open your browser and navigate to `http://127.0.0.1:8000/docs` to view the interactive API documentation provided by FastAPI.

## Usage

The API provides endpoints for managing the following resources:

- **Clientes**: Create, read, update, and delete client records.
- **Pedidos**: Manage orders placed by clients.
- **Produtos**: Handle product information and inventory.
- **Itens de Pedido**: Manage items associated with each order.
- **Parceiros**: Handle partner information.
- **Intenções**: Manage customer intentions and inquiries.

## Testing

To run the tests, ensure your virtual environment is activated and execute:

```bash
pytest tests/test_api.py
```

## License

This project is licensed under the MIT License. See the LICENSE file for more details.