# 1. Importar las librerias que vamos a usar
import pandas as pd
import pyodbc

# 2. Definir los detalles de la conexion a la base de datos
#    Este es el paso más importante. Asegurate de que coincida con tu configuracion
server = 'localhos\\SQLEXPRESS' # El mismo que se uso en Azure Data Studio
db = 'toka_project_db'
driver = '{ODBC Driver 17 for SQL Server}' # Usualmente se instala con SQL SERVER

# Creamos la "cadena de conxion" que usa pyodbc para saber a donde conectarse
# Trusted_Cennection=yes significa que usará tu autenticación de Windows
connection_string = f'DRIVER={driver};SERVER={server};DATABASE={db};Trusted_Conecction=yes;'

# 3. Escribir las consultas de SQL que queremos ejecutar
query_interno = "SELECT * FROM RegistroInterno;"
query_externo = "SELECT * FROM ConfirmacionExterna;"

print("Conecting a database...")

# 4. Usar bloque 'try...except' es un bes practice para manejar errores de conexion
try:
    # Nos conectamos a la base de datos
    cnxn = pyodbc.connect(connection_string)

    # 5. Usamos la funcion read_sql_query de Pandas para ejecutar la consulta y cargar los datos
    #    Esta función hace todo el trabajo pesado por nosotros
    print("Extrayendo datos del Registro Interno...")
    df_interno = pd.read_sql_query(query_interno, cnxn)

    print("Extrayendo datos de la Confirmacion Externa...")
    df_externo = pd.read_sql_query(query_externo, cnxn)

    # Cerramos la conexion, es importante liberar los recursos
    cnxn.close()

    print("\n¡Extraccion completada con éxito!")

    # 6. Inpeccionar los DataFrames para verificar que los datos se cargaron 
    print("\n-- Primeros 5 registros del DataFrame Interno ---")
    print(df_interno.head()) # .head() muestra las primeras 5 filas

    print("\n--- Información del DataFrame Externo ---") 
    df_externo.info() #.info() da un resumen de las columnas y tipos de datos

except Exception as e:
    print("Error al conectar o extraer datos: {e}")