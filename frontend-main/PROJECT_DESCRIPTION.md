# Deal Intelligence Hub - SHAP Dashboard

## Project Description

The **Deal Intelligence Hub** is an AI-powered predictive analytics dashboard designed to help sales teams understand, interpret, and optimize deal outcomes using SHAP (SHapley Additive exPlanations) values and counterfactual analysis. The platform transforms complex machine learning model predictions into actionable business insights through intuitive visualizations and natural language interactions.

### The Problem It Solves

Sales teams often struggle with understanding why certain deals win or lose, and how to improve their win rates. Traditional analytics dashboards provide data but lack interpretability - they show *what* happened but not *why* it happened or *what could be changed* to improve outcomes. This creates a critical gap between data science insights and actionable sales strategies.

The Deal Intelligence Hub addresses this by:
- **Explaining predictions**: Using SHAP values to show which factors (features) drive deal success or failure
- **Enabling experimentation**: Allowing users to simulate "what-if" scenarios through counterfactual analysis
- **Providing natural language insights**: Using AI (Gemini) to translate technical model outputs into plain business language
- **Visualizing relationships**: Showing how different customer segments (clusters) relate to each other through interactive Venn diagrams
- **Time-based analysis**: Enabling date-specific analysis to understand trends and patterns over time

## Inspiration

This project was built to bridge the gap between advanced machine learning models and practical business decision-making. The inspiration came from recognizing that:

1. **Interpretability is crucial**: Sales teams need to understand *why* a model predicts a certain win probability, not just the number itself
2. **Experimentation drives improvement**: Teams need tools to test hypotheses and see how changes in deal characteristics would affect outcomes
3. **Natural language is more accessible**: Technical explanations need to be translated into business-friendly insights that anyone can understand
4. **Visualization enhances understanding**: Complex relationships between features, clusters, and outcomes are best understood through interactive visualizations

The project combines state-of-the-art explainable AI (SHAP) with modern web technologies to create an intuitive, powerful tool for sales intelligence.

## How It Works

### Core Functionality

The dashboard operates through several interconnected systems:

1. **Data Ingestion & Processing**
   - Connects to a FastAPI backend that serves SHAP values, cluster reports, and prediction models
   - Supports CSV file uploads for custom data analysis
   - Calendar-based filtering to analyze opportunities by specific dates

2. **SHAP Value Visualization**
   - Displays global feature importance (positive and negative drivers)
   - Shows how each feature contributes to deal outcomes
   - Allows users to filter by positive/negative impact or view both simultaneously
   - Interactive tooltips and expandable information panels for each feature

3. **Cluster Analysis**
   - Visualizes customer segments with win rates
   - Color-coded clusters (e.g., "Competitor-driven", "Engagement-driven", "Price-sensitive", "Fast-movers")
   - Shows opportunity counts and success rates per cluster
   - Interactive Venn diagrams to visualize feature intersections between clusters

4. **Natural Language Query Interface**
   - Two main modes:
     - **Interpretation Mode**: Ask questions about the data and get AI-powered explanations
     - **Compare & Experiment Mode**: Test scenarios and see how changes would affect predictions
   - Users can add specific features or clusters to their queries for context
   - Powered by Google's Gemini AI for intelligent responses

5. **Counterfactual Analysis**
   - Users can modify feature values and see predicted impact
   - Shows which tuples (data points) would change classification
   - Provides AI-generated analysis of scenario changes
   - Visual comparison of original vs. modified predictions

### Architecture & Workflow

```
┌─────────────────┐
│   React Frontend │
│  (SHAPDashboard) │
└────────┬─────────┘
         │
         │ HTTP Requests
         │
┌────────▼─────────┐
│  FastAPI Backend │
│  (Python/ML)     │
└────────┬─────────┘
         │
         │ Model Inference
         │
┌────────▼─────────┐
│  ML Models +     │
│  SHAP Explainer  │
└──────────────────┘
```

**User Workflow:**
1. User selects a date from the calendar (or uploads CSV)
2. Dashboard fetches global SHAP values and cluster data from API
3. User explores features and clusters, optionally adding them to query context
4. User asks a natural language question or creates a scenario
5. Frontend sends query to backend with context (features, clusters, API key)
6. Backend processes query using Gemini AI and returns interpretation/prediction
7. Results displayed with visualizations and interactive elements

