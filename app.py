import streamlit as st
import pandas as pd
import time

# 1. CONFIGURACION DE PAGINA Y LOGO
LOGO_URL = "https://static.wixstatic.com/media/10d5e9_e711ee46f95047ce9c6adf04ec10ff94~mv2.png/v1/fill/w_175,h_102,al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/OLG_logo-01.png"

st.set_page_config(
    page_title="OLG Flujo Inteligente",
    page_icon=LOGO_URL,
    layout="wide"
)

# 2. ESTILOS DE ALTO CONTRASTE Y REGLAS VISUALES
st.markdown(f"""
<style>
    :root {{
        --olg-navy: #002B49;
        --olg-blue: #009CDE;
        --white: #FFFFFF;
        --status-green: #28A745;
    }}

    /* Degradado de fondo elegante */
    .stApp {{
        background: linear-gradient(135deg, #E2E8F0 0%, #FFFFFF 100%);
    }}

    /* Titulos Principales - Contraste Maximo */
    .main-title {{
        color: var(--olg-navy) !important;
        font-weight: 900;
        font-size: 3rem;
        margin-bottom: 0;
    }}
    .main-subtitle {{
        color: var(--olg-navy) !important;
        font-weight: 700;
        font-size: 1.2rem;
        margin-top: 0;
    }}

    /* Sidebar Navy */
    [data-testid="stSidebar"] {{
        background-color: var(--olg-navy);
    }}
    [data-testid="stSidebar"] * {{ color: var(--white) !important; }}

    /* Tarjetas de Metricas */
    .metric-card {{
        background: var(--white);
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        border-bottom: 5px solid var(--olg-blue);
    }}
    .metric-value {{ font-size: 24px; font-weight: 900; color: var(--olg-navy); }}
    .metric-label {{ font-size: 11px; font-weight: 700; color: #64748B; text-transform: uppercase; }}

    /* Kanban Phase Headers - Letras Blancas sobre Fondo Azul */
    .phase-title {{
        color: var(--white) !important;
        background-color: var(--olg-navy);
        font-size: 10px;
        font-weight: 800;
        text-align: center;
        padding: 8px;
        border-radius: 4px;
        margin-bottom: 10px;
        text-transform: uppercase;
        height: 45px;
        display: flex;
        align-items: center;
        justify-content: center;
    }}

    /* Tarjetas del Kanban */
    .shipment-card {{
        border-radius: 6px;
        padding: 15px;
        margin-bottom: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        cursor: pointer;
        border: 1px solid rgba(0,0,0,0.05);
    }}
    .card-id {{ font-weight: 900; color: var(--olg-navy); font-size: 14px; }}
    .card-client {{ color: #1E293B; font-size: 12px; font-weight: 700; }}

    /* Indicador de Conexion */
    .status-dot {{
        height: 10px;
        width: 10px;
        background-color: var(--status-green);
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
    }}
</style>
""", unsafe_allow_html=True)

# 3. CONFIGURACION DE ESTADOS
ETAPAS = [
    "A. Notificacion", "B. Cotizacion", "C. Origen", 
    "D. Flete Intl", "E. Destino", "F. Aduana", 
    "G. Entrega", "H. Cierre"
]

COLORES_ESTADO = {
    "A. Notificacion": "#F8FAFC", 
    "B. Cotizacion": "#E0F2FE",   
    "C. Origen": "#BAE6FD",       
    "D. Flete Intl": "#7DD3FC",   
    "E. Destino": "#38BDF8",      
    "F. Aduana": "#FEF08A",       
    "G. Entrega": "#BBF7D0"
}

