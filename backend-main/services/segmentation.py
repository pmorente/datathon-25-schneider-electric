import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from model import RandomForest
import json
import google.generativeai as genai
import os

def describe_cluster(df, feature_names, cluster_id):
    """
    Genera una descripción simple del cluster basada en las diferencias
    entre las medias del cluster y las medias globales.
    Devuelve un texto como:
    'cust_hitrate alto, competitor_X bajo, product_A_sold alto'
    """
    global_means = df[feature_names].mean()
    cluster_means = df[df["cluster"] == cluster_id][feature_names].mean()

    # Diferencias: positivo = más alto que la media, negativo = más bajo
    diffs = cluster_means - global_means

    # Tomamos las 3 features más distintas
    top_features = diffs.abs().sort_values(ascending=False).head(3)

    description_parts = []
    for f in top_features.index:
        direction = "alto" if diffs[f] > 0 else "bajo"
        description_parts.append(f"{f} {direction}")

    return ", ".join(description_parts)


def cluster_opportunities(model_instance, n_clusters=3):
    # 1. Cogemos el dataset ya preprocesado
    df = model_instance.schneider_electric_challenge_preprocessed.copy()
    
    # 2. Separamos features y target
    X = df.drop(columns=["target_variable"])
    y = df["target_variable"]
    
    feature_names = X.columns.tolist()

    print(f"Features: {feature_names}")

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=n_clusters, random_state=10)
    cluster_labels = kmeans.fit_predict(X_scaled)
    
    df["cluster"] = cluster_labels

    # Obtener los centroides del clustering (valores promedio de cada feature por cluster)
    cluster_centers = kmeans.cluster_centers_  # Shape: (n_clusters, n_features)
    
    # Calcular el centroide global (media de todos los datos escalados)
    global_center = X_scaled.mean(axis=0)  # Shape: (n_features,)

    resultados = []

    global_win_rate = y.mean()

    for c in range(n_clusters):
        df_c = df[df["cluster"] == c]
        size = len(df_c)
        size_pct = size / len(df)
        
        win_rate = df_c["target_variable"].mean()

        # Descripción automática del cluster:
        description = describe_cluster(df, feature_names, c)
        
        # Calcular diferencias entre el centroide del cluster y el centroide global
        # Esto nos dice qué features son más distintivas para este cluster
        cluster_center = cluster_centers[c]  # Centroide de este cluster
        differences = cluster_center - global_center  # Diferencias normalizadas
        
        # Crear lista de features con sus diferencias
        feature_diffs = []
        for i, feature in enumerate(feature_names):
            feature_diffs.append({
                "feature": feature,
                "difference": float(differences[i]),
                "abs_difference": float(abs(differences[i]))
            })
        
        # Ordenar por diferencia absoluta (más distintivas primero)
        feature_diffs.sort(key=lambda x: x["abs_difference"], reverse=True)
        
        # Separar en positivas (valores más altos que la media) y negativas (más bajos)
        positive_features = [f for f in feature_diffs if f["difference"] > 0][:4]
        negative_features = [f for f in feature_diffs if f["difference"] < 0][:4]
        
        # Ordenar negativas por diferencia absoluta (más negativas primero)
        negative_features.sort(key=lambda x: x["difference"])

        resultados.append({
            "cluster": c,
            "size": size,
            "size_pct": float(size_pct),
            "win_rate": float(win_rate),
            "description": description,
            "positive_impact_features": positive_features,
            "negative_impact_features": negative_features
        })

    print("\n=== Resultados finales del clustering (negocio) ===")
    print(json.dumps(resultados, indent=4))
    return resultados


