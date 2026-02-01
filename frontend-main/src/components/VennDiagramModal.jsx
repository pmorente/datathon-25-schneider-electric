import React, { useMemo, useState, useRef } from 'react';
import { X, TrendingUp, TrendingDown } from 'lucide-react';

const VennDiagramModal = ({ isOpen, onClose, clusters, type }) => {
  if (!isOpen || !clusters || clusters.length === 0) return null;

  // Get feature names from each cluster
  const getFeatureNames = (cluster, type) => {
    const features = type === 'positive' ? cluster.positiveFeatures : cluster.negativeFeatures;
    return features ? features.map(f => f.feature) : [];
  };

  // Pan and zoom state for dragging
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [expandedRegion, setExpandedRegion] = useState(null); // Track which region is expanded
  const [selectedIntersections, setSelectedIntersections] = useState(new Set()); // Track selected intersections
  const svgRef = useRef(null);

  // Calculate circle positions for Venn diagram (much larger)
  const calculateCirclePositions = (numClusters) => {
    const centerX = 1500;
    const centerY = 1200;
    const radius = 350;
    const positions = [];

    if (numClusters === 1) {
      positions.push({ x: centerX, y: centerY });
    } else if (numClusters === 2) {
      positions.push({ x: centerX - 200, y: centerY });
      positions.push({ x: centerX + 200, y: centerY });
    } else if (numClusters === 3) {
      // Triangle layout
      positions.push({ x: centerX, y: centerY - 250 });
      positions.push({ x: centerX - 220, y: centerY + 200 });
      positions.push({ x: centerX + 220, y: centerY + 200 });
    } else if (numClusters === 4) {
      // Square layout
      positions.push({ x: centerX - 200, y: centerY - 200 });
      positions.push({ x: centerX + 200, y: centerY - 200 });
      positions.push({ x: centerX - 200, y: centerY + 200 });
      positions.push({ x: centerX + 200, y: centerY + 200 });
    } else {
      // For more than 4, use a circular layout
      const angleStep = (2 * Math.PI) / numClusters;
      for (let i = 0; i < numClusters; i++) {
        const angle = i * angleStep - Math.PI / 2;
        positions.push({
          x: centerX + Math.cos(angle) * 300,
          y: centerY + Math.sin(angle) * 300
        });
      }
    }
    return positions;
  };

  // Calculate intersections and features in each region
  const vennData = useMemo(() => {
    const clusterFeatures = clusters.map(cluster => ({
      id: cluster.id,
      name: cluster.name,
      color: cluster.color,
      features: new Set(getFeatureNames(cluster, type))
    }));

    const allFeatures = new Set();
    clusterFeatures.forEach(cf => {
      cf.features.forEach(f => allFeatures.add(f));
    });

    // Calculate which clusters contain each feature (using names instead of IDs)
    const featureClusters = {};
    allFeatures.forEach(feature => {
      featureClusters[feature] = clusterFeatures
        .filter(cf => cf.features.has(feature))
        .map(cf => cf.name);
    });

    // Group features by intersection pattern (region) - using names
    const regions = {};
    Object.entries(featureClusters).forEach(([feature, clusterNames]) => {
      const key = clusterNames.sort().join(',');
      if (!regions[key]) {
        regions[key] = {
          clusterNames: clusterNames,
          clusterIds: clusterNames.map(name => {
            const cf = clusterFeatures.find(c => c.name === name);
            return cf ? cf.id : null;
          }).filter(id => id !== null),
          features: []
        };
      }
      regions[key].features.push(feature);
    });

    const positions = calculateCirclePositions(clusters.length);

    return {
      clusterFeatures: clusterFeatures.map((cf, idx) => ({
        ...cf,
        position: positions[idx] || { x: 1500, y: 1200 }
      })),
      regions: Object.values(regions),
      allFeatures: Array.from(allFeatures)
    };
  }, [clusters, type]);

  const radius = 350;
  const svgWidth = 3000;
  const svgHeight = 2400;

  // Calculate region center for text placement
  const getRegionCenter = (clusterNames) => {
    if (clusterNames.length === 1) {
      const cluster = vennData.clusterFeatures.find(cf => cf.name === clusterNames[0]);
      return cluster ? cluster.position : { x: 1500, y: 1200 };
    }
    // For intersections, calculate center of involved circles
    const involvedClusters = vennData.clusterFeatures.filter(cf => 
      clusterNames.includes(cf.name)
    );
    const avgX = involvedClusters.reduce((sum, cf) => sum + cf.position.x, 0) / involvedClusters.length;
    const avgY = involvedClusters.reduce((sum, cf) => sum + cf.position.y, 0) / involvedClusters.length;
    return { x: avgX, y: avgY };
  };

  // Calculate initial pan to center the diagram
  const initialPan = useMemo(() => {
    if (clusters.length === 0) return { x: 0, y: 0 };
    const centerX = 1500;
    const centerY = 1200;
    // Center the view on the diagram (viewBox width/height will be ~800x600)
    return {
      x: centerX - 400,
      y: centerY - 300
    };
  }, [clusters.length]);

  // Pan handlers - simpler approach
  const handleMouseDown = (e) => {
    if (e.button !== 0) return; // Only left mouse button
    e.preventDefault();
    setIsDragging(true);
    setDragStart({
      x: e.clientX,
      y: e.clientY
    });
  };

  const handleMouseMove = (e) => {
    if (!isDragging) return;
    e.preventDefault();
    // Calculate pan based on mouse movement (inverse because we're moving the viewBox)
    const deltaX = (e.clientX - dragStart.x) * (svgWidth / 800); // Scale factor for viewBox
    const deltaY = (e.clientY - dragStart.y) * (svgHeight / 600); // Scale factor for viewBox
    setPan({
      x: pan.x - deltaX,
      y: pan.y - deltaY
    });
    setDragStart({
      x: e.clientX,
      y: e.clientY
    });
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  // Zoom handler
  const handleWheel = (e) => {
    e.preventDefault();
    const delta = e.deltaY > 0 ? 0.9 : 1.1; // Zoom out or in
    const newZoom = Math.max(0.5, Math.min(3, zoom * delta)); // Limit zoom between 0.5x and 3x
    
    // Calculate zoom point relative to SVG
    const rect = e.currentTarget.getBoundingClientRect();
    const mouseX = e.clientX - rect.left;
    const mouseY = e.clientY - rect.top;
    
    // Convert mouse position to SVG coordinates
    const viewBoxWidth = 800 / zoom;
    const viewBoxHeight = 600 / zoom;
    const svgX = pan.x + (mouseX / rect.width) * viewBoxWidth;
    const svgY = pan.y + (mouseY / rect.height) * viewBoxHeight;
    
    // Adjust pan to zoom towards mouse position
    const newViewBoxWidth = 800 / newZoom;
    const newViewBoxHeight = 600 / newZoom;
    const newPanX = svgX - (mouseX / rect.width) * newViewBoxWidth;
    const newPanY = svgY - (mouseY / rect.height) * newViewBoxHeight;
    
    setZoom(newZoom);
    setPan({ x: newPanX, y: newPanY });
  };

  // Initialize pan position and reset on close
  React.useEffect(() => {
    if (isOpen) {
      setPan(initialPan);
      setZoom(1);
      setExpandedRegion(null);
    } else {
      setPan({ x: 0, y: 0 });
      setZoom(1);
      setExpandedRegion(null);
      setSelectedIntersections(new Set());
    }
  }, [isOpen, initialPan]);

  return (
    <div 
      className="fixed inset-0 z-50 flex items-center justify-center"
      onClick={onClose}
    >
      {/* Backdrop with blur effect */}
      <div 
        className="absolute inset-0 bg-black/40 backdrop-blur-sm"
        onClick={onClose}
      />
      
      {/* Modal Content */}
      <div 
        className="relative bg-white rounded-3xl shadow-2xl border border-gray-200 w-full max-w-6xl max-h-[90vh] overflow-hidden flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className={`p-6 border-b border-gray-200 flex items-center justify-between ${
          type === 'positive' ? 'bg-emerald-50' : 'bg-red-50'
        }`}>
          <div className="flex items-center gap-3">
            {type === 'positive' ? (
              <TrendingUp className="w-6 h-6 text-emerald-600" />
            ) : (
              <TrendingDown className="w-6 h-6 text-red-600" />
            )}
            <h2 className="text-2xl font-bold text-gray-800">
              Diagrama de Venn - Características {type === 'positive' ? 'Positivas' : 'Negativas'}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-200 rounded-full transition-colors"
            aria-label="Cerrar"
          >
            <X className="w-5 h-5 text-gray-600" />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-hidden flex gap-6 p-6">
          {/* Left Panel - Venn Diagram */}
          <div className="flex-1 flex flex-col min-w-0">
            {/* Cluster Legend */}
            <div className="mb-4">
              <h3 className="text-sm font-semibold text-gray-700 mb-3">Clusters:</h3>
              <div className="flex flex-wrap gap-3">
                {vennData.clusterFeatures.map((cf) => (
                  <div key={cf.id} className="flex items-center gap-2 bg-gray-50 rounded-lg px-3 py-2 border border-gray-200">
                    <div 
                      className="w-4 h-4 rounded-full" 
                      style={{ backgroundColor: cf.color }}
                    />
                    <span className="text-sm font-medium text-gray-800">{cf.name}</span>
                    <span className="text-xs text-gray-500">({cf.features.size})</span>
                  </div>
                ))}
              </div>
            </div>

              {/* Venn Diagram SVG */}
            <div 
              className="flex-1 bg-gray-50 rounded-xl p-4 border border-gray-200 overflow-hidden relative"
              style={{ minHeight: '500px', cursor: isDragging ? 'grabbing' : 'grab' }}
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleMouseUp}
              onMouseLeave={handleMouseUp}
              onWheel={handleWheel}
            >
            <div className="absolute top-2 right-2 flex gap-2 z-10">
              <div className="text-xs text-gray-500 bg-white px-2 py-1 rounded border border-gray-200">
                Arrastra para mover | Rueda para zoom
              </div>
              <div className="text-xs text-gray-500 bg-white px-2 py-1 rounded border border-gray-200">
                Zoom: {(zoom * 100).toFixed(0)}%
              </div>
            </div>
            <svg 
              ref={svgRef}
              width="100%"
              height="100%"
              viewBox={`${pan.x} ${pan.y} ${800 / zoom} ${600 / zoom}`}
              preserveAspectRatio="xMidYMid meet"
              style={{ 
                display: 'block'
              }}
            >
              {/* Draw circles with semi-transparent fill */}
              {vennData.clusterFeatures.map((cf, idx) => {
                // Use red color for negative type, otherwise use cluster color
                const circleColor = type === 'negative' ? '#ef4444' : cf.color;
                return (
                  <g key={cf.id}>
                    <circle
                      cx={cf.position.x}
                      cy={cf.position.y}
                      r={radius}
                      fill={circleColor}
                      fillOpacity="0.3"
                      stroke={circleColor}
                      strokeWidth="4"
                      className="transition-opacity hover:opacity-60"
                    />
                    {/* Cluster label - split into multiple lines if needed */}
                    {cf.name.length > 30 ? (
                      <>
                        {/* Split long names into multiple lines */}
                        {cf.name.split(' ').reduce((lines, word, idx, words) => {
                          if (idx === 0) {
                            lines.push([word]);
                            return lines;
                          }
                          const lastLine = lines[lines.length - 1];
                          const testLine = [...lastLine, word].join(' ');
                          if (testLine.length > 30 && lastLine.length > 0) {
                            lines.push([word]);
                          } else {
                            lastLine.push(word);
                          }
                          return lines;
                        }, []).map((line, lineIdx, allLines) => (
                          <text
                            key={lineIdx}
                            x={cf.position.x}
                            y={cf.position.y - radius - 60 + (lineIdx * 35)}
                            textAnchor="middle"
                            className="font-semibold fill-gray-800"
                            fontSize="24"
                            fontWeight="bold"
                          >
                            {line.join(' ')}
                          </text>
                        ))}
                        <text
                          x={cf.position.x}
                          y={cf.position.y - radius - 10}
                          textAnchor="middle"
                          className="fill-gray-600"
                          fontSize="18"
                        >
                          ({cf.features.size})
                        </text>
                      </>
                    ) : (
                      <>
                        <text
                          x={cf.position.x}
                          y={cf.position.y - radius - 50}
                          textAnchor="middle"
                          className="font-semibold fill-gray-800"
                          fontSize="28"
                          fontWeight="bold"
                        >
                          {cf.name}
                        </text>
                        <text
                          x={cf.position.x}
                          y={cf.position.y - radius - 15}
                          textAnchor="middle"
                          className="fill-gray-600"
                          fontSize="20"
                        >
                          ({cf.features.size})
                        </text>
                      </>
                    )}
                  </g>
                );
              })}

              {/* Draw intersection indicators - simple arrow/pointer */}
              {vennData.regions.map((region, idx) => {
                const center = getRegionCenter(region.clusterNames);
                const isExclusive = region.clusterNames.length === 1;
                
                // Only show features in intersections (not exclusive regions)
                if (isExclusive) return null;
                
                const regionKey = region.clusterNames.sort().join(',');
                const isSelected = selectedIntersections.has(regionKey);
                const indicatorColor = isSelected 
                  ? (type === 'negative' ? '#dc2626' : '#059669')
                  : (type === 'negative' ? '#ef4444' : '#10b981');
                
                return (
                  <g 
                    key={`region-${idx}`}
                    style={{ cursor: 'pointer' }}
                    onClick={(e) => {
                      e.stopPropagation();
                      const newSelected = new Set(selectedIntersections);
                      if (isSelected) {
                        newSelected.delete(regionKey);
                      } else {
                        newSelected.add(regionKey);
                      }
                      setSelectedIntersections(newSelected);
                    }}
                  >
                    {/* Arrow pointing to the right panel */}
                    <path
                      d={`M ${center.x} ${center.y} L ${center.x + 40} ${center.y - 15} L ${center.x + 40} ${center.y - 5} L ${center.x + 60} ${center.y - 5} L ${center.x + 60} ${center.y + 5} L ${center.x + 40} ${center.y + 5} L ${center.x + 40} ${center.y + 15} Z`}
                      fill={indicatorColor}
                      fillOpacity={isSelected ? "0.9" : "0.6"}
                      stroke={indicatorColor}
                      strokeWidth="2"
                    />
                    
                    {/* Feature count badge on arrow */}
                    <circle
                      cx={center.x + 50}
                      cy={center.y}
                      r="18"
                      fill="white"
                      stroke={indicatorColor}
                      strokeWidth="2"
                    />
                    <text
                      x={center.x + 50}
                      y={center.y}
                      textAnchor="middle"
                      dominantBaseline="middle"
                      className="font-bold"
                      fill={indicatorColor}
                      fontSize="12"
                    >
                      {region.features.length}
                    </text>
                    
                    {/* Tooltip area */}
                    <title>
                      {region.clusterNames.join(' ∩ ')}: {region.features.length} características
                    </title>
                  </g>
                );
              })}
            </svg>
          </div>
          </div>

          {/* Right Panel - Selected Intersections */}
          <div className="w-80 flex-shrink-0 flex flex-col">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">
              Intersecciones Seleccionadas
            </h3>
            <div className="flex-1 overflow-y-auto space-y-3 pr-2">
              {vennData.regions
                .filter(region => !(region.clusterNames.length === 1))
                .filter(region => selectedIntersections.has(region.clusterNames.sort().join(',')))
                .map((region, idx) => {
                  const regionKey = region.clusterNames.sort().join(',');
                  return (
                    <div
                      key={idx}
                      className={`rounded-xl p-4 border-2 ${
                        type === 'positive'
                          ? 'border-emerald-300 bg-emerald-50'
                          : 'border-red-300 bg-red-50'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-3">
                        <h4 className="font-semibold text-gray-800 text-sm">
                          {region.clusterNames.join(' ∩ ')}
                        </h4>
                        <button
                          onClick={() => {
                            const newSelected = new Set(selectedIntersections);
                            newSelected.delete(regionKey);
                            setSelectedIntersections(newSelected);
                          }}
                          className="text-gray-500 hover:text-gray-700"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      </div>
                      <div className="space-y-2">
                        {region.features.map((feature, fIdx) => (
                          <div
                            key={fIdx}
                            className="bg-white rounded-lg px-3 py-2 text-sm text-gray-700 border border-gray-200"
                          >
                            {feature}
                          </div>
                        ))}
                      </div>
                      <div className="mt-3 pt-3 border-t border-gray-200">
                        <span className="text-xs text-gray-500">
                          {region.features.length} {region.features.length === 1 ? 'característica' : 'características'}
                        </span>
                      </div>
                    </div>
                  );
                })}
              {vennData.regions
                .filter(region => !(region.clusterNames.length === 1))
                .filter(region => selectedIntersections.has(region.clusterNames.sort().join(',')))
                .length === 0 && (
                  <div className="text-center text-gray-400 py-8">
                    <p className="text-sm">No hay intersecciones seleccionadas</p>
                    <p className="text-xs mt-2">Selecciona intersecciones en el diagrama</p>
                  </div>
                )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default VennDiagramModal;
