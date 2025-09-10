import pandas as pd
import pyodbc

# --- Parte 1: Conexión y Extracción ---
server = 'localhost\\SQLEXPRESS'
db = 'toka_project_db'
driver = '{ODBC Driver 17 for SQL Server}'
connection_string = f'DRIVER={driver};SERVER={server};DATABASE={db};Trusted_Connection=yes;'

try:
    cnxn = pyodbc.connect(connection_string)
    df_interno = pd.read_sql_query("SELECT * FROM RegistroInterno;", cnxn)
    df_externo = pd.read_sql_query("SELECT * FROM ConfirmacionExterna;", cnxn)
    cnxn.close()
    print("¡Datos extraídos correctamente")

    # --- Parte 2: Conciliacion precisa, necesitamos una clave única que identifique una transaccion.
    # En nuestro caso, es la combinación de la cuenta y el monto
    # Primero, renombramos columnas en df_externo para que coincidan df_interno y la union sea más facil.
    df_externo.rename(columns={'id_cuenta_externa': 'id_cuenta', 'monto_confirmado': 'monto'}, inplace=True)

    print("--- Realizando la conciliacion completa (OUTER JOIN)")

    # Usamos 'outer' para no perder ninguna transaccion de nungun lado.
    # Unimos usando las columnas 'id_cuenta' y 'monto'.
    # indicator=True nos dira de donde viene cada fila
    df_conciliado = pd.merge(
        df_interno,
        df_externo,
        on=['id_cuenta', 'monto'],
        how='outer',
        indicator=True
    )

    # Mostramos el DataFrame completo para ver como se unen los datos
    # NaN (Not a Number) es el equivalente de Pandas para NULL de SQL.
    print(df_conciliado)

    # --- Parte 3: Filtrar para encontrar los problemas ---
    print("\n--- Reporte de problemas de conciliación ---")

    # Usamos un filtro booleano para quedarnos solo con las filas que no son 'both'
    # Estas son las transacciones que solo existen en un lado (los problemas).
    df_problemas = df_conciliado[df_conciliado['_merge'] != 'both']

    print(df_problemas)

except Exception as e:
    print(f"Ocurrio un error: {e}")