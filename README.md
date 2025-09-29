# Financial Document Analyzer

A comprehensive AI-powered financial document analysis platform that uses advanced machine learning and natural language processing to extract insights, perform quantitative analysis, and provide investment recommendations from financial documents.

## Features

- **Document Upload & Analysis**: Upload PDF documents for automated analysis
- **AI-Powered Insights**: Leverages GPT-4 and specialized financial analysis agents
- **Financial Metrics Calculation**: Automatic extraction of key financial ratios and metrics
- **Investment Recommendations**: Data-driven buy/hold/sell recommendations with risk assessment
- **Real-time Processing**: Asynchronous document processing with progress tracking
- **User Authentication**: Secure user management with JWT tokens
- **Export Capabilities**: Export analysis results in multiple formats
- **Responsive UI**: Modern React-based interface with real-time updates

## Tech Stack

### Backend
- **Python 3.11+**
- **FastAPI**: High-performance async web framework
- **MongoDB**: NoSQL database for document storage
- **CrewAI**: Multi-agent AI framework for complex analysis tasks
- **OpenAI GPT-4**: Advanced language model for analysis
- **Pydantic**: Data validation and serialization
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: Modern JavaScript library
- **Vite**: Fast build tool and development server
- **Redux Toolkit**: State management
- **RTK Query**: API state management and caching
- **Tailwind CSS**: Utility-first CSS framework
- **Framer Motion**: Animation library
- **React Hot Toast**: Notification system
- **Lucide React**: Icon library

## Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- MongoDB (local or cloud instance)
- OpenAI API key

## Installation & Setup

### Backend Setup

1. **Clone the repository and navigate to backend**
2. **Create a virtual environment**
3. **Install dependencies**
4. **Set up environment variables** (Create .env file with OpenAI API key, MongoDB URL, etc.)
5. **Start MongoDB**

### Frontend Setup

1. **Navigate to frontend directory**
2. **Install dependencies**
3. **Set up environment variables** (Create .env file with API URL)

## Running the Project

### Backend

1. **Activate virtual environment**
2. **Run the development server** (uvicorn command)
3. **API Documentation** available at /docs endpoint

### Frontend

1. **Start the development server** (npm run dev)

   The frontend will be available at `http://localhost:5173`

### Full Application

1. **Start backend first** (as above)
2. **Start frontend** (as above)
3. **Open browser** to `http://localhost:5173`

## AI Agent Architecture Pattern

This project implements a sophisticated **Multi-Agent Orchestration Pattern** using CrewAI, featuring a hierarchical agent system with specialized roles, advanced tool integration, and robust error handling.

### Core Architecture: Hierarchical Multi-Agent System

#### Agent Roles & Specializations

**Financial Analyst Agent** (Primary Analysis Engine)
- **Role**: Senior Financial Analyst with 15+ years of experience in equity research and investment banking
- **Goal**: Provide accurate, data-driven financial analysis and investment recommendations based on document data and market trends
- **Key Capabilities**:
  - Comprehensive financial statement analysis
  - Key ratio calculations (P/E, P/B, ROE, ROA, etc.)
  - Investment thesis development with quantitative backing
  - Risk assessment and balanced recommendations
  - Market trend analysis and competitive positioning
- **Configuration**:
  - Memory: Enabled (maintains context across analysis tasks)
  - Delegation: Enabled (can coordinate with other specialized agents)
  - Max iterations: 5 (thorough, iterative analysis)
  - Temperature: 0.1 (consistent, analytical responses)
  - Rate limit: 10 requests/minute

** Document Verifier Agent** (Quality Assurance Specialist)
- **Role**: Financial Document Compliance Specialist with regulatory expertise
- **Goal**: Verify document authenticity, completeness, and regulatory compliance
- **Key Capabilities**:
  - Document integrity and authenticity validation
  - Regulatory compliance checking (SEC, IFRS, GAAP standards)
  - Data completeness assessment and gap identification
  - Red flag detection and anomaly reporting
  - Cross-reference validation with known standards
- **Configuration**:
  - Memory: Enabled (tracks verification patterns)
  - Delegation: Disabled (independent verification authority)
  - Max iterations: 3 (focused, efficient validation)
  - Independent operation for unbiased quality control

** Investment Advisor Agent** (Strategic Portfolio Specialist)
- **Role**: Certified Investment Advisor with deep portfolio management expertise
- **Goal**: Provide comprehensive investment recommendations with detailed risk assessment and market analysis
- **Key Capabilities**:
  - Portfolio construction and optimization strategies
  - Risk tolerance assessment and asset allocation
  - Market condition analysis and timing considerations
  - Diversification recommendations and correlation analysis
  - Long-term financial goal alignment
- **Configuration**:
  - Memory: Enabled (maintains client/portfolio context)
  - Delegation: Disabled (independent strategic recommendations)
  - Max iterations: 5 (comprehensive strategy development)