### Key Features

- **Global SHAP Variables Panel**: Shows top positive and negative drivers affecting deal outcomes
- **Cluster Visualization**: Interactive cards showing customer segments with win rates and opportunity counts
- **Venn Diagram Modal**: Visual representation of feature intersections across clusters
- **Natural Language Query Interface**: Ask questions in plain language, get AI-powered answers
- **Scenario Comparison**: Test "what-if" scenarios and see predicted impacts
- **Date-based Filtering**: Analyze opportunities by specific dates
- **CSV Upload**: Import custom datasets for analysis
- **Feature/Cluster Context Builder**: Add specific features or clusters to queries for more targeted analysis
- **Export Functionality**: Download reports and analysis results

## Tech Stack

### Frontend
- **React 18.2.0**: Modern UI library for building interactive components
- **Vite 4.4.5**: Fast build tool and development server
- **Tailwind CSS 3.3.3**: Utility-first CSS framework for rapid UI development
- **Lucide React 0.263.1**: Icon library for consistent visual elements
- **PostCSS & Autoprefixer**: CSS processing and vendor prefixing

### Backend (Referenced)
- **FastAPI**: Python web framework for API endpoints
- **SHAP Library**: For calculating and serving SHAP values
- **Google Gemini AI**: For natural language processing and interpretation
- **Machine Learning Models**: Predictive models for deal outcome prediction

### Development Tools
- **Node.js & npm**: Package management and build tools
- **Git**: Version control

### APIs & Services
- **Custom FastAPI Backend** (`http://127.0.0.1:8000`): 
  - `/health` - Health check endpoint
  - `/shap_global` - Global SHAP feature importance
  - `/cluster-report` - Customer cluster analysis
  - `/interpret` - SHAP value interpretation
  - `/interpret-question` - Natural language question answering
  - `/predict-scenario` - Counterfactual scenario prediction
  - `/prompt-template` - Prompt template management

## Implementation Details

### System Design

**Component Architecture:**
- **App.jsx**: Root component with ErrorBoundary wrapper
- **SHAPDashboard.jsx**: Main orchestrator component (1,792 lines) managing all state and interactions
- **VennDiagramModal.jsx**: Specialized component for visualizing feature intersections
- **ErrorBoundary.jsx**: Error handling and graceful degradation
- **api.js**: Centralized API service layer with error handling

**State Management:**
- React hooks (`useState`, `useEffect`, `useCallback`) for local state
- Complex state includes:
  - Selected clusters and tuples
  - User queries and analysis results
  - Loading and error states
  - UI preferences (tabs, views, expanded panels)
  - Prompt context (selected features/clusters)
  - Date selection and CSV file state

**Data Flow:**
1. Component mounts → Fetch global SHAP and clusters
2. User interactions → Update local state
3. Query submission → API call with context
4. Response processing → Update analysis state
5. UI re-render → Display results with visualizations

### Key Features Implementation

**1. SHAP Value Display**
- Separates positive and negative drivers
- Calculates importance percentages from API responses
- Supports filtering (positive only, negative only, or both)
- Expandable info panels for each feature
- Add-to-prompt functionality for contextual queries

**2. Cluster Analysis**
- Fetches cluster data with win rates and opportunity counts
- Color-coded visualization with interactive cards
- Expandable cluster information
- Venn diagram generation for feature intersections
- Add-to-prompt functionality

**3. Natural Language Interface**
- Two-tab system: "Interpretation" and "Compare & Experiment"
- Context builder: Users can add features/clusters to queries
- API key support for Gemini AI integration
- Loading states and error handling
- Response formatting and display

**4. Counterfactual Analysis**
- Feature modification interface with increment/decrement controls
- Scenario prediction API integration
- Tuple comparison visualization
- AI-generated analysis of changes
- Summary of perturbed features

**5. Calendar & Date Filtering**
- Custom calendar component
- Date selection with opportunity count display
- Future date handling (no data available)
- Report download functionality

**6. CSV Upload**
- Drag-and-drop file upload
- File validation (CSV only)
- Visual feedback for drag state
- File management (remove uploaded file)

### Challenges Faced & Solutions

**Challenge 1: CORS Configuration**
- **Problem**: Backend returning `405 Method Not Allowed` for OPTIONS requests
- **Solution**: Documented CORS middleware configuration in `CORS_FIX.md`, ensuring FastAPI backend properly handles preflight requests

