# AI Data Agent

A production-grade, end-to-end application for intelligent data ingestion and transformation. Paste a URL (CSV/XLS/XLSX/ODS/ZIP/JSON/API/PDF tables) with natural-language instructions, and the system will fetch, infer schema, normalize, and structure it into clean tabular datasets.

Built specifically for UK Government and Treasury contexts, handling ONS/OECD data patterns with audit trails, reproducible pipelines, and accessible UI following GDS patterns.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git
- libmagic (install with `brew install libmagic` on macOS)

### Option 1: Automatic Setup (Recommended)

```bash
# Clone the repository
git clone <repo-url>
cd ai-data-agent

# One-command setup and start
./dev-setup.sh
# Edit .env with your OpenAI API key
./start.sh

# Test the system (optional)
./test_running_system.py

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Documentation: http://localhost:8000/docs
```

### Option 2: Manual Setup

```bash
# Setup development environment
./dev-setup.sh

# Edit .env with your OpenAI API key
cp .env.example .env
# Add your OpenAI API key to .env

# Start development servers
make dev
# Or use: ./start.sh for automatic startup
```

### Option 3: Docker (Optional)

```bash
# For containerized deployment
make docker-up
```

## 🏗️ Architecture

### System Overview
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React UI      │───▶│   FastAPI        │───▶│   PostgreSQL    │
│   (Frontend)    │    │   (Backend)      │    │   (Metadata)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │   AI Agent       │───▶│   Parquet       │
                       │   (LLM + Tools)  │    │   (Data)        │
                       └──────────────────┘    └─────────────────┘
```

### Agent Flow
```
User Input (URL + Prompt) 
  ↓
Planner (LLM) → Structured Plan
  ↓
Executor → Tool Chain:
  - fetch → detect_format → parse → profile
  - propose_schema → normalise → validate → load
  ↓
Evaluator → Quality Check
  ↓
Recipe (YAML) → Reproducible Pipeline
```

## 🛠️ Features

### Core Capabilities
- **Smart Ingestion**: Auto-detect and parse CSV, Excel, JSON, PDF tables, ZIP archives
- **Schema Mapping**: AI-powered canonical schema mapping with UK data patterns
- **Data Quality**: Comprehensive validation using Pandera with quality reports
- **Reproducibility**: YAML recipes for deterministic pipeline re-runs
- **Real-time Updates**: WebSocket streaming of job progress
- **Audit Trails**: Complete lineage tracking for governance

### UK Government Context
- **ONS Data Patterns**: Multi-row headers, footnotes, special missing codes
- **Region Mapping**: Automatic mapping to NUTS codes
- **Currency Handling**: UK number formats (£, commas as thousands)
- **Licence Detection**: OGL/OECD licence identification
- **Accessible UI**: Following GDS design patterns

## 📊 Supported Data Sources

| Format | Features | Example Use Cases |
|--------|----------|-------------------|
| **CSV** | Delimiter detection, encoding handling, UK number formats | ONS statistical releases |
| **Excel/XLSX** | Multi-sheet, merged cells, header flattening | Treasury spreadsheets |
| **JSON** | Nested structure flattening, API responses | OECD data APIs |
| **PDF Tables** | Table extraction with confidence scoring | Published reports |
| **ZIP Archives** | Automatic extraction and file selection | Data bundles |
| **HTML Tables** | Web scraping with table detection | Online datasets |

## 🔧 Configuration

### Environment Variables

```bash
# Backend Configuration
DATABASE_URL=postgresql://aidata:aidata123@localhost:5432/aidata
STORAGE_PATH=./data
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview
MAX_FETCH_SIZE_MB=150
ALLOWED_DOMAINS=*  # or comma-separated allowlist

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:8000
```

### LLM Providers
Currently supports:
- **OpenAI**: GPT-4 Turbo (recommended)
- **Azure OpenAI**: Enterprise deployments
- **Local Models**: Via Ollama (experimental)

## 📖 Usage Examples

### 1. ONS Regional GDP Data
```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_url": "https://ons.gov.uk/regional-gdp.xlsx",
    "user_prompt": "Extract regional GDP (NUTS1), 2015-2024, long format. Normalise monetary values to GBP million. Columns: region, nuts1_code, year, gdp_gbp_mn.",
    "dataset_name": "ons_gdp_regions"
  }'
