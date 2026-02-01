# Deal Intelligence Hub - SHAP Dashboard

Análisis predictivo impulsado por IA con SHAP + Contrafactuales

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/
│   │   └── SHAPDashboard.jsx  # Main dashboard component
│   ├── data/
│   │   └── mockData.js     # Mock data (drivers, clusters, opportunities, queries)
│   ├── App.jsx             # Main app component
│   ├── index.jsx            # Entry point
│   └── index.css            # Global styles with Tailwind
├── package.json
├── vite.config.js          # Vite configuration
├── tailwind.config.js       # Tailwind CSS configuration
└── postcss.config.js        # PostCSS configuration
```

## Features

- **Global SHAP Variables**: Visualización de las variables globales más importantes
- **Interactive Charts**: Gráficas dinámicas basadas en la oportunidad seleccionada
- **Cluster Analysis**: Visualización de clusters con win rates
- **Counterfactual Analysis**: Análisis contrafactual con explicaciones
- **Natural Language Queries**: Interfaz para hacer preguntas en lenguaje natural

## Installation

1. Install dependencies:
```bash
npm install
```

## Development

Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:5173`

## Build

Build for production:
```bash
npm run build
```

Preview production build:
```bash
npm run preview
```

## Technologies

- **React 18**: UI library
- **Vite**: Build tool and dev server
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Icon library

## Components

### SHAPDashboard
Main component that orchestrates the entire dashboard:
- Manages state for selected opportunity, queries, and analysis
- Handles user interactions and API simulations
- Renders all dashboard sections

### Data Structure
Mock data is organized in `src/data/mockData.js`:
- `globalDrivers`: Global SHAP feature importance
- `clusters`: Customer segment clusters
- `opportunities`: Deal opportunities with SHAP values
- `exampleQueries`: Example natural language queries
