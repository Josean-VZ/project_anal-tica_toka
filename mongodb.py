# 1. Importaciones de librerías
import pandas as pd
import pyodbc
from pymongo import MongoClient
import os
from dotenv import load_dotenv

# 2. Cargar las variables de entorno (del archivo .env)
load_dotenv()

# --- INICIO DEL PROCESO ---
print("Iniciando proceso de conciliación...")

try:
    # 3. Extracción de datos desde SQL Server
    print("Conectando a SQL Server para extraer datos...")
    server_sql = 'localhost\\SQLEXPRESS'
    database_sql = 'toka_project_db'
    driver_sql = '{ODBC Driver 17 for SQL Server}'
    connection_string_sql = f'DRIVER={driver_sql};SERVER={server_sql};DATABASE={database_sql};Trusted_Connection=yes;'
    
    cnxn_sql = pyodbc.connect(connection_string_sql)
    df_interno = pd.read_sql_query("SELECT * FROM RegistroInterno;", cnxn_sql)
    df_externo = pd.read_sql_query("SELECT * FROM ConfirmacionExterna;", cnxn_sql)
    cnxn_sql.close()
    print("Datos extraídos de SQL Server con éxito.")

    # 4. Lógica de Conciliación con Pandas
    print("Realizando conciliación con Pandas...")
    # Renombramos columnas para que el 'merge' sea más sencillo
    df_externo.rename(columns={'id_cuenta_externa': 'id_cuenta', 'monto_confirmado': 'monto'}, inplace=True)
    
    # Realizamos el 'outer join' para encontrar todas las coincidencias y diferencias
    df_conciliado = pd.merge(df_interno, df_externo, on=['id_cuenta', 'monto'], how='outer', indicator=True)
    
    # Filtramos para quedarnos solo con los problemas (los que no están en 'both')
    df_problemas = df_conciliado[df_conciliado['_merge'] != 'both'].copy()
    print(f"Se encontraron {len(df_problemas)} problemas de conciliación.")

    # 5. Carga de Alertas a MongoDB
    if not df_problemas.empty:
        # Leemos la cadena de conexión de nuestro archivo .env
        connection_string_mongo = os.getenv("MONGO_URI")

        if not connection_string_mongo:
            raise Exception("No se encontró la variable de entorno MONGO_URI. Asegúrate de que tu archivo .env está configurado.")

        print("Conectando a MongoDB Atlas...")
        client_mongo = MongoClient(connection_string_mongo)
        db = client_mongo['toka_project_db_mongo']
        collection = db['alertas_conciliacion']
        
        # Preparamos el DataFrame para ser compatible con MongoDB
        df_problemas['_merge'] = df_problemas['_merge'].astype(str)
        df_problemas = df_problemas.astype(object).where(pd.notnull(df_problemas), None)
        datos_para_mongo = df_problemas.to_dict('records')
        
        # Insertamos los datos, borrando los anteriores para no duplicar
        print(f"Insertando {len(datos_para_mongo)} alertas en MongoDB...")
        collection.delete_many({})
        collection.insert_many(datos_para_mongo)
        
        # Verificación final
        print("\n--- Verificación: Alertas guardadas en MongoDB ---")
        for alerta in collection.find():
            print(alerta)
        
        client_mongo.close()
    else:
        print("No se encontraron problemas de conciliación para cargar.")

    print("\nProceso de conciliación finalizado con éxito.")

except Exception as e:
    print(f"\nOcurrió un error durante el proceso: {e}")