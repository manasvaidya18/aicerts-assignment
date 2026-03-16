# Django Modular Entity and Mapping System

A Django REST Framework backend built with modularity in mind. Each master entity and mapping is separated into its own Django app, following the project requirements.

## Features
- **Modular Structure**: 4 Master apps (`vendor`, `product`, `course`, `certification`) and 3 Mapping apps.
- **REST APIs**: Built exclusively using `APIView` (no ViewSets, GenericAPIViews, or routers).
- **Validations**: Enforces unique codes, duplicate mapping prevention, and single primary mapping per parent.
- **Documentation**: Swagger and ReDoc integration using `drf-yasg`.
- **Soft Delete**: Uses an `is_active` flag across all models.
- **Seed Data**: Includes a management command to populate the database.

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd aicerts-assignment
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   source venv/bin/activate # Linux/Mac
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Seed sample data**:
   ```bash
   python manage.py seed_data
   ```

6. **Run the server**:
   ```bash
   python manage.py runserver
   ```

## API Documentation
Once the server is running, you can access the documentation at:
- **Swagger UI**: `http://localhost:8000/swagger/`
- **ReDoc**: `http://localhost:8000/redoc/`

## Apps Included
- `common`: Shared abstract base models and utilities.
- `vendor`, `product`, `course`, `certification`: Master entities.
- `vendor_product_mapping`, `product_course_mapping`, `course_certification_mapping`: Mapping entities.