```

### 2. OECD Employment API
```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_url": "https://stats.oecd.org/api/employment",
    "user_prompt": "Pull employment rate by country and year; output columns country_iso3, year, employment_rate_pct. Ensure country codes map to ISO3.",
    "dataset_name": "oecd_employment"
  }'
```

### 3. UK Formatted CSV
```bash
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_url": "https://example.com/uk-data.csv",
    "user_prompt": "Parse CSV with UK formatting: decimals use '.', thousands ',', treat '..' as missing, ensure year is integer [1990-2025].",
    "dataset_name": "uk_formatted_data"
  }'
```

## 🧪 Testing

### Run Test Suite
```bash
# All tests
make test

# Backend only
cd backend && pytest

# Frontend only  
cd frontend && npm test

# Integration tests
cd backend && pytest tests/test_integration.py -v
```

### Test with Sample Data
```bash
# Start demo with sample ONS data
make demo

# Test ingestion with fixture
curl -X POST http://localhost:8000/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "source_url": "file://./backend/app/fixtures/sample_ons_data.csv",
    "user_prompt": "Convert to long format with columns: region, year, gdp_value",
    "dataset_name": "test_sample"
  }'
```

## 🔍 API Documentation

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/ingest` | Create ingestion job |
| `GET` | `/api/jobs/{id}` | Get job status |
| `GET` | `/api/jobs/{id}/preview` | Preview results |
| `GET` | `/api/datasets` | List datasets |
| `GET` | `/api/datasets/{id}/download` | Download dataset |
| `GET` | `/api/recipes/{id}` | Get recipe |
| `PUT` | `/api/recipes/{id}` | Update and re-run |
| `WS` | `/api/stream/jobs/{id}` | Real-time updates |

Full API documentation available at `http://localhost:8000/docs`

## 🏛️ Governance & Compliance

### Audit Trails
- Complete job execution logs
- Data lineage tracking
- Recipe versioning with SHA-256 hashes
- User action logging

### Data Quality
- Automated validation rules
- Quality score calculation (target: ≥95%)
- Issue detection and reporting
- PII detection warnings

### Security
- Domain allowlisting
- File size limits
- Input sanitization
- No credential storage in logs

## 🚀 Deployment

### Production Deployment
```bash
# Build production images
make docker-build

# Deploy with environment-specific config
docker-compose -f docker-compose.prod.yml up -d

# Health checks
curl http://localhost:8000/healthz
curl http://localhost:8000/readyz
```

### Kubernetes (Optional)
```bash
# Apply manifests
kubectl apply -f infra/k8s/

# Check status
kubectl get pods -l app=ai-data-agent
```

## 🛠️ Development

### Project Structure
```
ai-data-agent/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── agent/          # AI agent and tools
│   │   ├── api/            # REST endpoints
│   │   ├── core/           # Configuration
│   │   ├── models/         # Data models
│   │   └── services/       # Business logic
│   └── tests/              # Test suite
├── frontend/               # React TypeScript frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Route pages
│   │   ├── api/            # API client
│   │   └── types/          # TypeScript types
└── docs/                   # Documentation
```

### Adding New Tools
1. Create tool class in `backend/app/agent/tools/`
2. Inherit from `BaseTool` and implement `execute()`
3. Register in `AgentExecutor.tools`
4. Add to planner prompt templates

### Code Quality
```bash
# Linting and formatting
make lint

# Type checking
cd backend && mypy .

# Pre-commit hooks
pre-commit install
```

## 📈 Performance

### Benchmarks
- **CSV Processing**: ~1M rows/minute
- **Excel Parsing**: ~500K rows/minute  
- **Schema Inference**: ~10 seconds for typical datasets
- **Quality Validation**: ~2M rows/minute

### Scaling
- Horizontal scaling via multiple workers
- Database connection pooling
- Async processing with background tasks
- Caching for repeated operations

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow existing code style
- Add tests for new features
- Update documentation
- Ensure all checks pass

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [docs/](docs/)
- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions

## 🙏 Acknowledgments

- Built for UK Government and Treasury data patterns
- Inspired by ONS and OECD statistical practices
- Following GDS design principles
- Powered by OpenAI GPT-4