** Risk Assessment Specialist** (Risk Management Expert)
- **Role**: Risk Management Specialist with quantitative risk analysis expertise
- **Goal**: Conduct thorough risk analysis of financial documents and investment opportunities
- **Key Capabilities**:
  - Multi-dimensional risk evaluation (market, credit, liquidity, operational)
  - Quantitative risk modeling and stress testing
  - Risk mitigation strategy development
  - Portfolio risk optimization and hedging recommendations
  - Regulatory risk assessment and compliance
- **Configuration**:
  - Memory: Enabled (tracks risk patterns and historical data)
  - Delegation: Disabled (independent risk authority)
  - Max iterations: 5 (detailed risk modeling)

### Advanced Tool Ecosystem

#### Primary Tools

** Financial Document Tool** (Core Processing Engine)
Advanced multi-engine PDF processing with intelligent fallback mechanisms
- **Dual Extraction Engines**: pdfplumber (table-focused) + pypdf (text-focused)
- **Intelligent Processing**:
  - Automatic table detection and formatting
  - OCR-aware processing for scanned documents
  - Page limit validation (configurable)
  - Content quality assessment
- **Error Handling**: Multi-level fallback mechanisms
- **Performance**: Optimized for large financial documents

** SerperDevTool** (Market Research & Intelligence)
- Real-time web search capabilities
- Market data and news aggregation
- Competitive intelligence gathering
- Industry trend analysis support

### Task Orchestration & Execution Patterns

#### Sequential Crew Execution
Ordered, dependent task execution with proper agent orchestration

#### Asynchronous Processing Architecture
- **ThreadPoolExecutor**: Non-blocking execution to prevent API timeouts
- **Configurable Timeouts**: Default 300s with graceful degradation
- **Resource Management**: Controlled concurrency and memory usage
- **Error Recovery**: Comprehensive exception handling and fallback paths

#### Task Definitions & Structured Outputs

** analyze_financial_document Task**
- **Input**: Query + File Path
- **Process**: Comprehensive multi-section analysis
- **Output Structure**:
  - Executive Summary
  - Key Financial Metrics & Ratios
  - Company Performance Assessment
  - Market Position & Competitive Analysis
  - Investment Recommendations with Risk Considerations
  - Future Outlook & Catalysts
  - Supporting Data & Calculations

** extract_financial_data Task**
- **Input**: File Path
- **Process**: Structured data extraction for quantitative analysis
- **Output**: Parsed financial metrics for automated calculations

### Complete Data Flow Architecture

User Upload → Document Validation → Multi-Engine Text Extraction → Agent Orchestration Pipeline → Parallel Analysis Execution → Results Aggregation & Validation → Financial Metrics Calculation → Structured Report Generation → Frontend Visualization & Export

### Key Architectural Advantages

** Specialization**: Each agent has domain-specific expertise and tools
** Collaboration**: Inter-agent delegation and knowledge sharing
** Reliability**: Multi-layer validation and error recovery
** Performance**: Asynchronous processing with resource optimization
** Scalability**: Horizontal scaling through agent specialization
** Quality**: Multi-agent verification and cross-validation
** Maintainability**: Modular design with clear separation of concerns

### Integration Patterns

**Backend Integration**:
- FastAPI async endpoints for agent orchestration
- Real-time progress streaming via WebSockets
- Result caching and retrieval optimization
- Comprehensive error boundary management

**Frontend Integration**:
- Progressive result streaming for large documents
- Interactive visualization of agent outputs
- Export capabilities for structured reports
- Real-time status updates and error handling

### Advanced Features

** Memory Management**: Persistent context across analysis sessions
** Tool Integration**: Seamless access to external data sources
** Process Optimization**: Configurable parameters for different document types
** Quality Gates**: Multi-agent validation before final output
** Fallback Mechanisms**: Alternative processing paths for edge cases
** Performance Monitoring**: Execution metrics and bottleneck identification

This architecture represents a **production-grade multi-agent system** that combines specialized AI agents with robust tool integration, creating a comprehensive financial analysis platform capable of handling complex document processing, market research, and investment recommendations with enterprise-level reliability and accuracy.

## API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration

### Documents
- `POST /api/upload` - Upload document for analysis
- `GET /api/documents` - List user documents
- `GET /api/documents/{id}` - Get specific document
- `DELETE /api/documents/{id}` - Delete document

### Analysis
- `GET /api/analysis/history` - Get analysis history
- `GET /api/analysis/{id}` - Get specific analysis

## Development

### Running Tests
Backend and frontend testing capabilities available

### Code Quality
Backend linting with pylint and frontend linting with ESLint

## Deployment

### Backend Deployment
- Use Docker for containerization
- Deploy to cloud platforms (AWS, GCP, Azure)
- Use production WSGI server (Gunicorn)

### Frontend Deployment
- Build production bundle: `npm run build`
- Deploy to static hosting (Vercel, Netlify, S3)
- Configure API base URL for production

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues, please open an issue on GitHub or contact the development team.