// Global SHAP drivers
export const globalDrivers = [
  // Positive drivers
  { feature: 'Engagement Score', importance: 0.45, impact: 'positive', cluster: 'All', info: 'Mide el nivel de interacción y participación del cliente con nuestros productos y servicios. Incluye frecuencia de uso, asistencia a webinars, y respuestas a comunicaciones.' },
  { feature: 'Hit Rate', importance: 0.38, impact: 'positive', cluster: 'All', info: 'Porcentaje de propuestas ganadas vs. total de propuestas presentadas. Un hit rate alto indica una mejor alineación entre nuestra oferta y las necesidades del cliente.' },
  { feature: 'Deal Size', importance: 0.32, impact: 'positive', cluster: 'All', info: 'Valor total del acuerdo en términos monetarios. Los deals más grandes suelen tener mayor probabilidad de cierre debido al compromiso de recursos involucrados.' },
  { feature: 'Customer Satisfaction', importance: 0.28, impact: 'positive', cluster: 'All', info: 'Nivel de satisfacción del cliente basado en encuestas, feedback y experiencias previas. Clientes satisfechos tienen mayor probabilidad de renovar o expandir.' },
  { feature: 'Product Fit', importance: 0.25, impact: 'positive', cluster: 'All', info: 'Grado de alineación entre nuestras soluciones y los requisitos específicos del cliente. Un mejor fit reduce fricción en el proceso de venta.' },
  { feature: 'Sales Velocity', importance: 0.22, impact: 'positive', cluster: 'All', info: 'Velocidad a la que avanza el proceso de venta. Deals que avanzan rápidamente indican mayor interés y compromiso del cliente.' },
  { feature: 'Relationship Strength', importance: 0.20, impact: 'positive', cluster: 'All', info: 'Calidad y profundidad de la relación con los stakeholders clave. Relaciones sólidas facilitan la toma de decisiones y reducen riesgos percibidos.' },
  { feature: 'Technical Alignment', importance: 0.18, impact: 'positive', cluster: 'All', info: 'Compatibilidad técnica entre nuestras soluciones y la infraestructura existente del cliente. Mejor alineación reduce barreras de implementación.' },
  { feature: 'Budget Availability', importance: 0.15, impact: 'positive', cluster: 'All', info: 'Disponibilidad confirmada de presupuesto para la inversión. Presupuesto aprobado elimina una de las principales barreras de cierre.' },
  { feature: 'Decision Maker Access', importance: 0.12, impact: 'positive', cluster: 'All', info: 'Acceso directo a los tomadores de decisión final. Comunicación directa acelera el proceso y aumenta la probabilidad de cierre.' },
  // Negative drivers
  { feature: 'Competitor Presence', importance: 0.42, impact: 'negative', cluster: 'All', info: 'Presencia activa de competidores en el proceso de decisión. Competidores fuertes pueden reducir nuestra probabilidad de ganar el deal.' },
  { feature: 'Response Time', importance: 0.35, impact: 'negative', cluster: 'All', info: 'Tiempo de respuesta a consultas y solicitudes del cliente. Respuestas lentas pueden indicar falta de prioridad o recursos insuficientes.' },
  { feature: 'Price Sensitivity', importance: 0.30, impact: 'negative', cluster: 'All', info: 'Grado en que el precio es un factor crítico en la decisión. Alta sensibilidad al precio puede reducir la probabilidad si no hay diferenciación clara.' },
  { feature: 'Contract Complexity', importance: 0.25, impact: 'negative', cluster: 'All', info: 'Complejidad de los términos contractuales y negociación. Contratos complejos pueden retrasar o bloquear el cierre del deal.' },
  { feature: 'Procurement Delays', importance: 0.22, impact: 'negative', cluster: 'All', info: 'Retrasos en el proceso de procurement o adquisiciones. Procesos largos aumentan el riesgo de que el deal se enfríe o se cancele.' },
  { feature: 'Technical Barriers', importance: 0.20, impact: 'negative', cluster: 'All', info: 'Barreras técnicas que dificultan la implementación. Problemas técnicos pueden hacer que el cliente busque alternativas más simples.' },
  { feature: 'Budget Constraints', importance: 0.18, impact: 'negative', cluster: 'All', info: 'Limitaciones o restricciones presupuestarias del cliente. Presupuesto insuficiente puede reducir el tamaño del deal o cancelarlo.' },
  { feature: 'Stakeholder Misalignment', importance: 0.15, impact: 'negative', cluster: 'All', info: 'Desalineación entre diferentes stakeholders sobre objetivos o prioridades. Falta de consenso puede bloquear la decisión final.' },
  { feature: 'Integration Challenges', importance: 0.12, impact: 'negative', cluster: 'All', info: 'Desafíos para integrar nuestras soluciones con sistemas existentes. Complejidad de integración puede disuadir al cliente.' },
  { feature: 'Regulatory Issues', importance: 0.10, impact: 'negative', cluster: 'All', info: 'Problemas o preocupaciones regulatorias o de cumplimiento. Requisitos regulatorios pueden requerir soluciones específicas o retrasar decisiones.' }
];

