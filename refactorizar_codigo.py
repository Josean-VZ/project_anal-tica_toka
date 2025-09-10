import pandas as pd
import pyodbc

# --- Definición de Funciones ---

def extraer_datos_sql(connection_string, query):
    """Se conecta a SQL Server, ejecuta una consulta y devuelve un DataFrame."""
    print(f"Ejecutando consulta: {query[:30]}...")
    try:
        cnxn = pyodbc.connect(connection_string)
        df = pd.read_sql_query(query, cnxn)
        cnxn.close()
        return df
    except Exception as e:
        print(f"Error al extraer datos: {e}")
        return None

def aplicar_reglas_anomalias(df):
    """
    Toma un DataFrame de transacciones y devuelve solo las que son anómalas.
    """
    print("Aplicando reglas de negocio para detectar anomalías...")
    if df is None or df.empty:
        return pd.DataFrame() # Devuelve un DataFrame vacío si no hay datos

    # 1. Calcular estadísticas por cuenta
    stats_por_cuenta = df.groupby('id_cuenta')['monto'].agg(['mean', 'std']).reset_index()
    stats_por_cuenta.fillna(0, inplace=True)
    df = pd.merge(df, stats_por_cuenta, on='id_cuenta', how='left')

    # 2. Función interna para las reglas
    def detectar_anomalias(row):
        if row['monto'] > 2000:
            return 'MONTO ELEVADO'
        if row['std'] > 0 and row['monto'] > (row['mean'] + 2 * row['std']):
            return 'MONTO ATIPICO PARA EL USUARIO'
        return 'NORMAL'

    # 3. Aplicar reglas y filtrar
    df['alerta'] = df.apply(detectar_anomalias, axis=1)
    df_alertas = df[df['alerta'] != 'NORMAL'].copy()
    
    return df_alertas[['id_transaccion', 'id_cuenta', 'monto', 'alerta']]

# --- Ejecución Principal del Script ---

def main():
    """Función principal que orquesta todo el proceso."""
    print("--- Iniciando Proceso de Detección de Anomalías ---")
    
    # Configuración
    server_sql = 'localhost\\SQLEXPRESS'
    database_sql = 'toka_project_db'
    driver_sql = '{ODBC Driver 17 for SQL Server}'
    connection_string_sql = f'DRIVER={driver_sql};SERVER={server_sql};DATABASE={database_sql};Trusted_Connection=yes;'
    query_interno = "SELECT * FROM RegistroInterno;"
    
    # Flujo del proceso
    df_interno = extraer_datos_sql(connection_string_sql, query_interno)
    df_alertas_final = aplicar_reglas_anomalias(df_interno)
    
    print("\n--- REPORTE FINAL DE ALERTAS DETECTADAS ---")
    if not df_alertas_final.empty:
        print(df_alertas_final)
    else:
        print("No se detectaron anomalías.")
    
    print("\n--- Proceso Finalizado ---")


# Esta línea estándar en Python asegura que la función main() se ejecute
# solo cuando corres el script directamente.
if __name__ == "__main__":
    main()