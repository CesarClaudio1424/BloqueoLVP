import streamlit as st
import requests
import json
import pandas as pd # <-- Importamos la librería Pandas

# --- FUNCIÓN PARA CARGAR LOS DATOS ---
# Usamos el decorador @st.cache_data para que Streamlit lea el archivo CSV solo una vez
# y lo mantenga en memoria. Esto hace que la app sea mucho más rápida.
@st.cache_data
def cargar_cuentas():
    try:
        # Lee el archivo CSV y lo convierte en un DataFrame de Pandas
        df = pd.read_csv("cuentas.csv")
        # Convierte las columnas 'nombre' e 'id' en un diccionario
        # y se asegura de que el ID se trate como texto para evitar problemas.
        cuentas_dict = pd.Series(df.id.astype(str).values, index=df.nombre).to_dict()
        return cuentas_dict
    except FileNotFoundError:
        # Si no encuentra el archivo, devuelve un diccionario vacío y mostrará un error.
        return None

# Cargamos las cuentas al iniciar el script
CUENTAS = cargar_cuentas()

# --- CONFIGURACIÓN SEGURA ---
try:
    AUTH_TOKEN = st.secrets.api_config.auth_token
except (AttributeError, KeyError):
    st.error("Error: No se encontró el 'auth_token' en el archivo .streamlit/secrets.toml.")
    st.stop()

# --- INTERFAZ DE LA APLICACIÓN ---
st.set_page_config(page_title="Ejecutor de API", layout="centered")
st.title('🚀 Ejecutor de Peticiones a SimpliRoute')

# Verificamos si las cuentas se cargaron correctamente
if CUENTAS is None:
    st.error("Error crítico: No se encontró el archivo `cuentas.csv`. Por favor, créalo y súbelo a tu repositorio.")
    st.stop() # Detiene la app si el archivo no existe

st.write("Selecciona la cuenta, el valor a configurar y presiona el botón para enviar los cambios.")
st.markdown("---")

# --- SELECTORES ---
cuenta_seleccionada_nombre = st.selectbox(
    'Selecciona la cuenta a configurar:',
    list(CUENTAS.keys()) # El menú se llena con los nombres del archivo CSV
)

valor_unico = st.radio(
    'Selecciona el valor a enviar para ambas peticiones:',
    ('True', 'False'),
    horizontal=True
)
st.markdown("---")

# --- BOTÓN Y LÓGICA DE EJECUCIÓN ---
if st.button(f"Actualizar configuraciones para {cuenta_seleccionada_nombre}"):
    ACCOUNT_ID = CUENTAS[cuenta_seleccionada_nombre]
    API_URL = f"https://api.simpliroute.com/v1/accounts/{ACCOUNT_ID}/configs/"
    HEADERS = {
        'Authorization': f'Token {AUTH_TOKEN}',
        'Content-Type': 'application/json'
    }
    # ... (El resto del código de peticiones se mantiene exactamente igual)
    payload_1 = {
        "key": "disable_edit_for_active_and_finished_routes",
        "value": valor_unico
    }
    payload_2 = {
        "key": "enable_safety_mode",
        "value": valor_unico
    }

    st.info(f"Iniciando proceso para '{cuenta_seleccionada_nombre}' (ID: {ACCOUNT_ID})...")

    st.subheader("1. Deshabilitar edición de rutas activas y finalizadas")
    with st.spinner('Enviando primera petición...'):
        try:
            response1 = requests.post(API_URL, headers=HEADERS, data=json.dumps(payload_1))
            if 200 <= response1.status_code < 300:
                st.success(f"✅ Petición 1 completada con éxito.")
            else:
                st.error(f"❌ Error en la Petición 1 (Código: {response1.status_code})")
                st.json(response1.json())
        except requests.exceptions.RequestException as e:
            st.error(f"🚨 Error de conexión en la Petición 1: {e}")

    st.markdown("---")
    st.subheader("2. Habilitar modo de seguridad")
    with st.spinner('Enviando segunda petición...'):
        try:
            response2 = requests.post(API_URL, headers=HEADERS, data=json.dumps(payload_2))
            if 200 <= response2.status_code < 300:
                st.success(f"✅ Petición 2 completada con éxito.")
            else:
                st.error(f"❌ Error en la Petición 2 (Código: {response2.status_code})")
                st.json(response2.json())
        except requests.exceptions.RequestException as e:
            st.error(f"🚨 Error de conexión en la Petición 2: {e}")

    st.success("🎉 ¡Proceso finalizado!")