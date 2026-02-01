import React, { useState, useCallback, useEffect } from 'react';
import { BarChart3, TrendingUp, TrendingDown, Sparkles, Target, MessageSquare, Send, Loader2, Users, ChevronRight, ChevronLeft, ChevronDown, ArrowLeft, Info, Plus, X, Check, Calendar, Upload, FileText, Download, AlertCircle, GitBranch } from 'lucide-react';
import apiService from '../services/api.js';
import { exampleQueries } from '../data/mockData.js';
import VennDiagramModal from './VennDiagramModal.jsx';

const SHAPDashboard = () => {
  const [selectedCluster, setSelectedCluster] = useState(null);
  const [selectedTuple, setSelectedTuple] = useState(null); // Selected tuple in compare tab
  const [userQuery, setUserQuery] = useState('');
  const [analysis, setAnalysis] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('ask'); // 'ask' or 'compare'
  const [promptTab, setPromptTab] = useState('interpretation'); // 'interpretation' or 'compare'
  const [variablesView, setVariablesView] = useState(null); // null = both, 'positive' = only positive, 'negative' = only negative
  const [showAllVariables, setShowAllVariables] = useState(false);
  const [expandedInfo, setExpandedInfo] = useState(null); // Track which driver's info is expanded (format: 'positive-0' or 'negative-0')
  const [expandedClusterInfo, setExpandedClusterInfo] = useState(null); // Track which cluster's info is expanded
  const [expandedClusterData, setExpandedClusterData] = useState(false); // Track if "Datos Completos del Cluster" is expanded
  const [promptItems, setPromptItems] = useState([]); // Track items added to prompt (clusters and variables)
  const [showVennModal, setShowVennModal] = useState(false); // Control Venn diagram modal
  const [vennType, setVennType] = useState('positive'); // 'positive' or 'negative'
  const [selectedDate, setSelectedDate] = useState(new Date()); // Selected date from calendar
  const [csvFile, setCsvFile] = useState(null); // Uploaded CSV file
  const [isDragging, setIsDragging] = useState(false); // Track drag state for file drop
  
  // API data state
  const [globalDrivers, setGlobalDrivers] = useState({ positive: [], negative: [] });
  const [clusters, setClusters] = useState([]);
  const [isLoadingData, setIsLoadingData] = useState(true);
  const [isLoadingClusters, setIsLoadingClusters] = useState(true);
  const [error, setError] = useState(null);
  const [apiKey, setApiKey] = useState(null); // Store API key if needed
  
  // Mock data for opportunity sales per day (in a real app, this would come from the CSV or API)
  const getOpportunityCountForDate = (date) => {
    // Mock: return different counts based on date
    const day = date.getDate();
    const mockCounts = {
      1: 45, 2: 52, 3: 38, 4: 61, 5: 47, 6: 55, 7: 42,
      8: 49, 9: 58, 10: 44, 11: 51, 12: 39, 13: 56, 14: 48,
      15: 53, 16: 47
    };
    return mockCounts[day] || 0;
  };
  
  // Fetch global SHAP values
  const fetchGlobalSHAP = useCallback(async () => {
    try {
      setIsLoadingData(true);
      setError(null);
      console.log('fetchGlobalSHAP: Starting...');
      const data = await apiService.getGlobalSHAP();
      console.log('fetchGlobalSHAP: Received data', data);
      
      // Map API response to component format
      const positiveDrivers = (data.feature_positivas || []).map(f => ({
        feature: f.feature,
        importance: f.percentage_value_of_effect_on_the_model / 100, // Convert percentage to decimal
        impact: 'positive',
        cluster: 'All',
        info: f.description || ''
      }));
      
      const negativeDrivers = (data.feature_negativas || []).map(f => ({
        feature: f.feature,
        importance: Math.abs(f.percentage_value_of_effect_on_the_model / 100), // Convert percentage to decimal
        impact: 'negative',
        cluster: 'All',
        info: f.description || ''
      }));
      
      console.log('fetchGlobalSHAP: Mapped drivers', { positive: positiveDrivers.length, negative: negativeDrivers.length });
      setGlobalDrivers({ positive: positiveDrivers, negative: negativeDrivers });
    } catch (err) {
      console.error('Error fetching global SHAP:', err);
      console.error('Error details:', {
        message: err.message,
        stack: err.stack,
        name: err.name
      });
      setError(`Error al cargar las variables globales: ${err.message}`);
    } finally {
      setIsLoadingData(false);
    }
  }, []);
  
  // Fetch cluster report
  const fetchClusters = useCallback(async () => {
    try {
      setIsLoadingClusters(true);
      setError(null);
      console.log('fetchClusters: Starting...');
      const data = await apiService.getClusterReport();
      console.log('fetchClusters: Received data', data);
      
      // Map API response to component format
      let mappedClusters = [];
      const colors = ['#5ebc9c', '#4aa88a', '#6bc9a9', '#3d9578'];
      
      // Check for new format: data.clusters array
      if (data.clusters && Array.isArray(data.clusters)) {
        // New format: clusters array with cluster, name, executive_summary, win_rate, size, etc.
        mappedClusters = data.clusters.map((cluster) => {
          const clusterNum = cluster.cluster !== undefined ? cluster.cluster : 0;
          return {
            id: clusterNum,
            name: cluster.name || `Cluster ${clusterNum}`,
            count: cluster.size || 0,
            winRate: cluster.win_rate || 0,
            color: colors[clusterNum % colors.length],
            info: cluster.executive_summary || cluster.description || '',
            businessInsights: cluster.actionable_insights || [],
            rawDescription: cluster.description || '',
            positiveFeatures: cluster.positive_impact_features || [],
            negativeFeatures: cluster.negative_impact_features || []
          };
        });
        
        // Sort by cluster number to maintain order
        mappedClusters.sort((a, b) => a.id - b.id);
      } else {
        // Legacy format: clusters_raw and clusters_executive
        const rawClusters = Array.isArray(data.clusters_raw) ? data.clusters_raw : (data.clusters_raw ? Object.values(data.clusters_raw) : []);
        const executiveClusters = Array.isArray(data.clusters_executive) ? data.clusters_executive : (data.clusters_executive ? Object.values(data.clusters_executive) : []);
        
        if (rawClusters.length > 0) {
          // Process each raw cluster
          rawClusters.forEach((rawCluster, idx) => {
            const clusterNum = rawCluster.cluster !== undefined ? rawCluster.cluster : idx;
            
            // Find matching executive data by cluster number
            const executiveData = executiveClusters.find(exec => exec.cluster === clusterNum) || null;
            
            // Use name from executive, fallback to Cluster number
            const clusterName = executiveData?.name || `Cluster ${clusterNum}`;
            
            // Use executive_summary from executive, fallback to description from raw
            const clusterDescription = executiveData?.executive_summary || rawCluster.description || '';
            
            mappedClusters.push({
              id: clusterName,
              name: clusterName,
              count: rawCluster.size || rawCluster.count || 0,
              winRate: rawCluster.win_rate || 0, // Win rate from clusters_raw
              color: colors[clusterNum % colors.length],
              info: clusterDescription, // executive_summary from clusters_executive
              businessInsights: executiveData?.actionable_insights || [],
              rawDescription: clusterDescription || ''
            });
          });
          
          // Sort by cluster number to maintain order
          mappedClusters.sort((a, b) => a.id - b.id);
        } else if (data.clusters_executive) {
          // Fallback: use executive data only if no raw data
          if (typeof data.clusters_executive === 'object' && !Array.isArray(data.clusters_executive)) {
            const executiveClusters = Object.entries(data.clusters_executive);
            executiveClusters.forEach(([key, executiveData], idx) => {
              const clusterNum = parseInt(key.replace('cluster_', ''));
              mappedClusters.push({
                id: clusterNum + 1,
                name: executiveData.title || `Cluster ${clusterNum}`,
                count: 0,
                winRate: 0,
                color: colors[idx % colors.length],
                info: executiveData.executive_description || executiveData.description || '',
                businessInsights: executiveData.business_insights || ''
              });
            });
            mappedClusters.sort((a, b) => a.id - b.id);
          } else if (Array.isArray(data.clusters_executive)) {
            mappedClusters = data.clusters_executive.map((cluster, idx) => ({
              id: idx + 1,
              name: cluster.title || cluster.name || `Cluster ${idx}`,
              count: cluster.count || cluster.size || 0,
              winRate: cluster.win_rate || cluster.winRate || 0,
              color: cluster.color || colors[idx % colors.length],
              info: cluster.executive_description || cluster.description || cluster.info || '',
              businessInsights: cluster.business_insights || ''
            }));
          }
        }
      }
      
      // Only set clusters if we have valid data
      if (mappedClusters.length > 0) {
        setClusters(mappedClusters);
      } else {
        // If no clusters found, keep empty array
        setClusters([]);
      }
      setIsLoadingClusters(false);
    } catch (err) {
      console.error('Error fetching clusters:', err);
      setError('Error al cargar los clusters');
      setClusters([]); // Clear clusters on error
      setIsLoadingClusters(false);
    }
  }, []);
  
  // Load data on mount only (not when date changes to avoid resets)
  useEffect(() => {
    fetchGlobalSHAP();
    fetchClusters();
  }, [fetchGlobalSHAP, fetchClusters]);
  
  // Separate positive and negative drivers
  const positiveDrivers = globalDrivers.positive || [];
  const negativeDrivers = globalDrivers.negative || [];
  
  // Determine which drivers to display based on view
  let displayedDrivers = [];
  if (variablesView === 'positive') {
    displayedDrivers = showAllVariables ? positiveDrivers : positiveDrivers.slice(0, 3);
  } else if (variablesView === 'negative') {
    displayedDrivers = showAllVariables ? negativeDrivers : negativeDrivers.slice(0, 3);
  } else {
    // Show first 3 of each when viewing both
    const displayedPositive = showAllVariables ? positiveDrivers : positiveDrivers.slice(0, 3);
    const displayedNegative = showAllVariables ? negativeDrivers : negativeDrivers.slice(0, 3);
    displayedDrivers = { positive: displayedPositive, negative: displayedNegative };
  }

  const handleAnalyze = async () => {
    if (!userQuery.trim()) return;
    
    // Only update loading and error states, don't clear analysis immediately
    setIsLoading(true);
    setError(null);
    setSelectedTuple(null); // Clear selected tuple when starting new analysis
    
    try {
      // Prepare added values from prompt items
      const addedFeatures = promptItems
        .filter(item => item.type === 'variable')
        .map(item => {
          const driver = [...positiveDrivers, ...negativeDrivers].find(d => d.feature === item.name);
          return {
            name: item.name,
            description: driver?.info || `Feature: ${item.name}`
          };
        });
      
      const addedClusters = promptItems
        .filter(item => item.type === 'cluster')
        .map(item => {
          const cluster = clusters.find(c => c.name === item.name || c.id === item.id);
          return {
            name: item.name,
            description: cluster?.info || cluster?.rawDescription || `Cluster: ${item.name}`
          };
        });
      
      console.log('handleAnalyze: Calling API for tab:', promptTab);
      console.log('handleAnalyze: Query:', userQuery);
      console.log('handleAnalyze: Added features:', addedFeatures);
      console.log('handleAnalyze: Added clusters:', addedClusters);
      
      // Call API based on tab
      if (promptTab === 'interpretation') {
        // Use interpret-question endpoint
        const response = await apiService.interpretQuestion(
          userQuery,
          {
            features: addedFeatures,
            cluster: addedClusters
          },
          apiKey
        );
        
        console.log('handleAnalyze: Response received:', response);
        
        // Check if response has interpretation or answer field
        const interpretation = response?.interpretation || response?.answer || response?.result || '';
        
        if (!interpretation) {
          console.warn('No interpretation found in response:', response);
          throw new Error('La respuesta de la API no contiene una interpretación válida');
        }
        
        setAnalysis({
          interpretation: interpretation,
          context: response.context_used || response.context || {}
        });
        setIsLoading(false);
      } else {
        // Use predict-scenario endpoint for comparison tab
        const response = await apiService.predictScenario(userQuery, apiKey);
        
        console.log('handleAnalyze: Scenario response received:', response);
        
        // Map response to analysis format
        setAnalysis({
          scenario: response,
          summary: response.summary,
          changedTuples: response.changed_tuples || [],
          dictionaryPerturbedFeatures: response.dictionary_perturbed_features || {},
          geminiAnalysis: response.gemini_analysis || null
        });
        setIsLoading(false);
      }
    } catch (err) {
      console.error('Error analyzing:', err);
      console.error('Error details:', {
        message: err.message,
        stack: err.stack,
        name: err.name
      });
      const errorMessage = err.message || 'Error al procesar la consulta';
      setError(errorMessage);
      // Don't clear analysis on error, keep previous results visible
      setIsLoading(false); // Make sure loading is set to false
    }
  };

  // Handle file drop
  const handleFileDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
    
    const file = e.dataTransfer.files[0] || e.target.files[0];
    if (file && file.type === 'text/csv' || file.name.endsWith('.csv')) {
      setCsvFile(file);
    } else {
      alert('Por favor, sube un archivo CSV');
    }
  }, []);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  // Format date for display
  const formatDate = (date) => {
    return date.toLocaleDateString('es-ES', { 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    });
  };

  // Get days in month for calendar
  const getDaysInMonth = (date) => {
    const year = date.getFullYear();
    const month = date.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const daysInMonth = lastDay.getDate();
    const startingDayOfWeek = firstDay.getDay();
    const today = new Date();
    const isCurrentMonth = year === today.getFullYear() && month === today.getMonth();
    const todayDate = today.getDate();
    
    const days = [];
    // Add empty cells for days before the first day of the month
    for (let i = 0; i < startingDayOfWeek; i++) {
      days.push(null);
    }
    // Add all days of the month
    for (let day = 1; day <= daysInMonth; day++) {
      const dayDate = new Date(year, month, day);
      // If it's the current month and day is after today, mark as future
      if (isCurrentMonth && day > todayDate) {
        days.push({ date: dayDate, isFuture: true });
      } else {
        days.push({ date: dayDate, isFuture: false });
      }
    }
    return days;
  };

  const calendarDays = getDaysInMonth(selectedDate);
  const monthNames = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];
  const weekDays = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'];
  
  // Check if selected date is in the future
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const selectedDateOnly = new Date(selectedDate);
  selectedDateOnly.setHours(0, 0, 0, 0);
  const isFutureDate = selectedDateOnly > today;

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-[1920px] mx-auto flex gap-6">
        {/* Left Sidebar - Calendar and CSV Upload */}
        <div className="w-80 flex-shrink-0">
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-5 sticky top-8">
            <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
              <Calendar className="w-5 h-5 text-emerald-600" />
              Calendario
            </h2>
            
            {/* Explanatory Text */}
            <div className="mb-4 p-3 bg-white border border-gray-200 rounded-xl">
              <p className="text-sm text-gray-700 leading-relaxed">
                <span className="font-semibold text-gray-800">Oportunidades de Venta por Día</span>
                <br />
                <span className="text-gray-600">
                  Cada día del calendario muestra el número de oportunidades de venta registradas. 
                  Selecciona un día para ver los datos detallados de ese día específico en todas las secciones del dashboard.
                </span>
              </p>
            </div>
            
            {/* Calendar */}
            <div className="mb-4">
              {/* Month Navigation */}
              <div className="flex items-center justify-between mb-3">
                <button
                  onClick={() => {
                    const newDate = new Date(selectedDate);
                    newDate.setMonth(newDate.getMonth() - 1);
                    setSelectedDate(newDate);
                  }}
                  className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <ChevronLeft className="w-4 h-4 text-gray-600" />
                </button>
                <span className="font-semibold text-gray-800">
                  {monthNames[selectedDate.getMonth()]} {selectedDate.getFullYear()}
                </span>
                <button
                  onClick={() => {
                    const newDate = new Date(selectedDate);
                    newDate.setMonth(newDate.getMonth() + 1);
                    setSelectedDate(newDate);
                  }}
                  className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <ChevronRight className="w-4 h-4 text-gray-600" />
                </button>
              </div>

              {/* Week Days Header */}
              <div className="grid grid-cols-7 gap-1 mb-1.5">
                {weekDays.map((day, idx) => (
                  <div key={idx} className="text-center text-xs font-semibold text-gray-500 py-1">
                    {day}
                  </div>
                ))}
              </div>

              {/* Calendar Days */}
              <div className="grid grid-cols-7 gap-1">
                {calendarDays.map((day, idx) => {
                  if (!day) {
                    return <div key={idx} className="aspect-square" />;
                  }
                  
                  const dayDate = day.date || day;
                  const isFuture = day.isFuture !== undefined ? day.isFuture : false;
                  const isToday = dayDate.toDateString() === new Date().toDateString();
                  const isSelected = dayDate.toDateString() === selectedDate.toDateString();
                  const opportunityCount = !isFuture ? getOpportunityCountForDate(dayDate) : null;
                  
                  return (
                    <button
                      key={idx}
                      onClick={() => setSelectedDate(dayDate)}
                      className={`aspect-square rounded-lg text-xs font-medium transition-all relative ${
                        isSelected
                          ? 'bg-emerald-500 text-white'
                          : isToday
                          ? 'bg-emerald-100 text-emerald-700 border-2 border-emerald-500'
                          : 'bg-gray-50 hover:bg-gray-100 text-gray-700'
                      }`}
                    >
                      <div className="flex flex-col items-center justify-center h-full">
                        <span className="text-sm font-semibold">{dayDate.getDate()}</span>
                        {!isFuture && opportunityCount !== null && opportunityCount > 0 && (
                          <span className={`text-[10px] mt-0.5 ${
                            isSelected ? 'text-white' : 'text-gray-500'
                          }`}>
                            {opportunityCount}
                          </span>
                        )}
                      </div>
                    </button>
                  );
                })}
              </div>

              {/* Selected Date Display */}
              <div className="mt-3 p-2.5 bg-emerald-50 border border-emerald-200 rounded-lg">
                <p className="text-xs text-gray-600 mb-1">Fecha Seleccionada</p>
                <p className="text-sm font-semibold text-gray-800 mb-3">{formatDate(selectedDate)}</p>
                <div className="pt-2 border-t border-emerald-200 mb-3">
                  <p className="text-xs text-gray-600 mb-1">Total Oportunidades de Venta</p>
                  <p className="text-lg font-bold text-emerald-700">{getOpportunityCountForDate(selectedDate)}</p>
                </div>
                <button
                  onClick={() => {
                    // Generate and download report
                    const reportData = {
                      date: formatDate(selectedDate),
                      opportunityCount: getOpportunityCountForDate(selectedDate),
                      selectedDate: selectedDate.toISOString().split('T')[0]
                    };
                    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `reporte-${selectedDate.toISOString().split('T')[0]}.json`;
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    URL.revokeObjectURL(url);
                  }}
                  className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-2.5 px-4 rounded-lg transition-colors flex items-center justify-center gap-2 text-sm shadow-sm"
                  aria-label="Descargar reporte"
                >
                  <Download className="w-4 h-4" />
                  Descargar Reporte
                </button>
              </div>
            </div>

            {/* CSV File Upload */}
            <div className="mt-6 mb-4">
              <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
                <Upload className="w-4 h-4 text-emerald-600" />
                Subir CSV
              </h3>
              <div
                onDrop={handleFileDrop}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                className={`border-2 border-dashed rounded-xl p-6 text-center transition-colors ${
                  isDragging
                    ? 'border-emerald-500 bg-emerald-50'
                    : csvFile
                    ? 'border-emerald-300 bg-emerald-50'
                    : 'border-gray-300 bg-gray-50 hover:border-emerald-300 hover:bg-emerald-50'
                }`}
              >
                <input
                  type="file"
                  accept=".csv"
                  onChange={handleFileDrop}
                  className="hidden"
                  id="csv-upload"
                />
                <label htmlFor="csv-upload" className="cursor-pointer">
                  {csvFile ? (
                    <div className="space-y-2">
                      <FileText className="w-8 h-8 mx-auto text-emerald-600" />
                      <p className="text-sm font-medium text-gray-800">{csvFile.name}</p>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setCsvFile(null);
                        }}
                        className="text-xs text-red-600 hover:text-red-700"
                      >
                        Eliminar
                      </button>
                    </div>
                  ) : (
                    <div className="space-y-2">
                      <Upload className="w-8 h-8 mx-auto text-gray-400" />
                      <p className="text-sm text-gray-600">
                        Arrastra un archivo CSV aquí
                      </p>
                      <p className="text-xs text-gray-500">o haz clic para seleccionar</p>
                    </div>
                  )}
                </label>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content Area */}
        <div className="flex-1 min-w-0">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">Deal Intelligence Hub</h1>
          <p className="text-gray-600 text-lg">Análisis predictivo impulsado por IA con SHAP + Contrafactuales</p>
        </div>

        {/* Top Tabs */}
        <div className="mb-6 bg-white rounded-3xl shadow-sm border border-gray-200 p-2">
          <div className="flex gap-2">
            <button
              onClick={() => setPromptTab('interpretation')}
              className={`flex-1 px-6 py-3 rounded-2xl font-semibold text-sm transition-all ${
                promptTab === 'interpretation'
                  ? 'bg-emerald-500 text-white shadow-sm'
                  : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
              }`}
            >
              Interpretación de los datos del día
            </button>
            <button
              onClick={() => setPromptTab('compare')}
              className={`flex-1 px-6 py-3 rounded-2xl font-semibold text-sm transition-all ${
                promptTab === 'compare'
                  ? 'bg-emerald-500 text-white shadow-sm'
                  : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
              }`}
            >
              Compara y Experimenta
            </button>
          </div>
        </div>

        {/* Main Content - Changes based on tab */}
        {promptTab === 'interpretation' ? (
          <>
            {/* Main Grid Layout */}
            <div className="grid grid-cols-2 gap-6 mb-6">
          {/* Variables Globales */}
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '600px' }}>
            {isFutureDate ? (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <BarChart3 className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg">No Data</p>
                </div>
              </div>
            ) : isLoadingData ? (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <Loader2 className="w-16 h-16 mx-auto mb-4 animate-spin opacity-30" />
                  <p className="text-lg">Cargando variables...</p>
                </div>
              </div>
            ) : error && error.includes('variables') ? (
              <div className="flex items-center justify-center h-full text-red-400">
                <div className="text-center">
                  <AlertCircle className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg">{error}</p>
                </div>
              </div>
            ) : variablesView === null ? (
              <>
                <h2 className="text-xl font-semibold text-gray-800 mb-6">Variables Globales</h2>
                <div className="flex-1 overflow-y-auto pr-2 space-y-6" style={{ maxHeight: 'calc(600px - 80px)' }}>
                  {/* Positive Drivers */}
                  <div>
                    <h3 className="text-sm font-semibold text-emerald-700 mb-3 flex items-center gap-2">
                      <TrendingUp className="w-4 h-4" />
                      Drivers Positivos
                    </h3>
                    <div className="space-y-3">
                      {(displayedDrivers.positive || []).map((driver, idx) => {
                        const infoKey = `positive-${idx}`;
                        const isExpanded = expandedInfo === infoKey;
                        const itemId = `variable-positive-${driver.feature}`;
                        const isInPrompt = promptItems.some(item => item.id === itemId);
                        return (
                          <div key={idx} className="space-y-2">
                            <div className="flex justify-between items-center text-sm">
                              <div className="flex items-center gap-2 flex-1">
                                <span className="text-gray-700 font-medium">{driver.feature}</span>
                                <button
                                  onClick={() => setExpandedInfo(isExpanded ? null : infoKey)}
                                  className="p-1 hover:bg-emerald-100 rounded-full transition-colors"
                                  aria-label="Show information"
                                >
                                  <Info className="w-3.5 h-3.5 text-emerald-600" />
                                </button>
                                <button
                                  onClick={() => {
                                    if (isInPrompt) {
                                      setPromptItems(promptItems.filter(item => item.id !== itemId));
                                    } else {
                                      setPromptItems([...promptItems, { id: itemId, type: 'variable', name: driver.feature, impact: 'positive' }]);
                                    }
                                  }}
                                  className={`p-1 rounded-full transition-colors ${
                                    isInPrompt 
                                      ? 'bg-emerald-500 text-white' 
                                      : 'bg-emerald-100 hover:bg-emerald-200 text-emerald-600'
                                  }`}
                                  aria-label="Add to prompt"
                                >
                                  {isInPrompt ? (
                                    <Check className="w-3.5 h-3.5" />
                                  ) : (
                                    <Plus className="w-3.5 h-3.5" />
                                  )}
                                </button>
                              </div>
                              <span className="text-emerald-600 font-semibold">+{driver.importance.toFixed(2)}</span>
                            </div>
                            {isExpanded && driver.info && (
                              <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-3 text-xs text-gray-700">
                                {driver.info}
                              </div>
                            )}
                            <div className="w-full bg-gray-100 rounded-full h-2.5">
                              <div 
                                className="bg-emerald-500 h-2.5 rounded-full transition-all"
                                style={{ width: `${driver.importance * 100}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                    {/* Positive Filter Button */}
                    <button
                      onClick={() => {
                        setVariablesView('positive');
                        setShowAllVariables(true);
                        setExpandedInfo(null);
                      }}
                      className="mt-3 w-full bg-emerald-50 hover:bg-emerald-100 text-emerald-700 font-semibold py-2 px-4 rounded-xl transition-colors text-sm flex items-center justify-center gap-2"
                    >
                      <TrendingUp className="w-4 h-4" />
                      Ver Todos Positivos ({positiveDrivers.length})
                    </button>
                  </div>

                  {/* Negative Drivers */}
                  <div>
                    <h3 className="text-sm font-semibold text-red-600 mb-3 flex items-center gap-2">
                      <TrendingDown className="w-4 h-4" />
                      Drivers Negativos
                    </h3>
                    <div className="space-y-3">
                      {(displayedDrivers.negative || []).map((driver, idx) => {
                        const infoKey = `negative-${idx}`;
                        const isExpanded = expandedInfo === infoKey;
                        const itemId = `variable-negative-${driver.feature}`;
                        const isInPrompt = promptItems.some(item => item.id === itemId);
                        return (
                          <div key={idx} className="space-y-2">
                            <div className="flex justify-between items-center text-sm">
                              <div className="flex items-center gap-2 flex-1">
                                <span className="text-gray-700 font-medium">{driver.feature}</span>
                                <button
                                  onClick={() => setExpandedInfo(isExpanded ? null : infoKey)}
                                  className="p-1 hover:bg-red-100 rounded-full transition-colors"
                                  aria-label="Show information"
                                >
                                  <Info className="w-3.5 h-3.5 text-red-600" />
                                </button>
                                <button
                                  onClick={() => {
                                    if (isInPrompt) {
                                      setPromptItems(promptItems.filter(item => item.id !== itemId));
                                    } else {
                                      setPromptItems([...promptItems, { id: itemId, type: 'variable', name: driver.feature, impact: 'negative' }]);
                                    }
                                  }}
                                  className={`p-1 rounded-full transition-colors ${
                                    isInPrompt 
                                      ? 'bg-red-500 text-white' 
                                      : 'bg-red-100 hover:bg-red-200 text-red-600'
                                  }`}
                                  aria-label="Add to prompt"
                                >
                                  {isInPrompt ? (
                                    <Check className="w-3.5 h-3.5" />
                                  ) : (
                                    <Plus className="w-3.5 h-3.5" />
                                  )}
                                </button>
                              </div>
                              <span className="text-red-600 font-semibold">-{driver.importance.toFixed(2)}</span>
                            </div>
                            {isExpanded && driver.info && (
                              <div className="bg-red-50 border border-red-200 rounded-lg p-3 text-xs text-gray-700">
                                {driver.info}
                              </div>
                            )}
                            <div className="w-full bg-gray-100 rounded-full h-2.5">
                              <div 
                                className="bg-red-500 h-2.5 rounded-full transition-all"
                                style={{ width: `${driver.importance * 100}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                    {/* Negative Filter Button */}
                    <button
                      onClick={() => {
                        setVariablesView('negative');
                        setShowAllVariables(true);
                        setExpandedInfo(null);
                      }}
                      className="mt-3 w-full bg-red-50 hover:bg-red-100 text-red-700 font-semibold py-2 px-4 rounded-xl transition-colors text-sm flex items-center justify-center gap-2"
                    >
                      <TrendingDown className="w-4 h-4" />
                      Ver Todos Negativos ({negativeDrivers.length})
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <>
                {/* Header with back button */}
                <div className="flex items-center gap-3 mb-6">
                  <button
                    onClick={() => {
                      setVariablesView(null);
                      setShowAllVariables(false);
                      setExpandedInfo(null);
                    }}
                    className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                    aria-label="Go back"
                  >
                    <ArrowLeft className="w-5 h-5 text-gray-600" />
                  </button>
                  <div className="flex items-center gap-3 flex-1">
                    {variablesView === 'positive' ? (
                      <>
                        <TrendingUp className="w-5 h-5 text-emerald-600" />
                        <h2 className="text-xl font-semibold text-gray-800">Drivers Positivos</h2>
                      </>
                    ) : (
                      <>
                        <TrendingDown className="w-5 h-5 text-red-600" />
                        <h2 className="text-xl font-semibold text-gray-800">Drivers Negativos</h2>
                      </>
                    )}
                  </div>
                </div>
                
                {/* Drivers List */}
                <div className="flex-1 overflow-y-auto pr-2 space-y-3" style={{ maxHeight: 'calc(600px - 120px)' }}>
                  {(Array.isArray(displayedDrivers) ? displayedDrivers : []).map((driver, idx) => {
                    const infoKey = `${variablesView}-${idx}`;
                    const isExpanded = expandedInfo === infoKey;
                    const isPositive = variablesView === 'positive';
                    const itemId = `variable-${variablesView}-${driver.feature}`;
                    const isInPrompt = promptItems.some(item => item.id === itemId);
                    return (
                      <div key={idx} className="space-y-2">
                        <div className="flex justify-between items-center text-sm">
                          <div className="flex items-center gap-2 flex-1">
                            <span className="text-gray-700 font-medium">{driver.feature}</span>
                            <button
                              onClick={() => setExpandedInfo(isExpanded ? null : infoKey)}
                              className={`p-1 rounded-full transition-colors ${isPositive ? 'hover:bg-emerald-100' : 'hover:bg-red-100'}`}
                              aria-label="Show information"
                            >
                              <Info className={`w-3.5 h-3.5 ${isPositive ? 'text-emerald-600' : 'text-red-600'}`} />
                            </button>
                            <button
                              onClick={() => {
                                if (isInPrompt) {
                                  setPromptItems(promptItems.filter(item => item.id !== itemId));
                                } else {
                                  setPromptItems([...promptItems, { id: itemId, type: 'variable', name: driver.feature, impact: variablesView }]);
                                }
                              }}
                              className={`p-1 rounded-full transition-colors ${
                                isInPrompt 
                                  ? (isPositive ? 'bg-emerald-500 text-white' : 'bg-red-500 text-white')
                                  : (isPositive ? 'bg-emerald-100 hover:bg-emerald-200 text-emerald-600' : 'bg-red-100 hover:bg-red-200 text-red-600')
                              }`}
                              aria-label="Add to prompt"
                            >
                              {isInPrompt ? (
                                <Check className="w-3.5 h-3.5" />
                              ) : (
                                <Plus className="w-3.5 h-3.5" />
                              )}
                            </button>
                          </div>
                          <span className={isPositive ? 'text-emerald-600 font-semibold' : 'text-red-600 font-semibold'}>
                            {isPositive ? '+' : '-'}{driver.importance.toFixed(2)}
                          </span>
                        </div>
                        {isExpanded && driver.info && (
                          <div className={`border rounded-lg p-3 text-xs text-gray-700 ${isPositive ? 'bg-emerald-50 border-emerald-200' : 'bg-red-50 border-red-200'}`}>
                            {driver.info}
                          </div>
                        )}
                        <div className="w-full bg-gray-100 rounded-full h-2.5">
                          <div 
                            className={`h-2.5 rounded-full transition-all ${isPositive ? 'bg-emerald-500' : 'bg-red-500'}`}
                            style={{ width: `${driver.importance * 100}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
                
              </>
            )}
          </div>

          {/* Gráficas */}
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 row-span-2 flex flex-col" style={{ height: '1200px' }}>
            <h2 className="text-xl font-semibold text-gray-800 mb-6">Visor</h2>
            
            {selectedCluster ? (
              <div className="flex-1 overflow-y-auto pr-2 space-y-6" style={{ minHeight: 0 }}>
                {/* Cluster Header Card */}
                <div className="bg-gradient-to-br from-emerald-50 to-teal-50 rounded-2xl p-6 border border-emerald-200">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div 
                        className="w-5 h-5 rounded-full" 
                        style={{ backgroundColor: selectedCluster.color }}
                      />
                      <div>
                        <p className="text-sm text-gray-600 mb-1">Cluster Seleccionado</p>
                        <p className="text-lg font-semibold text-gray-800">{selectedCluster.name}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-sm text-gray-600 mb-1">Win Rate</p>
                      <p className="text-2xl font-bold" style={{ color: selectedCluster.color }}>
                        {(selectedCluster.winRate * 100).toFixed(0)}%
                      </p>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-4 mt-4">
                    <div className="bg-white rounded-lg p-3 border border-emerald-100">
                      <p className="text-xs text-gray-600 mb-1">Tamaño</p>
                      <p className="text-lg font-semibold text-gray-800">{selectedCluster.count.toLocaleString()}</p>
                    </div>
                    <div className="bg-white rounded-lg p-3 border border-emerald-100">
                      <p className="text-xs text-gray-600 mb-1">ID</p>
                      <p className="text-lg font-semibold text-gray-800">{selectedCluster.id}</p>
                    </div>
                  </div>
                </div>

                {/* Executive Summary */}
                {selectedCluster.info && (
                  <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                    <h3 className="text-sm font-semibold text-blue-700 mb-2 flex items-center gap-2">
                      <Info className="w-4 h-4" />
                      Executive Summary
                    </h3>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">{selectedCluster.info}</p>
                  </div>
                )}

                {/* Description */}
                {selectedCluster.rawDescription && selectedCluster.rawDescription !== selectedCluster.info && (
                  <div className="bg-gray-50 border border-gray-200 rounded-xl p-4">
                    <h3 className="text-sm font-semibold text-gray-700 mb-2">Descripción</h3>
                    <p className="text-sm text-gray-700">{selectedCluster.rawDescription}</p>
                  </div>
                )}

                {/* Positive Impact Features */}
                {selectedCluster.positiveFeatures && selectedCluster.positiveFeatures.length > 0 && (
                  <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-4">
                    <h3 className="text-sm font-semibold text-emerald-700 mb-3 flex items-center gap-2">
                      <TrendingUp className="w-4 h-4" />
                      Características de Impacto Positivo ({selectedCluster.positiveFeatures.length})
                    </h3>
                    <div className="space-y-2">
                      {selectedCluster.positiveFeatures.slice(0, 4).map((feature, idx) => (
                        <div key={idx} className="bg-white rounded-lg p-3 border border-emerald-100">
                          <div className="flex justify-between items-center mb-2">
                            <span className="text-sm font-medium text-gray-800">{feature.feature}</span>
                            <span className="text-emerald-600 font-semibold text-sm">
                              +{feature.difference.toFixed(4)}
                            </span>
                          </div>
                          <div className="w-full bg-gray-100 rounded-full h-2">
                            <div 
                              className="bg-emerald-500 h-2 rounded-full transition-all"
                              style={{ width: `${Math.min(feature.abs_difference * 100, 100)}%` }}
                            />
                          </div>
                        </div>
                      ))}
                      {selectedCluster.positiveFeatures.length > 4 && (
                        <p className="text-xs text-gray-500 text-center mt-2">
                          Mostrando 4 de {selectedCluster.positiveFeatures.length} características
                        </p>
                      )}
                    </div>
                  </div>
                )}

                {/* Negative Impact Features */}
                {selectedCluster.negativeFeatures && selectedCluster.negativeFeatures.length > 0 && (
                  <div className="bg-red-50 border border-red-200 rounded-xl p-4">
                    <h3 className="text-sm font-semibold text-red-700 mb-3 flex items-center gap-2">
                      <TrendingDown className="w-4 h-4" />
                      Características de Impacto Negativo ({selectedCluster.negativeFeatures.length})
                    </h3>
                    <div className="space-y-2">
                      {selectedCluster.negativeFeatures.slice(0, 4).map((feature, idx) => (
                        <div key={idx} className="bg-white rounded-lg p-3 border border-red-100">
                          <div className="flex justify-between items-center mb-2">
                            <span className="text-sm font-medium text-gray-800">{feature.feature}</span>
                            <span className="text-red-600 font-semibold text-sm">
                              {feature.difference.toFixed(4)}
                            </span>
                          </div>
                          <div className="w-full bg-gray-100 rounded-full h-2">
                            <div 
                              className="bg-red-500 h-2 rounded-full transition-all"
                              style={{ width: `${Math.min(feature.abs_difference * 100, 100)}%` }}
                            />
                          </div>
                        </div>
                      ))}
                      {selectedCluster.negativeFeatures.length > 4 && (
                        <p className="text-xs text-gray-500 text-center mt-2">
                          Mostrando 4 de {selectedCluster.negativeFeatures.length} características
                        </p>
                      )}
                    </div>
                  </div>
                )}

                {/* Actionable Insights */}
                {selectedCluster.businessInsights && selectedCluster.businessInsights.length > 0 && (
                  <div className="bg-purple-50 border border-purple-200 rounded-xl p-4">
                    <h3 className="text-sm font-semibold text-purple-700 mb-3 flex items-center gap-2">
                      <Target className="w-4 h-4" />
                      Actionable Insights
                    </h3>
                    <div className="space-y-2">
                      {Array.isArray(selectedCluster.businessInsights) ? (
                        selectedCluster.businessInsights.map((insight, idx) => (
                          <div key={idx} className="bg-white rounded-lg p-3 border border-purple-100">
                            <p className="text-sm text-gray-700">{typeof insight === 'string' ? insight : JSON.stringify(insight)}</p>
                          </div>
                        ))
                      ) : (
                        <div className="bg-white rounded-lg p-3 border border-purple-100">
                          <p className="text-sm text-gray-700">{selectedCluster.businessInsights}</p>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Raw Data (JSON) - Collapsible */}
                <div className="bg-gray-50 border border-gray-200 rounded-xl p-4">
                  <button
                    onClick={() => setExpandedClusterData(!expandedClusterData)}
                    className="w-full flex items-center justify-between text-sm font-semibold text-gray-700 hover:text-gray-900 transition-colors"
                  >
                    <span>Datos Completos del Cluster</span>
                    <ChevronDown className={`w-4 h-4 transition-transform ${expandedClusterData ? 'rotate-180' : ''}`} />
                  </button>
                  {expandedClusterData && (
                    <div className="mt-3">
                      <pre className="text-xs text-gray-600 bg-white rounded-lg p-3 border border-gray-200 overflow-x-auto">
                        {JSON.stringify(selectedCluster, null, 2)}
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <BarChart3 className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p>Selecciona un cluster para ver sus datos</p>
                </div>
              </div>
            )}
          </div>

          {/* Clusters */}
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '600px' }}>
            {isFutureDate ? (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <Users className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg">No Data</p>
                </div>
              </div>
            ) : isLoadingClusters ? (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <Loader2 className="w-16 h-16 mx-auto mb-4 animate-spin opacity-30" />
                  <p className="text-lg">Cargando clusters...</p>
                </div>
              </div>
            ) : error && error.includes('clusters') ? (
              <div className="flex items-center justify-center h-full text-red-400">
                <div className="text-center">
                  <AlertCircle className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg">{error}</p>
                </div>
              </div>
            ) : clusters.length === 0 && !isLoadingClusters ? (
              <div className="flex items-center justify-center h-full text-gray-400">
                <div className="text-center">
                  <Users className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg">No hay clusters disponibles</p>
                </div>
              </div>
            ) : (
              <>
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-xl font-semibold text-gray-800 flex items-center gap-2">
                    <Users className="w-5 h-5 text-emerald-600" />
                    Clusters
                  </h2>
                  <div className="flex gap-2">
                    <button
                      onClick={() => {
                        setVennType('positive');
                        setShowVennModal(true);
                      }}
                      className="px-3 py-1.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors border border-emerald-200"
                      title="Ver diagrama de Venn de características positivas"
                    >
                      <GitBranch className="w-3.5 h-3.5" />
                      Venn Positivas
                    </button>
                    <button
                      onClick={() => {
                        setVennType('negative');
                        setShowVennModal(true);
                      }}
                      className="px-3 py-1.5 bg-red-50 hover:bg-red-100 text-red-700 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-colors border border-red-200"
                      title="Ver diagrama de Venn de características negativas"
                    >
                      <GitBranch className="w-3.5 h-3.5" />
                      Venn Negativas
                    </button>
                  </div>
                </div>
                <div className="flex-1 overflow-y-auto pr-2 space-y-3" style={{ maxHeight: 'calc(600px - 120px)' }}>
                  {(clusters || []).map((cluster) => {
                    const itemId = `cluster-${cluster.id}`;
                    const isInPrompt = promptItems.some(item => item.id === itemId);
                    const isSelected = selectedCluster?.id === cluster.id;
                    
                    return (
                      <div key={cluster.id}>
                        <div 
                          onClick={() => setSelectedCluster(cluster)}
                          className={`bg-gray-50 rounded-xl p-4 border transition-colors cursor-pointer ${
                            isSelected 
                              ? 'border-emerald-400 bg-emerald-50 shadow-sm' 
                              : 'border-gray-200 hover:border-emerald-300'
                          }`}
                        >
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center gap-3 flex-1">
                              <div 
                                className="w-4 h-4 rounded-full" 
                                style={{ backgroundColor: cluster.color }}
                              />
                              <span className="font-semibold text-gray-800">{cluster.name}</span>
                              <button
                                onClick={(e) => {
                                  e.stopPropagation();
                                  if (isInPrompt) {
                                    setPromptItems(promptItems.filter(item => item.id !== itemId));
                                  } else {
                                    setPromptItems([...promptItems, { id: itemId, type: 'cluster', name: cluster.name, color: cluster.color }]);
                                  }
                                }}
                                className={`p-1 rounded-full transition-colors ${
                                  isInPrompt 
                                    ? 'bg-emerald-500 text-white' 
                                    : 'bg-gray-100 hover:bg-gray-200 text-gray-600'
                                }`}
                                aria-label="Add to prompt"
                              >
                                {isInPrompt ? (
                                  <Check className="w-3.5 h-3.5" />
                                ) : (
                                  <Plus className="w-3.5 h-3.5" />
                                )}
                              </button>
                            </div>
                            <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded-full">
                              {cluster.count} opps
                            </span>
                          </div>
                          <div className="flex justify-between items-center mt-3">
                            <span className="text-xs text-gray-600">Win Rate</span>
                            <span className="font-semibold text-sm" style={{ color: cluster.color }}>
                              {(cluster.winRate * 100).toFixed(0)}%
                            </span>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </>
            )}
          </div>
        </div>

        {/* Explicación General - Full Width */}
        <div className="mb-6">
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8">
            <h2 className="text-xl font-semibold text-gray-800 mb-6">Explicación Predictiva</h2>
            
            {isLoading ? (
              <div className="flex items-center justify-center h-full text-gray-400" style={{ minHeight: '200px' }}>
                <div className="text-center">
                  <Loader2 className="w-16 h-16 mx-auto mb-4 animate-spin opacity-30" />
                  <p className="text-lg">Procesando consulta...</p>
                </div>
              </div>
            ) : error ? (
              <div className="flex items-center justify-center h-full text-red-400" style={{ minHeight: '200px' }}>
                <div className="text-center">
                  <AlertCircle className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg mb-2">Error</p>
                  <p className="text-sm">{error}</p>
                </div>
              </div>
            ) : analysis ? (
              <div className="space-y-4">
                {analysis.interpretation ? (
                  // New API format - interpretation text
                  <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
                    <h3 className="text-sm font-semibold text-blue-700 mb-3 flex items-center gap-2">
                      <Sparkles className="w-4 h-4" />
                      Interpretación
                    </h3>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">
                      {analysis.interpretation || 'No hay interpretación disponible'}
                    </p>
                    {analysis.context && typeof analysis.context === 'object' && (
                      <div className="mt-4 pt-4 border-t border-blue-200">
                        <p className="text-xs text-gray-600">
                          Features analizadas: {analysis.context.shap_features_analyzed || 'N/A'} | 
                          Features añadidas: {analysis.context.added_features_count || 0} | 
                          Clusters añadidos: {analysis.context.added_clusters_count || 0}
                        </p>
                      </div>
                    )}
                  </div>
                ) : (
                  // Legacy format (for backward compatibility)
                  <>
                    {analysis.original && analysis.counterfactual && (
                      <div className="grid grid-cols-2 gap-3">
                        <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
                          <p className="text-xs text-gray-600 mb-1">Original</p>
                          <p className="text-2xl font-bold text-gray-700">
                            {(analysis.original.prediction * 100).toFixed(0)}%
                          </p>
                        </div>
                        <div className="bg-emerald-50 rounded-xl p-4 border border-emerald-200">
                          <p className="text-xs text-emerald-700 mb-1">Contrafactual</p>
                          <p className="text-2xl font-bold text-emerald-600 flex items-center gap-1">
                            {(analysis.counterfactual.prediction * 100).toFixed(0)}%
                            <TrendingUp className="w-5 h-5" />
                          </p>
                        </div>
                      </div>
                    )}
                    {analysis.mainReason && (
                      <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                        <h3 className="text-sm font-semibold text-blue-700 mb-2 flex items-center gap-2">
                          <Sparkles className="w-4 h-4" />
                          Motivo Principal
                        </h3>
                        <p className="text-sm text-gray-700">{analysis.mainReason}</p>
                      </div>
                    )}
                    {analysis.recommendation && (
                      <div className="bg-purple-50 border border-purple-200 rounded-xl p-4">
                        <h3 className="text-sm font-semibold text-purple-700 mb-2 flex items-center gap-2">
                          <Target className="w-4 h-4" />
                          Recomendación
                        </h3>
                        <p className="text-sm text-gray-700">{analysis.recommendation}</p>
                      </div>
                    )}
                  </>
                )}
              </div>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-400" style={{ minHeight: '200px' }}>
                <div className="text-center">
                  <MessageSquare className="w-16 h-16 mx-auto mb-4 opacity-30" />
                  <p>Los resultados aparecerán aquí</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Bottom Section - Prompt */}
        <div className="mb-6">
          {/* Prompt Input */}
          <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-6">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Prompt</h3>
            
            {/* Breadcrumbs */}
            {promptItems.length > 0 && (
              <div className="mb-4 flex flex-wrap gap-2 items-center">
                <span className="text-xs text-gray-500 font-medium">Añadido:</span>
                {promptItems.map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center gap-1.5 bg-gray-100 border border-gray-200 rounded-full px-3 py-1.5 text-xs"
                  >
                    {item.type === 'cluster' && (
                      <div 
                        className="w-2 h-2 rounded-full" 
                        style={{ backgroundColor: item.color }}
                      />
                    )}
                    {item.type === 'variable' && (
                      <span className={item.impact === 'positive' ? 'text-emerald-600' : 'text-red-600'}>
                        {item.impact === 'positive' ? '+' : '-'}
                      </span>
                    )}
                    <span className="text-gray-700 font-medium">{item.name}</span>
                    <button
                      onClick={() => setPromptItems(promptItems.filter(i => i.id !== item.id))}
                      className="ml-1 p-0.5 hover:bg-gray-200 rounded-full transition-colors"
                      aria-label="Remove from prompt"
                    >
                      <X className="w-3 h-3 text-gray-500" />
                    </button>
                  </div>
                ))}
              </div>
            )}
            
            {/* Example Queries */}
            <div className="mb-4">
              <div className="flex flex-wrap gap-2">
                {exampleQueries.map((query, idx) => (
                  <button
                    key={idx}
                    onClick={() => setUserQuery(query)}
                    className="text-xs bg-gray-100 hover:bg-emerald-50 hover:text-emerald-700 px-3 py-2 rounded-full text-gray-600 transition-colors border border-gray-200 hover:border-emerald-300"
disabled={false}
                  >
                    {query}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex gap-3">
              <input
                type="text"
                value={userQuery}
                onChange={(e) => setUserQuery(e.target.value)}
                placeholder="Escribe tu pregunta aquí..."
                className="flex-1 bg-gray-50 border border-gray-300 rounded-xl px-4 py-3 text-gray-800 placeholder-gray-400 focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                onKeyPress={(e) => e.key === 'Enter' && handleAnalyze()}
              />
              <button
                onClick={handleAnalyze}
                disabled={!userQuery.trim() || isLoading}
                className="bg-[#22c55e] hover:bg-[#16a34a] disabled:bg-gray-300 disabled:cursor-not-allowed text-white px-6 py-3 rounded-xl font-semibold transition-all flex items-center gap-2 shadow-sm"
              >
                {isLoading ? (
                  <Loader2 className="w-5 h-5 animate-spin" />
                ) : (
                  <Send className="w-5 h-5" />
                )}
              </button>
            </div>
          </div>
        </div>
          </>
        ) : (
          /* Compara y Experimenta Tab Content */
          <>
            {/* Summary Section - Show when analysis exists */}
            {analysis?.scenario && analysis?.summary && (
              <div className="mb-6 space-y-4">
                {/* Summary Stats */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-gray-50 rounded-xl p-4 border border-gray-200">
                    <p className="text-xs text-gray-600 mb-1">Total Analizado</p>
                    <p className="text-2xl font-bold text-gray-700">
                      {analysis.summary.total_analyzed || 0}
                    </p>
                  </div>
                  <div className="bg-emerald-50 rounded-xl p-4 border border-emerald-200">
                    <p className="text-xs text-emerald-700 mb-1">Cambios Detectados</p>
                    <p className="text-2xl font-bold text-emerald-600 flex items-center gap-1">
                      {analysis.summary.total_changed || 0}
                      <TrendingUp className="w-5 h-5" />
                    </p>
                  </div>
                </div>
                {/* Scenario Summary */}
                <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                  <h3 className="text-sm font-semibold text-blue-700 mb-2 flex items-center gap-2">
                    <Sparkles className="w-4 h-4" />
                    Resumen del Escenario
                  </h3>
                  <p className="text-sm text-gray-700">
                    {analysis.scenario.query || 'Análisis de escenario completado'}
                  </p>
                </div>
              </div>
            )}
            
            {/* Main Grid Layout - Two columns */}
            <div className="grid grid-cols-2 gap-6 mb-6">
              {/* Left Column - Two boxes stacked */}
              <div className="space-y-6">
                {/* Box 1: Features with Increment/Decrement */}
                <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '400px' }}>
                  <h2 className="text-xl font-semibold text-gray-800 mb-6 flex items-center gap-2">
                    <TrendingUp className="w-5 h-5 text-emerald-600" />
                    Cambios en Features
                  </h2>
                  <div className="flex-1 overflow-y-auto pr-2 space-y-4">
                    {analysis?.dictionaryPerturbedFeatures && Object.keys(analysis.dictionaryPerturbedFeatures).length > 0 ? (
                      Object.entries(analysis.dictionaryPerturbedFeatures).map(([feature, changePercent], idx) => {
                        const isPositive = changePercent > 0;
                        const changeStr = isPositive ? `+${changePercent}%` : `${changePercent}%`;
                        return (
                          <div key={idx} className="bg-gray-50 rounded-xl p-4 border border-gray-200">
                            <div className="flex items-center justify-between mb-2">
                              <span className="font-semibold text-gray-800 text-sm">{feature}</span>
                              <span className={`font-bold text-sm ${
                                isPositive ? 'text-emerald-600' : 'text-red-600'
                              }`}>
                                {changeStr}
                              </span>
                            </div>
                            <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                              <div
                                className={`h-2 rounded-full transition-all ${
                                  isPositive ? 'bg-emerald-500' : 'bg-red-500'
                                }`}
                                style={{ width: `${Math.min(Math.abs(changePercent), 100)}%` }}
                              />
                            </div>
                          </div>
                        );
                      })
                    ) : (
                      <div className="flex items-center justify-center h-full text-gray-400">
                        <div className="text-center">
                          <TrendingUp className="w-16 h-16 mx-auto mb-4 opacity-30" />
                          <p className="text-lg">No hay cambios en features</p>
                          <p className="text-sm mt-2">Realiza una consulta para ver los cambios</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Box 2: Opportunities that have changed */}
                <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '400px' }}>
                  <h2 className="text-xl font-semibold text-gray-800 mb-6 flex items-center gap-2">
                    <Target className="w-5 h-5 text-emerald-600" />
                    Oportunidades Modificadas
                  </h2>
                  <div className="flex-1 overflow-y-auto pr-2 space-y-3">
                    {analysis?.changedTuples && analysis.changedTuples.length > 0 ? (
                      analysis.changedTuples.map((tuple, idx) => {
                        const oldPred = tuple.original_prediction;
                        const newPred = tuple.perturbed_prediction;
                        const oldConf = tuple.original_confidence || 0;
                        const newConf = tuple.perturbed_confidence || 0;
                        const isImproved = newPred > oldPred;
                        const change = newConf - oldConf;
                        const changeStr = change >= 0 ? `+${(change * 100).toFixed(1)}%` : `${(change * 100).toFixed(1)}%`;
                        const oldPredStr = oldPred === 0 ? 'No' : 'Sí';
                        const newPredStr = newPred === 0 ? 'No' : 'Sí';
                        
                        return (
                          <div
                            key={idx}
                            onClick={() => setSelectedTuple(tuple)}
                            className={`bg-gray-50 rounded-xl p-4 border-2 cursor-pointer transition-all hover:shadow-md ${
                              selectedTuple?.index === tuple.index 
                                ? 'border-emerald-500 bg-emerald-50' 
                                : 'border-gray-200 hover:border-gray-300'
                            }`}
                          >
                            <div className="flex items-center justify-between mb-2">
                              <div>
                                <p className="font-semibold text-gray-800 text-sm">Oportunidad #{tuple.index}</p>
                                <p className="text-xs text-gray-500">Índice: {tuple.index}</p>
                              </div>
                              <span className={`font-bold text-sm ${
                                isImproved ? 'text-emerald-600' : 'text-red-600'
                              }`}>
                                {changeStr}
                              </span>
                            </div>
                            <div className="flex items-center gap-3 text-xs text-gray-600 mb-2">
                              <span>Predicción: {oldPredStr} ({(oldConf * 100).toFixed(1)}%)</span>
                              <span>→</span>
                              <span>{newPredStr} ({(newConf * 100).toFixed(1)}%)</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div
                                className={`h-2 rounded-full transition-all ${
                                  isImproved ? 'bg-emerald-500' : 'bg-red-500'
                                }`}
                                style={{ width: `${Math.min(newConf * 100, 100)}%` }}
                              />
                            </div>
                          </div>
                        );
                      })
                    ) : (
                      <div className="flex items-center justify-center h-full text-gray-400">
                        <div className="text-center">
                          <Target className="w-16 h-16 mx-auto mb-4 opacity-30" />
                          <p className="text-lg">No hay oportunidades modificadas</p>
                          <p className="text-sm mt-2">Realiza una consulta para ver los cambios</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Right Column - Two boxes stacked */}
              <div className="space-y-6">
                {/* Box 3: Explanation of the Comparison */}
                <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '400px' }}>
                  <h2 className="text-xl font-semibold text-gray-800 mb-6 flex items-center gap-2">
                    <Sparkles className="w-5 h-5 text-emerald-600" />
                    Explicación de la Comparación
                  </h2>
                  <div className="flex-1 overflow-y-auto pr-2">
                    {analysis?.geminiAnalysis ? (
                      <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                        <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">
                          {analysis.geminiAnalysis}
                        </p>
                      </div>
                    ) : (
                      <div className="flex items-center justify-center h-full text-gray-400">
                        <div className="text-center">
                          <Sparkles className="w-16 h-16 mx-auto mb-4 opacity-30" />
                          <p className="text-lg">No hay explicación disponible</p>
                          <p className="text-sm mt-2">Realiza una consulta para obtener un análisis</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Box 4: Visor */}
                <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 flex flex-col" style={{ height: '400px' }}>
                  <h2 className="text-xl font-semibold text-gray-800 mb-6 flex items-center gap-2">
                    <BarChart3 className="w-5 h-5 text-emerald-600" />
                    Visor
                  </h2>
                  {selectedTuple ? (
                    <div className="flex-1 overflow-y-auto pr-2">
                      <div className="space-y-4">
                        {/* Tuple Info Header */}
                        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-4 border border-blue-200">
                          <div className="flex items-center justify-between mb-3">
                            <h3 className="text-sm font-semibold text-gray-800">Oportunidad #{selectedTuple.index}</h3>
                            <button
                              onClick={() => setSelectedTuple(null)}
                              className="text-gray-400 hover:text-gray-600 transition-colors"
                            >
                              <X className="w-4 h-4" />
                            </button>
                          </div>
                          <div className="grid grid-cols-2 gap-3 text-xs">
                            <div>
                              <p className="text-gray-600">Predicción Original</p>
                              <p className="font-bold text-gray-800">
                                {selectedTuple.original_prediction === 0 ? 'No' : 'Sí'} 
                                ({(selectedTuple.original_confidence * 100).toFixed(1)}%)
                              </p>
                            </div>
                            <div>
                              <p className="text-gray-600">Predicción Perturbada</p>
                              <p className="font-bold text-emerald-600">
                                {selectedTuple.perturbed_prediction === 0 ? 'No' : 'Sí'} 
                                ({(selectedTuple.perturbed_confidence * 100).toFixed(1)}%)
                              </p>
                            </div>
                          </div>
                        </div>

                        {/* SHAP Values - Original */}
                        {selectedTuple.original_shap && (
                          <div className="space-y-3">
                            <h4 className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                              <TrendingUp className="w-4 h-4 text-blue-600" />
                              SHAP Original
                            </h4>
                            <div className="space-y-2 max-h-32 overflow-y-auto">
                              {selectedTuple.original_shap.feature_contributions_percentage && 
                                Object.entries(selectedTuple.original_shap.feature_contributions_percentage)
                                  .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
                                  .slice(0, 5)
                                  .map(([feature, contribution]) => {
                                    const isPositive = contribution > 0;
                                    return (
                                      <div key={feature} className="bg-gray-50 rounded-lg p-2 border border-gray-200">
                                        <div className="flex items-center justify-between mb-1">
                                          <span className="text-xs font-medium text-gray-700">{feature}</span>
                                          <span className={`text-xs font-bold ${
                                            isPositive ? 'text-emerald-600' : 'text-red-600'
                                          }`}>
                                            {contribution > 0 ? '+' : ''}{contribution.toFixed(1)}%
                                          </span>
                                        </div>
                                        <div className="w-full bg-gray-200 rounded-full h-1.5">
                                          <div
                                            className={`h-1.5 rounded-full ${
                                              isPositive ? 'bg-emerald-500' : 'bg-red-500'
                                            }`}
                                            style={{ width: `${Math.min(Math.abs(contribution), 100)}%` }}
                                          />
                                        </div>
                                      </div>
                                    );
                                  })
                              }
                            </div>
                          </div>
                        )}

                        {/* SHAP Values - Perturbed */}
                        {selectedTuple.perturbed_shap && (
                          <div className="space-y-3">
                            <h4 className="text-sm font-semibold text-gray-700 flex items-center gap-2">
                              <TrendingDown className="w-4 h-4 text-emerald-600" />
                              SHAP Perturbado
                            </h4>
                            <div className="space-y-2 max-h-32 overflow-y-auto">
                              {selectedTuple.perturbed_shap.feature_contributions_percentage && 
                                Object.entries(selectedTuple.perturbed_shap.feature_contributions_percentage)
                                  .sort(([, a], [, b]) => Math.abs(b) - Math.abs(a))
                                  .slice(0, 5)
                                  .map(([feature, contribution]) => {
                                    const isPositive = contribution > 0;
                                    return (
                                      <div key={feature} className="bg-gray-50 rounded-lg p-2 border border-gray-200">
                                        <div className="flex items-center justify-between mb-1">
                                          <span className="text-xs font-medium text-gray-700">{feature}</span>
                                          <span className={`text-xs font-bold ${
                                            isPositive ? 'text-emerald-600' : 'text-red-600'
                                          }`}>
                                            {contribution > 0 ? '+' : ''}{contribution.toFixed(1)}%
                                          </span>
                                        </div>
                                        <div className="w-full bg-gray-200 rounded-full h-1.5">
                                          <div
                                            className={`h-1.5 rounded-full ${
                                              isPositive ? 'bg-emerald-500' : 'bg-red-500'
                                            }`}
                                            style={{ width: `${Math.min(Math.abs(contribution), 100)}%` }}
                                          />
                                        </div>
                                      </div>
                                    );
                                  })
                              }
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center justify-center h-full text-gray-400">
                      <div className="text-center">
                        <BarChart3 className="w-16 h-16 mx-auto mb-4 opacity-30" />
                        <p className="text-sm">Selecciona una oportunidad para ver sus valores SHAP locales</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Prompt Box - Same as interpretation tab */}
            <div className="bg-white rounded-3xl shadow-sm border border-gray-200 p-8 mb-6">
              <h2 className="text-xl font-semibold text-gray-800 mb-6 flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-emerald-600" />
                Comparaciones Adicionales
              </h2>
              
              {/* Breadcrumbs for added items */}
              {promptItems.length > 0 && (
                <div className="mb-4 flex flex-wrap gap-2 items-center">
                  <span className="text-xs text-gray-500 font-medium">Añadido:</span>
                  {promptItems.map((item) => (
                    <div
                      key={item.id}
                      className="flex items-center gap-1.5 bg-gray-100 border border-gray-200 rounded-full px-3 py-1.5 text-xs"
                    >
                      {item.type === 'cluster' && (
                        <div
                          className="w-2 h-2 rounded-full"
                          style={{ backgroundColor: item.color }}
                        />
                      )}
                      {item.type === 'variable' && (
                        <span className={item.impact === 'positive' ? 'text-emerald-600' : 'text-red-600'}>
                          {item.impact === 'positive' ? '+' : '-'}
                        </span>
                      )}
                      <span className="text-gray-700 font-medium">{item.name}</span>
                      <button
                        onClick={() => setPromptItems(promptItems.filter(i => i.id !== item.id))}
                        className="ml-1 p-0.5 hover:bg-gray-200 rounded-full transition-colors"
                        aria-label="Remove from prompt"
                      >
                        <X className="w-3 h-3 text-gray-500" />
                      </button>
                    </div>
                  ))}
                </div>
              )}
              
              <div className="flex gap-4 items-center">
                <input
                  type="text"
                  value={userQuery}
                  onChange={(e) => setUserQuery(e.target.value)}
                  placeholder="Escribe tu pregunta sobre comparaciones aquí..."
                  className="flex-1 bg-gray-50 border border-gray-300 rounded-xl px-4 py-3 text-gray-800 placeholder-gray-400 focus:ring-2 focus:ring-emerald-500 focus:border-transparent"
                  onKeyPress={(e) => e.key === 'Enter' && handleAnalyze()}
                />
                <button
                  onClick={handleAnalyze}
                  disabled={!userQuery.trim() || isLoading}
                  className="bg-[#22c55e] hover:bg-[#16a34a] disabled:bg-gray-300 disabled:cursor-not-allowed text-white px-6 py-3 rounded-xl font-semibold transition-all flex items-center gap-2 shadow-sm"
                >
                  {isLoading ? (
                    <Loader2 className="w-5 h-5 animate-spin" />
                  ) : (
                    <Send className="w-5 h-5" />
                  )}
                  Enviar
                </button>
              </div>
            </div>
          </>
        )}
        </div>
      </div>

      {/* Venn Diagram Modal - Only show on interpretation tab */}
      {promptTab === 'interpretation' && (
        <VennDiagramModal
          isOpen={showVennModal}
          onClose={() => setShowVennModal(false)}
          clusters={clusters}
          type={vennType}
        />
      )}
    </div>
  );
};

export default SHAPDashboard;


