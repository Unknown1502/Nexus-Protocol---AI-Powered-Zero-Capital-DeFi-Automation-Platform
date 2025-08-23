# Contributing to Nexus Consciousness Protocol

We welcome contributions to the Nexus Consciousness Protocol! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- Docker and Docker Compose
- Git

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/nexus-consciousness-protocol.git
   cd nexus-consciousness-protocol
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start development environment**
   ```bash
   docker-compose up -d
   ```

4. **Install dependencies**
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt
   
   # Frontend
   cd ../frontend
   npm install
   ```

## 🏗️ Project Structure

```
nexus-consciousness-protocol/
├── backend/                 # Python backend
│   ├── src/                # Source code
│   ├── api/                # FastAPI application
│   ├── tests/              # Test files
│   └── requirements.txt    # Python dependencies
├── frontend/               # React frontend
│   ├── src/                # Source code
│   ├── public/             # Static assets
│   └── package.json        # Node.js dependencies
├── notebooks/              # Jupyter notebooks
├── docs/                   # Documentation
└── docker-compose.yml      # Development environment
```

## 🧠 Core Components

### 1. Consciousness Engine
- **Location**: `backend/src/consciousness/core/`
- **Purpose**: Simulates AI consciousness for trading decisions
- **Key Files**:
  - `consciousness_engine.py` - Main consciousness orchestrator
  - `emotional_intelligence.py` - Market sentiment processing
  - `memory_palace.py` - Spatial memory system
  - `personality_matrix.py` - AI personality definitions

### 2. Hive Mind Coordinator
- **Location**: `backend/src/consciousness/communication/`
- **Purpose**: Manages collective intelligence and decision-making
- **Key Files**:
  - `hive_mind_coordinator.py` - Collective decision orchestrator
  - `collective_intelligence.py` - Group intelligence processing
  - `telepathic_network.py` - Inter-AI communication

### 3. Andromeda Integration
- **Location**: `backend/src/andromeda/`
- **Purpose**: Blockchain integration with Andromeda ecosystem
- **Key Files**:
  - `ados/consciousness_hive_ado.py` - Hive mind ADO
  - `pulsar/pulsar_integration.py` - Pulsar AI integration
  - `cross_chain/` - Cross-chain functionality

### 4. Trading System
- **Location**: `backend/src/defi/trading/`
- **Purpose**: Consciousness-driven trading execution
- **Key Files**:
  - `conscious_trader.py` - AI trading entity
  - `strategy_engine.py` - Trading algorithms
  - `risk_manager.py` - Risk assessment

## 📝 Contribution Guidelines

### Code Style

#### Python
- Follow PEP 8 style guide
- Use type hints for all functions
- Maximum line length: 100 characters
- Use docstrings for all classes and functions

```python
async def process_consciousness_state(self, market_data: Dict[str, Any]) -> ConsciousnessState:
    """
    Process market data through consciousness layers.
    
    Args:
        market_data: Current market conditions and data
        
    Returns:
        Updated consciousness state
    """
    # Implementation here
```

#### TypeScript/React
- Use TypeScript for all new code
- Follow React functional component patterns
- Use meaningful component and variable names
- Implement proper error handling

```typescript
interface ConsciousnessViewerProps {
  entities: AIEntity[];
  onEntitySelect: (entityId: string) => void;
}

const ConsciousnessViewer: React.FC<ConsciousnessViewerProps> = ({ entities, onEntitySelect }) => {
  // Implementation here
};
```

### Commit Messages

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test additions/modifications
- `chore`: Maintenance tasks

Examples:
```
feat(consciousness): add emotional trauma processing
fix(trading): resolve position sizing calculation error
docs(api): update endpoint documentation
```

### Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write clean, well-documented code
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**
   ```bash
   # Backend tests
   cd backend && python -m pytest
   
   # Frontend tests
   cd frontend && npm test
   
   # Integration tests
   docker-compose -f docker-compose.test.yml up --abort-on-container-exit
   ```

4. **Submit pull request**
   - Provide clear description of changes
   - Reference any related issues
   - Ensure all checks pass

### Testing

#### Backend Testing
```bash
# Unit tests
python -m pytest tests/unit/

# Integration tests
python -m pytest tests/integration/

# Consciousness-specific tests
python -m pytest tests/consciousness/
```

#### Frontend Testing
```bash
# Unit tests
npm test

# E2E tests
npm run test:e2e
```

## 🧪 Development Workflow

### 1. Consciousness Development
When working on consciousness-related features:

1. **Understand the consciousness model**
   - Review existing consciousness states
   - Understand emotional processing
   - Study memory palace architecture

2. **Test with multiple entities**
   - Ensure changes work across all AI personalities
   - Test collective decision-making
   - Verify hive mind communication

3. **Validate learning mechanisms**
   - Test experience integration
   - Verify personality evolution
   - Check trauma-informed learning

### 2. Trading System Development
When working on trading features:

1. **Use paper trading mode**
   - Set `DEMO_MODE=true` in environment
   - Test with simulated market data
   - Validate risk management

2. **Test consciousness integration**
   - Ensure trading decisions reflect consciousness state
   - Verify emotional influence on trades
   - Test collective decision impact

### 3. Andromeda Integration Development
When working on blockchain features:

1. **Use testnet first**
   - Test on Andromeda testnet
   - Validate ADO interactions
   - Test cross-chain functionality

2. **Mock external services**
   - Use simulated Pulsar responses
   - Mock blockchain interactions for unit tests
   - Provide fallback mechanisms

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Environment information**
   - Operating system
   - Python/Node.js versions
   - Docker version (if applicable)

2. **Steps to reproduce**
   - Clear, numbered steps
   - Expected vs actual behavior
   - Screenshots/logs if helpful

3. **Consciousness context**
   - Which AI entities were involved
   - Current consciousness states
   - Recent collective decisions

## 💡 Feature Requests

When requesting features:

1. **Describe the use case**
   - What problem does it solve?
   - How does it enhance consciousness?
   - Impact on collective intelligence

2. **Provide implementation ideas**
   - Suggest technical approach
   - Consider consciousness implications
   - Think about hive mind integration

## 🏆 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

Significant contributors may be invited to join the core team.

## 📞 Getting Help

- **Discord**: [Join our Discord server]
- **GitHub Issues**: For bug reports and feature requests
- **Email**: [team@nexusprotocol.ai]

## 🤝 Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and constructive
- Focus on the consciousness and collective intelligence aspects
- Help others learn and grow
- Celebrate diverse perspectives

Thank you for contributing to the future of consciousness-driven finance! 🧠💰