if 'db' not in st.session_state:
    st.session_state.db = [
        {"id": "OLG-2001", "cliente": "Global Tech", "tipo": "Importacion", "fase": "A. Notificacion"},
        {"id": "OLG-2002", "cliente": "MexLogistics", "tipo": "Exportacion", "fase": "A. Notificacion"},
        {"id": "OLG-2003", "cliente": "Industrial Global", "tipo": "Importacion", "fase": "A. Notificacion"},
        {"id": "OLG-2004", "cliente": "Aceros Monterrey", "tipo": "Importacion", "fase": "A. Notificacion"},
        {"id": "OLG-2005", "cliente": "Pharma Core", "tipo": "Exportacion", "fase": "A. Notificacion"},
        {"id": "OLG-2006", "cliente": "Distribuidora MX", "tipo": "Importacion", "fase": "B. Cotizacion"},
        {"id": "OLG-2007", "cliente": "Textiles Sur", "tipo": "Exportacion", "fase": "B. Cotizacion"},
        {"id": "OLG-2008", "cliente": "AutoParts SA", "tipo": "Importacion", "fase": "B. Cotizacion"},
        {"id": "OLG-2009", "cliente": "ElectroWorld", "tipo": "Importacion", "fase": "B. Cotizacion"},
        {"id": "OLG-2010", "cliente": "Alimentos Verdes", "tipo": "Exportacion", "fase": "C. Origen"},
        {"id": "OLG-2011", "cliente": "Mineria Norte", "tipo": "Importacion", "fase": "C. Origen"},
        {"id": "OLG-2012", "cliente": "Moda Continental", "tipo": "Importacion", "fase": "C. Origen"},
        {"id": "OLG-2013", "cliente": "Quimicos Unidos", "tipo": "Exportacion", "fase": "D. Flete Intl"},
        {"id": "OLG-2014", "cliente": "Constructor MX", "tipo": "Importacion", "fase": "D. Flete Intl"},
        {"id": "OLG-2015", "cliente": "Energy Solutions", "tipo": "Importacion", "fase": "D. Flete Intl"},
        {"id": "OLG-2016", "cliente": "Bebidas Arca", "tipo": "Exportacion", "fase": "D. Flete Intl"},
        {"id": "OLG-2017", "cliente": "Papelera Bajio", "tipo": "Importacion", "fase": "E. Destino"},
        {"id": "OLG-2018", "cliente": "Cerveceria MX", "tipo": "Exportacion", "fase": "E. Destino"},
        {"id": "OLG-2019", "cliente": "Plastico Corp", "tipo": "Importacion", "fase": "E. Destino"},
        {"id": "OLG-2020", "cliente": "Innova Tech", "tipo": "Importacion", "fase": "E. Destino"},
        {"id": "OLG-2021", "cliente": "Logistica 3PL", "tipo": "Exportacion", "fase": "F. Aduana"},
        {"id": "OLG-2022", "cliente": "Import SA", "tipo": "Importacion", "fase": "F. Aduana"},
        {"id": "OLG-2023", "cliente": "Exportadores Asociados", "tipo": "Exportacion", "fase": "F. Aduana"},
        {"id": "OLG-2024", "cliente": "Refaccionaria Real", "tipo": "Importacion", "fase": "F. Aduana"},
        {"id": "OLG-2025", "cliente": "Maquiladora Delta", "tipo": "Importacion", "fase": "F. Aduana"},
        {"id": "OLG-2026", "cliente": "Transportes Pitic", "tipo": "Exportacion", "fase": "F. Aduana"},
        {"id": "OLG-2027", "cliente": "Ferreteria Leon", "tipo": "Importacion", "fase": "G. Entrega"},
        {"id": "OLG-2028", "cliente": "Lacteos San Juan", "tipo": "Exportacion", "fase": "G. Entrega"},
        {"id": "OLG-2029", "cliente": "Vidrio Plano", "tipo": "Importacion", "fase": "G. Entrega"},
        {"id": "OLG-2030", "cliente": "Cementos Cruz", "tipo": "Exportacion", "fase": "G. Entrega"},
        {"id": "OLG-2031", "cliente": "Azucarera Central", "tipo": "Importacion", "fase": "G. Entrega"},
        {"id": "OLG-2032", "cliente": "Hielo Polar", "tipo": "Exportacion", "fase": "G. Entrega"},
        {"id": "OLG-2033", "cliente": "Grano de Oro", "tipo": "Importacion", "fase": "G. Entrega"},
        {"id": "OLG-2034", "cliente": "Muebles Tradicion", "tipo": "Exportacion", "fase": "G. Entrega"},
        {"id": "OLG-2035", "cliente": "Calzado Elite", "tipo": "Importacion", "fase": "G. Entrega"}
    ]

# 4. FUNCIONES DE DIALOGO
@st.dialog("Confirmacion de Transaccion")
def mostrar_confirmacion_central(mensaje):
    st.write("---")
    st.success(mensaje)
    st.write("Operacion finalizada. Se ha notificado al cliente y al operador logistico.")
    if st.button("Aceptar", use_container_width=True):
        st.rerun()

@st.dialog("Agregar Nuevo Embarque")
def agregar_embarque():
    with st.form("nuevo_embarque"):
        nuevo_id = st.text_input("ID de Embarque", value=f"OLG-{time.strftime('%M%S')}")
        nuevo_cliente = st.text_input("Nombre del Cliente")
        nuevo_tipo = st.selectbox("Tipo de Operacion", ["Importacion", "Exportacion"])
        if st.form_submit_button("Registrar en Sistema"):
            st.session_state.db.append({
                "id": nuevo_id,
                "cliente": nuevo_cliente,
                "tipo": nuevo_tipo,
                "fase": "A. Notificacion"
            })
            st.rerun()