// Clusters data
export const clusters = [
  { id: 1, name: 'Competitor-driven', count: 234, winRate: 0.34, color: '#5ebc9c', info: 'Este cluster agrupa oportunidades donde la presencia de competidores es el factor más crítico. Los deals en este cluster tienen un win rate más bajo (34%) debido a la intensa competencia. Requieren estrategias de diferenciación clara y respuesta rápida.' },
  { id: 2, name: 'Engagement-driven', count: 189, winRate: 0.67, color: '#4aa88a', info: 'Oportunidades caracterizadas por alto nivel de engagement del cliente. Este cluster muestra el win rate más alto (67%) ya que los clientes altamente comprometidos tienen mayor probabilidad de cerrar. Prioriza mantener el momentum y la comunicación constante.' },
  { id: 3, name: 'Price-sensitive', count: 156, winRate: 0.45, color: '#6bc9a9', info: 'Cluster donde el precio es el factor determinante en la decisión. Los clientes en este grupo son muy sensibles a los costos y requieren propuestas de valor claras. Win rate moderado (45%) que puede mejorarse con enfoque en ROI y beneficios a largo plazo.' },
  { id: 4, name: 'Fast-movers', count: 121, winRate: 0.72, color: '#3d9578', info: 'Oportunidades que avanzan rápidamente en el proceso de venta. Este cluster tiene el segundo win rate más alto (72%) debido a la velocidad de decisión. Requiere respuesta ágil y capacidad de ejecución rápida para capitalizar el momentum.' }
];

