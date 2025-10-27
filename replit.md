# Overview

This is a comprehensive personal finance management application built with Streamlit that helps users track transactions, manage budgets, and monitor financial goals. The application provides an interactive web interface for recording income and expenses, visualizing financial data through charts and graphs, and generating PDF reports of financial activities.

## Recent Changes (October 27, 2025)

- ✅ Added PostgreSQL database persistence for all data (transactions, budgets, goals)
- ✅ Implemented monthly budgets by category with alert system (>80% warning, >100% error)
- ✅ Added CSV and PDF export functionality for transaction reports
- ✅ Created financial goals section with progress tracking and contribution system
- ✅ Implemented comparative monthly analysis with expense predictions
- ✅ Enhanced database connection with SSL support, connection pooling, and resilience features
- ✅ Fixed optional deadline bug in goals section using checkbox pattern

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Technology Choice: Streamlit**

The application uses Streamlit as the web framework for the user interface. This choice provides:

- Rapid development of interactive data applications with minimal code
- Built-in support for data visualization and charts (integrated with Plotly)
- Native Python integration without requiring JavaScript knowledge
- Automatic UI updates when data changes

The main application logic resides in `app.py`, which handles:
- Page configuration and layout (wide layout for better data visualization)
- Transaction management interface
- Budget tracking features
- Financial goal monitoring

**Visualization Strategy: Plotly**

Plotly Express and Plotly Graph Objects are used for interactive financial visualizations, enabling:
- Dynamic charts that update with new data
- Interactive features like zoom, pan, and hover tooltips
- Professional-looking graphs for expenses, income trends, and budget comparisons

## Backend Architecture

**ORM Pattern: SQLAlchemy**

The application implements SQLAlchemy as the Object-Relational Mapping layer (`database.py`), providing:

- Database-agnostic design that can work with different SQL databases
- Type-safe database operations through Python classes
- Automatic schema management and migrations
- Session-based transaction management

**Data Models:**

Three core entities represent the financial domain:

1. **Transaccion**: Records individual financial transactions (income/expenses) with date, type, category, amount, and description
2. **Presupuesto**: Stores monthly budget limits for different spending categories
3. **Objetivo**: Tracks savings goals with target amounts, current progress, and deadlines

**Database Session Management:**

The application uses a session factory pattern with:
- `get_db()`: Creates database sessions on-demand
- `close_db()`: Ensures proper cleanup of database connections
- `init_db()`: Initializes database schema with Streamlit caching to avoid repeated creation

**Category System:**

Predefined categories organize financial data:
- Expense categories: Alimentación, Transporte, Vivienda, Entretenimiento, Salud, Educación, Servicios, Otros
- Income categories: Salario, Freelance, Inversiones, Otros

This structured categorization enables budget tracking and spending analysis by category.

## Data Storage Solution

**Database Technology: PostgreSQL**

The application uses PostgreSQL as the primary database. The database connection is configured through the `DATABASE_URL` environment variable with enhanced connection settings:

- **SSL Support**: Secure connections with `sslmode=require` for PostgreSQL
- **Connection Pooling**: `pool_pre_ping=True` validates connections before use
- **Pool Recycling**: `pool_recycle=300` refreshes connections every 5 minutes to prevent stale connections
- **Error Handling**: Application halts gracefully with clear error message if DATABASE_URL is not configured

**Schema Design:**

All tables include:
- Auto-incrementing primary keys
- Created timestamp tracking (`created_at`)
- Appropriate nullable/non-nullable constraints
- Unique constraints where needed (e.g., budget categories)

## Report Generation

**PDF Export: ReportLab**

The `pdf_report.py` module provides PDF generation capabilities using ReportLab library:

- Creates formatted financial reports with custom styling
- Includes summary statistics (total income, total expenses, balance)
- Generates professional-looking documents with headers, tables, and proper formatting
- Uses in-memory buffer (`io.BytesIO`) for efficient PDF generation without filesystem access

The PDF generation supports:
- Custom color schemes matching the application theme
- Structured layout with titles, headings, and data tables
- Timestamp-based report identification

# External Dependencies

## Core Framework
- **Streamlit**: Web application framework for the user interface

## Data Processing
- **Pandas**: Data manipulation and analysis for transaction records
- **Plotly**: Interactive data visualization (plotly.express and plotly.graph_objects)

## Database Layer
- **SQLAlchemy**: ORM for database operations and schema management
- SQL database (PostgreSQL, MySQL, or other SQLAlchemy-supported databases via DATABASE_URL environment variable)

## Report Generation
- **ReportLab**: PDF generation library for financial reports

## Environment Configuration
- Requires `DATABASE_URL` environment variable to be set for database connectivity
- Application halts with error message if database is not properly configured