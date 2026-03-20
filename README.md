# 🚀 Big Data Pipeline - Startup Funding Analytics

A comprehensive data pipeline for extracting, transforming, and loading startup funding data from Kaggle datasets into a PostgreSQL database, with an interactive Streamlit dashboard for market analysis and visualization.

## 📋 Project Overview

This project demonstrates end-to-end data engineering capabilities including:
- **Data Extraction**: Kaggle API integration for startup funding datasets
- **Data Transformation**: Advanced cleaning, standardization, and validation
- **Data Storage**: PostgreSQL database with optimized schema
- **Data Visualization**: Interactive Streamlit dashboard with market trends
- **Containerization**: Docker for reproducible deployment

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Kaggle API    │───▶│   ETL Pipeline  │───▶│  PostgreSQL DB  │───▶│ Streamlit App   │
│   (Data Source) │    │  (Transform)    │    │   (Storage)     │    │ (Visualization) │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

- **Backend**: Python 3.11, Pandas, SQLAlchemy
- **Database**: PostgreSQL 15
- **Frontend**: Streamlit, Plotly
- **Containerization**: Docker, Docker Compose
- **Data Source**: Kaggle API
- **Data Processing**: NumPy, Scikit-learn

## 📁 Project Structure

```
big_data_pipeline/
├── src/                          # Core application code
│   ├── config.py                 # Configuration management
│   ├── database.py               # Database operations
│   ├── data_cleaner.py           # Data cleaning utilities
│   ├── etl_pipeline.py           # Main ETL pipeline
│   └── __init__.py
├── streamlit/                    # Dashboard application
│   ├── app.py                    # Main Streamlit dashboard
│   └── run_dashboard.py         # Dashboard runner
├── sql/                          # Database schema
│   └── init_db.sql               # Database initialization
├── docker/                       # Docker configuration
│   ├── docker-compose.yml        # Multi-service setup
│   ├── Dockerfile.streamlit      # Streamlit container
│   ├── Dockerfile.etl            # ETL container
│   └── init_db.sql               # Database init for Docker
├── data/                         # Data storage
│   ├── raw/                      # Raw data files
│   └── processed/               # Processed data
├── notebooks/                    # Jupyter notebooks (optional)
├── main.py                       # CLI entry point
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ (or Docker)
- Kaggle API credentials

### 1. Clone and Setup

```bash
git clone <repository-url>
cd big_data_pipeline
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database and Kaggle credentials
```

### 3. Initialize Database

```bash
python main.py init
```

### 4. Run ETL Pipeline

```bash
# From Kaggle dataset
python main.py etl --kaggle --dataset "justinas/startup-investments"

# From CSV file
python main.py etl --csv --file "data/raw/startup_data.csv"
```

### 5. Start Dashboard

```bash
python main.py dashboard
```

Visit `http://localhost:8501` to view the dashboard.

## 🐳 Docker Deployment

### Using Docker Compose

```bash
# Start all services
cd docker
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Running ETL with Docker

```bash
# Run ETL pipeline
docker-compose run --profile etl etl python -m src.etl_pipeline

# Access dashboard
docker-compose exec streamlit streamlit run streamlit/app.py
```

## 📊 Dashboard Features

The Streamlit dashboard provides comprehensive startup funding analytics:

### 📈 Key Metrics
- Total startups tracked
- Total funding amount
- Number of funding rounds
- Average round size

### 📊 Visualizations
- **Funding Trends**: Year-over-year funding patterns
- **Deal Stage Analysis**: Distribution across funding stages
- **Top Startups**: Highest funded companies
- **Market Overview**: Industry and geographic insights

### 🎯 Interactive Features
- Real-time data refresh
- Filterable time ranges
- Deal stage selection
- Export capabilities

## 🔧 Configuration

### Database Setup

```python
# .env file
DB_HOST=localhost
DB_PORT=5432
DB_NAME=startup_funding
DB_USER=postgres
DB_PASSWORD=your_password
```

### Kaggle API

```python
# .env file
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
```

## 📋 CLI Commands

```bash
# Initialize database
python main.py init [--force]

# Run ETL pipeline
python main.py etl --kaggle --dataset "dataset_name"
python main.py etl --csv --file "file_path"

# Check status
python main.py status

# Start dashboard
python main.py dashboard [--port 8501]
```

## 🧹 Data Cleaning Features

The ETL pipeline includes comprehensive data cleaning:

### Currency Standardization
- Multi-currency support (USD, EUR, GBP, etc.)
- Amount parsing ($1.5M, €2.3B, £500K)
- Automatic USD conversion

### Deal Stage Normalization
- Standardized funding stage names
- Handles variations (Series A, Series A+, etc.)
- Comprehensive mapping of funding types

### Data Validation
- Range validation for funding amounts
- Date format standardization
- Duplicate detection and removal

## 🗄️ Database Schema

### Core Tables
- **startups**: Company information and details
- **funding_rounds**: Funding events and amounts
- **industries**: Industry classifications
- **investors**: Investor information

### Relationships
- Many-to-many: startups ↔ industries
- One-to-many: startups → funding_rounds
- Junction tables for complex relationships

## 📈 Performance Optimization

### Database Indexes
- Optimized queries with strategic indexes
- Foreign key relationships
- Composite indexes for common queries

### Batch Processing
- Configurable batch sizes
- Memory-efficient processing
- Progress tracking and logging

### Caching
- Dashboard data caching
- Database connection pooling
- Query result optimization

## 🧪 Testing and Quality

### Data Quality Checks
- Missing value analysis
- Outlier detection
- Consistency validation
- Completeness reporting

### Error Handling
- Comprehensive exception handling
- Graceful degradation
- Detailed logging
- Recovery mechanisms

## 🔍 Monitoring and Logging

### Pipeline Monitoring
- ETL progress tracking
- Performance metrics
- Error reporting
- Data quality alerts

### Dashboard Analytics
- User interaction tracking
- Performance monitoring
- Resource usage
- Error reporting

## 🚀 Production Considerations

### Security
- Environment variable management
- Database connection security
- API key protection
- Input validation

### Scalability
- Horizontal scaling support
- Database optimization
- Caching strategies
- Load balancing

### Reliability
- Health checks
- Automated recovery
- Backup procedures
- Disaster recovery

## 📚 Example Datasets

### Recommended Kaggle Datasets
- **Startup Investments**: `justinas/startup-investments`
- **Company Funding**: `arindam235/startup-funding-data`
- **Venture Capital**: `justinas/startup-investments`

### Data Format Expectations
- CSV files with startup funding information
- Columns: company_name, funding_stage, amount, date, etc.
- Multiple funding stages and currencies supported

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Database Connection Failed**
```bash
# Check PostgreSQL status
docker-compose ps postgres

# View logs
docker-compose logs postgres
```

**Kaggle API Authentication**
```bash
# Verify credentials
kaggle datasets list

# Update .env file
export KAGGLE_USERNAME=your_username
export KAGGLE_KEY=your_api_key
```

**Dashboard Not Loading**
```bash
# Check Streamlit logs
docker-compose logs streamlit

# Restart service
docker-compose restart streamlit
```

## 📞 Support

For issues and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the logs for error details

---

**🚀 Built with passion for data engineering and startup analytics!**