// Opportunities data
export const opportunities = [
  // Cluster 1 - Competitor-driven
  { 
    id: 'OPP-001', 
    name: 'Enterprise Software Deal',
    prediction: 0.42,
    cluster: 1,
    shapValues: [
      { feature: 'Competitor Presence', value: -0.25, impact: 'negative' },
      { feature: 'Engagement Score', value: 0.15, impact: 'positive' },
      { feature: 'Deal Size', value: 0.08, impact: 'positive' },
      { feature: 'Response Time', value: -0.12, impact: 'negative' }
    ]
  },
  { 
    id: 'OPP-003', 
    name: 'Manufacturing Automation',
    prediction: 0.38,
    cluster: 1,
    shapValues: [
      { feature: 'Competitor Presence', value: -0.28, impact: 'negative' },
      { feature: 'Engagement Score', value: 0.12, impact: 'positive' },
      { feature: 'Deal Size', value: 0.06, impact: 'positive' },
      { feature: 'Response Time', value: -0.15, impact: 'negative' }
    ]
  },
  { 
    id: 'OPP-004', 
    name: 'Industrial IoT Solution',
    prediction: 0.35,
    cluster: 1,
    shapValues: [
      { feature: 'Competitor Presence', value: -0.30, impact: 'negative' },
      { feature: 'Engagement Score', value: 0.10, impact: 'positive' },
      { feature: 'Deal Size', value: 0.05, impact: 'positive' },
      { feature: 'Response Time', value: -0.18, impact: 'negative' }
    ]
  },
  // Cluster 2 - Engagement-driven
  { 
    id: 'OPP-002', 
    name: 'Cloud Migration Project',
    prediction: 0.78,
    cluster: 2,
    shapValues: [
      { feature: 'Engagement Score', value: 0.32, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.18, impact: 'positive' },
      { feature: 'Competitor Presence', value: -0.08, impact: 'negative' },
      { feature: 'Deal Size', value: 0.12, impact: 'positive' }
    ]
  },
  { 
    id: 'OPP-005', 
    name: 'Digital Transformation Initiative',
    prediction: 0.82,
    cluster: 2,
    shapValues: [
      { feature: 'Engagement Score', value: 0.35, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.20, impact: 'positive' },
      { feature: 'Competitor Presence', value: -0.05, impact: 'negative' },
      { feature: 'Deal Size', value: 0.15, impact: 'positive' }
    ]
  },
  { 
    id: 'OPP-006', 
    name: 'Energy Management System',
    prediction: 0.75,
    cluster: 2,
    shapValues: [
      { feature: 'Engagement Score', value: 0.30, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.16, impact: 'positive' },
      { feature: 'Competitor Presence', value: -0.10, impact: 'negative' },
      { feature: 'Deal Size', value: 0.10, impact: 'positive' }
    ]
  },
  // Cluster 3 - Price-sensitive
  { 
    id: 'OPP-007', 
    name: 'Budget-Conscious Upgrade',
    prediction: 0.45,
    cluster: 3,
    shapValues: [
      { feature: 'Deal Size', value: -0.15, impact: 'negative' },
      { feature: 'Engagement Score', value: 0.20, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.12, impact: 'positive' },
      { feature: 'Response Time', value: -0.08, impact: 'negative' }
    ]
  },
  { 
    id: 'OPP-008', 
    name: 'Cost Optimization Project',
    prediction: 0.48,
    cluster: 3,
    shapValues: [
      { feature: 'Deal Size', value: -0.12, impact: 'negative' },
      { feature: 'Engagement Score', value: 0.18, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.14, impact: 'positive' },
      { feature: 'Response Time', value: -0.10, impact: 'negative' }
    ]
  },
  // Cluster 4 - Fast-movers
  { 
    id: 'OPP-009', 
    name: 'Quick Implementation Deal',
    prediction: 0.72,
    cluster: 4,
    shapValues: [
      { feature: 'Response Time', value: 0.25, impact: 'positive' },
      { feature: 'Engagement Score', value: 0.22, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.15, impact: 'positive' },
      { feature: 'Competitor Presence', value: -0.05, impact: 'negative' }
    ]
  },
  { 
    id: 'OPP-010', 
    name: 'Rapid Deployment Initiative',
    prediction: 0.68,
    cluster: 4,
    shapValues: [
      { feature: 'Response Time', value: 0.22, impact: 'positive' },
      { feature: 'Engagement Score', value: 0.20, impact: 'positive' },
      { feature: 'Hit Rate', value: 0.13, impact: 'positive' },
      { feature: 'Competitor Presence', value: -0.08, impact: 'negative' }
    ]
  }
];

// Example queries
export const exampleQueries = [
  "¿Cuáles son las principales características que influyen en el éxito de las oportunidades?",
  "¿Qué diferencias hay entre los clusters con mayor y menor tasa de éxito?",
  "¿Qué factores están impactando negativamente en las oportunidades actuales?",
  "Explícame las tendencias generales en los datos de hoy",
  "¿Qué características positivas comparten los clusters más exitosos?"
];

