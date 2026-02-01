from services import explanatory_methods, segmentation
from model import RandomForest
from sklearn.cluster import KMeans

if __name__ == "__main__":
    # 1. Entrenar el modelo
    print("Entrenando modelo...")
    model = RandomForest()
    
    # # 2. Calcular valores SHAP (retorna dos reportes)
    # print("\nCalculando valores SHAP...")
    # shap_report_global, shap_report_local = explanatory_methods.shap(model)

    # 3. Clústering / Segmentación
    print("\nClústering...")
    cluster_report = segmentation.cluster_opportunities(model)

    # 4. Interpretación
    # Interpretación ejecutiva de los clústeres

    # ------------------------------------------------------------
    # Clúster 0 — Oportunidades complejas de baja conversión
    # ------------------------------------------------------------
    # Descripción ejecutiva:
    # Clientes con alta actividad comercial, pero con baja tasa de éxito histórica
    # y una vinculación contractual limitada. Aunque requieren mucho contacto e 
    # interacción, estos esfuerzos no se traducen en cierres efectivos, lo que 
    # sugiere fricción, indecisión o falta de alineación con la oferta.
    #
    # Insight de negocio:
    # Segmento de difícil conversión que puede necesitar:
    # - una estrategia comercial más personalizada,
    # - revisiones de propuesta de valor o pricing,
    # - mayor claridad en beneficios o diferenciadores.
    # Supone un consumo elevado de recursos comerciales con retorno reducido.
    # ------------------------------------------------------------


    # ------------------------------------------------------------
    # Clúster 1 — Clientes fieles de alta probabilidad
    # ------------------------------------------------------------
    # Descripción ejecutiva:
    # Clientes con un histórico muy favorable, múltiples contratos activos
    # y una tasa de conversión claramente superior al resto. Requieren poco esfuerzo
    # comercial adicional y tienen una relación sólida y estable con la empresa.
    #
    # Insight de negocio:
    # Segmento prioritario para mantener y expandir.
    # Oportunidades rápidas y eficientes:
    # - alto retorno por interacción,
    # - coste comercial bajo,
    # - potencial para crecimiento orgánico y upselling.
    # ------------------------------------------------------------


    # ------------------------------------------------------------
    # Clúster 2 — Clientes estratégicos bajo presión competitiva
    # ------------------------------------------------------------
    # Descripción ejecutiva:
    # Clientes con un historial significativo de consumo (productos A y B),
    # pero que operan en un entorno donde el competidor Z está fuertemente presente.
    # A pesar de la presión competitiva, presentan una tasa de cierre positiva.
    #
    # Insight de negocio:
    # Segmento pequeño pero de alto valor estratégico:
    # - requiere fortalecer la diferenciación frente a Z,
    # - oportunidades con potencial si se actúa en retención y propuesta de valor,
    # - ideal para acciones personalizadas de fidelización.
    # ------------------------------------------------------------   