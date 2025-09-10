import pandas as pd
import pyodbc

# --- Parte 1: Conexión y Extracción (Igual que la lección pasada) ---
server = 'localhost\\SQLEXPRESS'
database = 'toka_project_db'
driver = '{ODBC Driver 17 for SQL Server}'
connection_string = f'DRIVER={driver};SERVER={server};DATABASE={database};Trusted_Connection=yes;'

try:
    cnxn = pyodbc.connect(connection_string)
    df_interno = pd.read_sql_query("SELECT * FROM RegistroInterno;", cnxn)
    df_externo = pd.read_sql_query("SELECT * FROM ConfirmacionExterna;", cnxn)
    cnxn.close()
    print("¡Datos extraídos correctamente!\n")

    # --- Parte 2: Manipulación de Datos (Lo nuevo de hoy) ---

    # RETO 1: Seleccionar y filtrar
    # Queremos ver solo los retiros (montos negativos) de nuestro registro interno.
    print("--- Retiros del Registro Interno ---")
    
    # Primero, seleccionamos solo las columnas que nos interesan para este análisis
    retiros_df = df_interno[['id_transaccion', 'id_cuenta', 'monto']]
    
    # Ahora, aplicamos el filtro para quedarnos solo con las filas donde el monto es menor a 0
    retiros_df = retiros_df[retiros_df['monto'] < 0]
    
    print(retiros_df)
    
    # RETO 2: Crear una nueva columna
    # Para comparar transacciones, es más fácil trabajar con valores absolutos.
    # Vamos a crear una columna 'monto_abs' en ambos DataFrames.
    print("\n--- DataFrames con la nueva columna 'monto_abs' ---")
    
    # El método .abs() de Pandas calcula el valor absoluto de una columna numérica
    df_interno['monto_abs'] = df_interno['monto'].abs()
    df_externo['monto_abs'] = df_externo['monto_confirmado'].abs()
    
    # Verificamos el resultado mostrando las primeras filas de df_interno
    print("DataFrame Interno actualizado:")
    print(df_interno.head())
    
    print("\nDataFrame Externo actualizado:")
    print(df_externo.head())


except Exception as e:
    print(f"Ocurrió un error: {e}")