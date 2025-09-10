import pandas as pd
import pyodbc
import numpy as np # Numpy es una librería para cálculos numéricos, útil para manejar std dev = 0

# --- Parte 1: Extracción de datos (como ya sabes hacerlo) ---
server_sql = 'localhost\\SQLEXPRESS'
database_sql = 'toka_project_db'
driver_sql = '{ODBC Driver 17 for SQL Server}'
connection_string_sql = f'DRIVER={driver_sql};SERVER={server_sql};DATABASE={database_sql};Trusted_Connection=yes;'

try:
    cnxn_sql = pyodbc.connect(connection_string_sql)
    df_interno = pd.read_sql_query("SELECT * FROM RegistroInterno;", cnxn_sql)
    cnxn_sql.close()
    print("Datos internos extraídos con éxito.")

    # --- Parte 2: Detección de Anomalías (Lo nuevo de hoy) ---
    print("\nIniciando motor de reglas de negocio para detectar anomalías...")

    # 1. Calcular estadísticas por usuario para la regla estadística
    # Agrupamos por 'id_cuenta' y calculamos la media y desviación estándar de sus montos
    stats_por_cuenta = df_interno.groupby('id_cuenta')['monto'].agg(['mean', 'std']).reset_index()
    
    # Rellenamos la desviación estándar con 0 si es nula (para cuentas con una sola transacción)
    stats_por_cuenta.fillna(0, inplace=True)
    
    # Unimos estas estadísticas de vuelta a nuestro DataFrame principal
    df_interno = pd.merge(df_interno, stats_por_cuenta, on='id_cuenta', how='left')

    # 2. Definir una función que contenga nuestras reglas de negocio
    def detectar_anomalias(row):
        # Regla 1: Umbral Fijo (transacciones mayores a 2000)
        if row['monto'] > 2000:
            return 'MONTO ELEVADO'
        
        # Regla 2: Estadística (si la std es > 0 y el monto supera la media por 2 desviaciones estándar)
        # Esto detecta montos que son inusuales PARA ESE USUARIO en específico.
        # El umbral de 2x std es un valor común, pero puede ajustarse.
        if row['std'] > 0 and row['monto'] > (row['mean'] + 2 * row['std']):
            return 'MONTO ATIPICO PARA EL USUARIO'
            
        # Si no se cumple ninguna regla, la transacción es normal
        return 'NORMAL'

    # 3. Aplicar la función a cada fila del DataFrame para crear la nueva columna 'alerta'
    # 'axis=1' le dice a Pandas que aplique la función a cada fila, no a cada columna.
    df_interno['alerta'] = df_interno.apply(detectar_anomalias, axis=1)

    # 4. Mostrar los resultados
    print("\n--- Vista previa del DataFrame con la columna de alertas ---")
    print(df_interno[['id_transaccion', 'id_cuenta', 'monto', 'mean', 'std', 'alerta']])
    
    # 5. Crear un reporte final solo con las transacciones que generaron una alerta
    df_alertas = df_interno[df_interno['alerta'] != 'NORMAL']
    
    print("\n--- REPORTE FINAL DE ALERTAS DETECTADAS ---")
    if not df_alertas.empty:
        print(df_alertas[['id_transaccion', 'id_cuenta', 'monto', 'alerta']])
    else:
        print("No se detectaron anomalías según las reglas establecidas.")

except Exception as e:
    print(f"\nOcurrió un error durante el proceso: {e}")