@st.dialog("Gestion de Expediente")
def gestionar_embarque(item):
    st.write(f"Expediente: {item['id']}")
    st.write(f"Cliente: {item['cliente']}")
    st.divider()
    
    st.write("Estatus de Documentacion")
    c_doc1, c_doc2 = st.columns(2)
    with c_doc1:
        st.checkbox("Instrucciones de Embarque", value=True)
        st.checkbox("Factura Comercial", value=item['fase'] >= "B. Cotizacion")
    with c_doc2:
        st.checkbox("Bill of Lading", value=item['fase'] >= "D. Flete Intl")
        st.checkbox("Pedimento de Aduana", value=item['fase'] >= "F. Aduana")
    
    st.divider()
    
    idx = ETAPAS.index(item['fase'])
    col_nav1, col_nav2 = st.columns(2)
    
    with col_nav1:
        if st.button("Regresar Estado", use_container_width=True, disabled=(idx == 0)):
            item['fase'] = ETAPAS[idx - 1]
            st.rerun()
            
    with col_nav2:
        if st.button("Avanzar Estado", use_container_width=True, type="primary"):
            if item['fase'] == "G. Entrega":
                st.session_state.db.remove(item)
                st.session_state.mostrar_confirmacion = True
                st.session_state.msj_confirmacion = "El proceso ha sido completado y archivado."
            else:
                item['fase'] = ETAPAS[idx + 1]
                st.session_state.mostrar_confirmacion = True
                st.session_state.msj_confirmacion = "El estado del embarque ha sido actualizado satisfactoriamente."
            st.rerun()

# 5. SIDEBAR
with st.sidebar:
    st.image(LOGO_URL, use_container_width=True)
    st.divider()
    st.write("Proyecto final Liderazgo Equipo 3")
    st.write("**Flor Mariana**")
    st.write("**Anell Mora**")
    st.write("**Clau Del Castillo**")
    st.write("**Geovanny Olivares**")
    st.divider()
    st.markdown('<div><span class="status-dot"></span>Estado de tablero: Conectado</div>', unsafe_allow_html=True)
    st.divider()
    if st.button("Agregar embarque nuevo", use_container_width=True, type="primary"):
        agregar_embarque()

if st.session_state.get('mostrar_confirmacion'):
    st.session_state.mostrar_confirmacion = False
    mostrar_confirmacion_central(st.session_state.msj_confirmacion)

# 6. CUERPO PRINCIPAL
st.markdown('<h1 class="main-title">OLG Flujo Inteligente</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">Control de Operaciones Logisticas e Inteligencia de Negocios</p>', unsafe_allow_html=True)

# Tarjetas de Metricas
m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f'<div class="metric-card"><div class="metric-label">Embarques Activos</div><div class="metric-value">{len(st.session_state.db)}</div></div>', unsafe_allow_html=True)
with m2:
    aduana_count = len([x for x in st.session_state.db if "Aduana" in x['fase']])
    st.markdown(f'<div class="metric-card"><div class="metric-label">Retencion en Aduana</div><div class="metric-value">{aduana_count}</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-card"><div class="metric-label">Lead Time Promedio</div><div class="metric-value">7.2 Dias</div></div>', unsafe_allow_html=True)
with m4:
    st.markdown(f'<div class="metric-card"><div class="metric-label">Cumplimiento</div><div class="metric-value">99.4%</div></div>', unsafe_allow_html=True)

st.divider()

# RENDERIZADO KANBAN
columnas_kanban = st.columns(len(ETAPAS))

for i, fase in enumerate(ETAPAS):
    with columnas_kanban[i]:
        st.markdown(f'<div class="phase-title">{fase}</div>', unsafe_allow_html=True)
        
        items_fase = [x for x in st.session_state.db if x['fase'] == fase]
        
        with st.container():
            if not items_fase:
                st.caption("Sin registros")
            else:
                for item in items_fase:
                    color_bg = COLORES_ESTADO.get(item['fase'], "#FFFFFF")
                    st.markdown(f"""
                    <div class="shipment-card" style="background-color: {color_bg};">
                        <div class="card-id">{item['id']}</div>
                        <div class="card-client">{item['cliente']}</div>
                        <div style="font-size:10px; color:#475569; font-weight:bold; margin-top:5px;">Operacion: {item['tipo']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("Abrir", key=f"btn_{item['id']}", use_container_width=True):
                        gestionar_embarque(item)

st.divider()
st.markdown("<center><small>2026 OLG Mexico | Dashboard Operativo | Desarrollo: Flor Mariana</small></center>", unsafe_allow_html=True)