**Challenge 2: Complex State Management**
- **Problem**: Managing multiple interdependent states (tabs, views, selections, queries)
- **Solution**: Used React hooks with careful state organization, `useCallback` for memoization, and clear state update patterns

**Challenge 3: API Error Handling**
- **Problem**: Network errors, CORS issues, and API failures need graceful handling
- **Solution**: Implemented `safeFetch` wrapper with comprehensive error detection and user-friendly error messages

**Challenge 4: Large Component Size**
- **Problem**: SHAPDashboard component grew to 1,792 lines
- **Solution**: Organized into logical sections with clear comments, used sub-components (VennDiagramModal), and maintained separation of concerns

**Challenge 5: Dynamic Data Mapping**
- **Problem**: API responses may have different formats
- **Solution**: Implemented flexible mapping logic that handles multiple response formats, with fallbacks and validation

**Challenge 6: Venn Diagram Rendering**
- **Problem**: Complex calculations for multiple cluster intersections
- **Solution**: Created specialized component with pan/zoom functionality, intersection detection, and interactive region highlighting

**Challenge 7: Real-time UI Updates**
- **Problem**: Loading states and data updates need smooth transitions
- **Solution**: Implemented loading indicators, preserved previous results during new queries, and used conditional rendering

## Screenshots / Demo Video

### Key Visual Elements

1. **Main Dashboard Layout**
   - Left sidebar: Calendar and CSV upload
   - Main area: Two-column grid with SHAP variables and clusters
   - Top tabs: "Interpretation" and "Compare & Experiment"
   - Query interface: Natural language input with context builder

2. **SHAP Variables Panel**
   - Positive drivers (green) with importance percentages
   - Negative drivers (red) with impact values
   - Expandable information tooltips
   - Add-to-prompt buttons

3. **Cluster Cards**
   - Color-coded clusters with win rates
   - Opportunity counts
   - Expandable descriptions
   - Venn diagram access buttons

4. **Venn Diagram Modal**
   - Interactive SVG visualization
   - Pan and zoom functionality
   - Intersection highlighting
   - Feature lists per region

5. **Query Results**
   - AI-generated interpretations
   - Scenario comparison tables
   - Feature change summaries
   - Context information display

*Note: Actual screenshots should be added here showing the dashboard in action, including the calendar, SHAP variables, clusters, query interface, and results.*

## Accomplishments

### Technical Achievements

1. **Comprehensive Integration**: Successfully integrated multiple complex systems:
   - SHAP value calculations and visualization
   - Machine learning model predictions
   - Google Gemini AI for natural language processing
   - FastAPI backend with proper error handling

2. **User Experience Excellence**:
   - Intuitive interface that makes complex ML concepts accessible
   - Smooth interactions with loading states and error handling
   - Responsive design with Tailwind CSS
   - Accessible UI with proper ARIA labels

3. **Robust Error Handling**:
   - Network error detection and user-friendly messages
   - CORS issue documentation and solutions
   - Graceful degradation when API is unavailable
   - Error boundary for React component errors

4. **Advanced Visualizations**:
   - Custom Venn diagram component with pan/zoom
   - Interactive cluster visualizations
   - Dynamic SHAP value charts
   - Calendar-based data filtering

5. **Flexible Architecture**:
   - Modular component structure
   - Centralized API service layer
   - Reusable UI components
   - Easy to extend and maintain

### Business Value

1. **Interpretability**: Transforms black-box ML predictions into understandable insights
2. **Actionability**: Enables experimentation and scenario testing
3. **Accessibility**: Natural language interface removes technical barriers
4. **Efficiency**: Centralized dashboard reduces need to switch between multiple tools
5. **Insight Quality**: AI-powered interpretations provide deeper understanding than raw data

## Lessons Learned

### Technical Lessons

1. **API Design Matters**: Clear API contracts and consistent response formats significantly simplify frontend development. Handling multiple response formats added complexity that could have been avoided.

2. **State Management Complexity**: As features grow, state management becomes critical. Using React hooks effectively requires careful planning to avoid prop drilling and unnecessary re-renders.

3. **Error Handling is Essential**: Comprehensive error handling (network, CORS, API errors) is not optional - it's critical for production applications. Users need clear, actionable error messages.