def generate_cluster_analysis_with_gemini(cluster_report):
    """
    Llama a Gemini y genera un informe ejecutivo en JSON,
    siguiendo exactamente la estructura solicitada.
    Usa response_schema para forzar que Gemini devuelva JSON estructurado.
    """
    import json as json_lib

    prompt = f"""
        Eres un analista experto en negocio B2B y ventas industriales.
        Recibirás un análisis de clusters generado por un modelo de ML.

        Tu tarea:
        - Interpretar cada cluster
        - Crear un nombre semántico para cada uno
        - Generar una descripción ejecutiva
        - Generar insights de negocio accionables

        Aquí tienes los datos del clustering:

        {json_lib.dumps(cluster_report, indent=2)}

        IMPORTANTE:
        - NO inventes variables nuevas.
        - Usa las descripciones del clustering para construir el texto.
        - El estilo debe ser profesional, claro y orientado a negocio.
        - Para cada cluster, crea un nombre descriptivo basado en sus características.
        """

    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY no está configurada en el archivo .env")

    # Configurar Gemini
    genai.configure(api_key=api_key)

    # Lista de modelos a probar, en orden de preferencia
    # Modelos que soportan JSON structured output
    models_with_json_support = [
        'gemini-2.0-flash-exp',      # Experimental con mejor soporte JSON
        'gemini-2.5-flash',          # Flash 2.5 con soporte JSON
        'gemini-2.0-flash',          # Flash 2.0 con soporte JSON
        'gemini-flash-latest',       # Última versión Flash
    ]

    # Modelos de fallback sin JSON estructurado
    fallback_models = [
        'gemini-2.0-flash-lite',
        'gemini-2.5-flash-lite',
        'gemini-flash-lite-latest',
    ]

    last_error = None

    # Primero intentar con modelos que soportan JSON estructurado
    for model_name in models_with_json_support:
        try:
            print(f"Intentando con modelo: {model_name} (con JSON estructurado)...")
            model = genai.GenerativeModel(
                model_name,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json"
                )
            )

            response = model.generate_content(prompt)

            if not response:
                raise ValueError(f"La respuesta de {model_name} está vacía")

            if not response.text:
                raise ValueError(f"response.text está vacío para {model_name}")

            # Validar que sea JSON válido
            json_text = response.text.strip()
            json_lib.loads(json_text)  # Validar que sea JSON válido

            print(f"✓ Éxito con {model_name}")
            return json_text

        except Exception as e:
            print(f"✗ Error con {model_name}: {type(e).__name__}: {str(e)}")
            last_error = e
            continue

    # Si fallan todos los modelos con JSON, intentar sin schema estructurado
    print("\n⚠ Intentando con modelos de fallback (sin JSON estructurado)...")
    for model_name in fallback_models:
        try:
            print(f"Intentando con modelo: {model_name} (sin JSON estructurado)...")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)

            if response and response.text:
                json_text = response.text.strip()
                # Intentar extraer JSON con regex si hay texto alrededor
                import re
                json_match = re.search(r'\{.*\}', json_text, re.DOTALL)
                if json_match:
                    json_text = json_match.group(0)

                # Validar que sea JSON válido
                json_lib.loads(json_text)
                print(f"✓ Éxito con {model_name} (fallback)")
                return json_text

        except Exception as e:
            print(f"✗ Error con {model_name}: {type(e).__name__}: {str(e)}")
            last_error = e
            continue

    # Si todos los modelos fallaron, lanzar el último error
    error_msg = f"Todos los modelos de Gemini fallaron. Último error: {type(last_error).__name__}: {str(last_error)}"
    print(f"\n❌ {error_msg}")
    raise RuntimeError(error_msg) from last_error

# CLASIFICAR POR WIN_RATE
# ≥ 0.70 → Alto éxito
# 0.40–0.70 → Éxito medio
# < 0.40 → Éxito bajo / Riesgo

# Describir su rasgo principal con 2–3 features
# “clientes con alta interacción”
# “fuerte historial de producto A”
# “presencia de competidor X”
# “oportunidades mal nutridas”


# Nombre del segmento:
# [nivel de éxito] + [característica dominante]
# PE: Perfil con Alta probabilidad de éxito — fidelidad histórica elevada