4. **Component Size vs. Maintainability**: Large components (1,792 lines) work but require discipline. Clear organization, comments, and logical sections help, but breaking into smaller components when possible is better.

5. **CORS is Tricky**: CORS issues can be frustrating. Proper backend configuration is essential, and having clear documentation helps future developers.

6. **Loading States Improve UX**: Users appreciate feedback during async operations. Loading indicators and preserved previous results create a better experience.

### Process Lessons

1. **Documentation During Development**: Creating `CORS_FIX.md` during development was valuable. Documenting solutions as you find them saves time later.

2. **Mock Data is Valuable**: Having mock data (`mockData.js`) enabled frontend development to proceed independently of backend completion.

3. **Iterative Design**: The dashboard evolved through multiple iterations. Starting with core features and adding complexity gradually worked well.

4. **User-Centric Design**: Focusing on making ML concepts accessible to non-technical users drove many design decisions and improved the final product.

5. **API Abstraction**: Creating a centralized API service (`api.js`) made it easy to update endpoints and handle errors consistently.

## Future Improvements

### Planned Features

1. **Enhanced Visualizations**
   - More chart types (line charts for trends, heatmaps for correlations)
   - Interactive drill-down capabilities
   - Export visualizations as images/PDFs
   - Customizable dashboard layouts

2. **Advanced Analytics**
   - Historical trend analysis
   - Predictive forecasting
   - Anomaly detection
   - Comparative analysis across time periods

3. **User Experience Enhancements**
   - User authentication and profiles
   - Saved queries and bookmarks
   - Customizable views and preferences
   - Dark mode support
   - Mobile-responsive design improvements

4. **Data Management**
   - Real-time data updates
   - Data refresh scheduling
   - Multiple data source support
   - Data validation and quality checks

5. **Collaboration Features**
   - Share analyses with team members
   - Comments and annotations
   - Export reports with custom branding
   - Integration with CRM systems

6. **AI Enhancements**
   - More sophisticated prompt engineering
   - Context-aware suggestions
   - Automated insights generation
   - Multi-language support

### Scaling Ideas

1. **Performance Optimization**
   - Implement virtual scrolling for large datasets
   - Add caching for frequently accessed data
   - Optimize bundle size with code splitting
   - Implement service workers for offline capability

2. **Backend Improvements**
   - GraphQL API for flexible data fetching
   - WebSocket support for real-time updates
   - Batch processing for large queries
   - Rate limiting and API versioning

3. **Infrastructure**
   - Docker containerization
   - CI/CD pipeline setup
   - Automated testing (unit, integration, E2E)
   - Monitoring and logging (Sentry, DataDog)

4. **Data Pipeline**
   - Automated data ingestion
   - Data quality monitoring
   - Feature store integration
   - Model versioning and A/B testing

### Technical Debt

1. **Component Refactoring**: Break down large components into smaller, more maintainable pieces
2. **Type Safety**: Consider migrating to TypeScript for better type safety
3. **Testing**: Add comprehensive test coverage (Jest, React Testing Library)
4. **Documentation**: Expand inline documentation and create developer guides
5. **Accessibility**: Conduct full accessibility audit and implement improvements

## Team Information

### Project Structure

This project was developed as part of the **Schneider Electric Deal Intelligence Hub** initiative, focusing on bringing explainable AI to sales analytics.

### Roles & Contributions

*Note: Update this section with actual team member information, roles, and contributions.*

**Example Structure:**
- **Frontend Developer**: Implemented React dashboard, UI components, API integration
- **Backend Developer**: Built FastAPI endpoints, SHAP integration, ML model serving
- **Data Scientist**: Developed SHAP explanations, cluster analysis, predictive models
- **UI/UX Designer**: Designed user interface, user flows, visualizations
- **Product Manager**: Defined requirements, user stories, feature prioritization

### Credits

- **SHAP Library**: For explainable AI capabilities
- **Google Gemini AI**: For natural language processing
- **React Team**: For the excellent React framework
- **Tailwind CSS**: For the utility-first CSS framework
- **Lucide**: For the icon library

### Acknowledgments

Special thanks to the Schneider Electric team for their support and feedback during development.

---

**Project Repository**: [Add repository URL]  
**Live Demo**: [Add demo URL if available]  
**Documentation**: [Add documentation URL if available]  
**Last Updated**: [Current Date]

