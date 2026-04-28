import streamlit as st
import folium
from streamlit_folium import st_folium
import time

# --- 1. CONFIGURACIÓN ESTRUCTURAL ---
st.set_page_config(
    page_title="Turismap Girardot v13 - Pro", 
    page_icon="☀️", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. GESTIÓN DE SESIÓN PARA BIENVENIDA ---
if 'acceso_concedido' not in st.session_state:
    st.session_state.acceso_concedido = False

def entrar_a_la_app():
    st.session_state.acceso_concedido = True

# --- 3. CSS MAESTRO: ANIMACIONES, COLORES Y LEGIBILIDAD ---
st.markdown("""
    <style>
    /* Fondo y tipografía base */
    .stApp { background-color: #FDF5E6; }
    
    /* Animaciones de entrada */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Pantalla de Bienvenida */
    .welcome-screen {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 80vh;
        animation: fadeInUp 1.5s ease-out;
        text-align: center;
    }
    .welcome-title { 
        font-size: 80px; 
        font-weight: 900; 
        color: #D35400; 
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        margin-bottom: 5px;
    }
    .welcome-subtitle { font-size: 28px; color: #2C3E50; margin-bottom: 40px; }

    /* Tarjetas de Información (Grandes y Legibles) */
    .place-card {
        background-color: #FFFFFF;
        padding: 35px;
        border-radius: 20px;
        border-left: 15px solid #D35400;
        margin-bottom: 30px;
        box-shadow: 0 12px 35px rgba(0,0,0,0.15);
        animation: fadeInUp 0.8s ease-out;
    }
    .place-card h2 { 
        color: #000000 !important; 
        font-size: 32px; 
        font-weight: 800; 
        margin-top: 0;
    }
    .place-card p { 
        color: #000000 !important; 
        font-size: 18px; 
        line-height: 1.6;
        font-weight: 500;
    }
    
    /* BLOQUE DE DATOS: TEXTO NEGRO SÓLIDO (CORRECCIÓN CRÍTICA) */
    .data-container {
        display: flex;
        gap: 20px;
        margin-top: 20px;
        background: #F9F9F9;
        padding: 15px;
        border-radius: 12px;
        border: 2px solid #000000;
    }
    .data-block { 
        flex: 1; 
        color: #000000 !important; 
        font-size: 17px !important; 
        font-weight: 900 !important; /* Grosor máximo */
    }
    .data-block b { color: #D35400; text-transform: uppercase; }

    .badge {
        background-color: #1A5276;
        color: white;
        padding: 6px 16px;
        border-radius: 25px;
        font-size: 14px;
        font-weight: bold;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 12px;
    }
    </style>
""", unsafe_allow_html=True)

# --- 4. BASE DE DATOS MASIVA (PUNTOS RECUPERADOS Y CORREGIDOS) ---
db_lugares = [
    # SECTOR SUR/CENTRO (Según marcas en imagen)
    {"nombre": "Catedral de San Miguel Arcángel", "cat": "Turismo", "lat": 4.3005, "lon": -74.8075, "icon": "church", "color": "blue",
     "serv": "Principal centro religioso de la región, misas diarias, bodas, eventos solemnes y turismo de fe.", "hr": "6:00 AM - 7:30 PM", "ubi": "Carrera 11 con Calle 18"},
    {"nombre": "Parque Simón Bolívar", "cat": "Turismo", "lat": 4.3003, "lon": -74.8070, "icon": "tree", "color": "green",
     "serv": "Plaza principal de la ciudad, rodeada de historia, wifi público, zona de encuentros y comercio tradicional.", "hr": "Abierto 24h", "ubi": "Carrera 10-11 Calle 18"},
    {"nombre": "Plaza de Mercado Rother", "cat": "Turismo", "lat": 4.3008, "lon": -74.8065, "icon": "university", "color": "blue",
     "serv": "Arquitectura de vanguardia, gastronomía típica del Tolima y Cundinamarca, venta de víveres frescos.", "hr": "4:00 AM - 4:00 PM", "ubi": "Carrera 10 Calle 18"},
    {"nombre": "Museo de Arte Moderno", "cat": "Turismo", "lat": 4.3025, "lon": -74.8042, "icon": "paint-brush", "color": "blue",
     "serv": "Exposiciones de artistas locales y nacionales, talleres artísticos y eventos literarios.", "hr": "9:00 AM - 5:00 PM", "ubi": "Carrera 11 # 9-45"},
    {"nombre": "Embarcadero Turístico", "cat": "Turismo", "lat": 4.2982, "lon": -74.8118, "icon": "ship", "color": "blue",
     "serv": "Paseos en lancha por el Río Magdalena, mirador fluvial y restaurantes de pescado de río.", "hr": "8:00 AM - 6:00 PM", "ubi": "Ribera del Río Magdalena"},

    # SECTOR NORTE Y COMERCIO (Grandes Superficies)
    {"nombre": "Centro Comercial Unicentro", "cat": "Comercio", "lat": 4.3071, "lon": -74.8031, "icon": "shopping-bag", "color": "orange",
     "serv": "Cines Cinemark, bancos, locales de ropa de marca, plazoleta de comidas y aire acondicionado.", "hr": "10:00 AM - 9:00 PM", "ubi": "Carrera 12 # 15-22"},
    {"nombre": "Supermercado Jumbo", "cat": "Comercio", "lat": 4.3082, "lon": -74.8025, "icon": "shopping-cart", "color": "orange",
     "serv": "Importantes ofertas en tecnología, electrodomésticos, hogar y gran variedad de víveres nacionales.", "hr": "8:00 AM - 9:00 PM", "ubi": "Diagonal a Unicentro"},
    {"nombre": "Almacén Éxito Girardot", "cat": "Comercio", "lat": 4.3026, "lon": -74.8052, "icon": "shopping-cart", "color": "orange",
     "serv": "Punto central de compras, servicios financieros, telefonía y ropa de marca propia.", "hr": "8:00 AM - 8:30 PM", "ubi": "Carrera 10 # 12-51"},
    {"nombre": "Kompremas", "cat": "Comercio", "lat": 4.3051, "lon": -74.8078, "icon": "shopping-cart", "color": "orange",
     "serv": "Distribuidora mayorista de productos de aseo, canasta familiar y graneros.", "hr": "7:00 AM - 8:00 PM", "ubi": "Carrera 10 con Calle 14"},
    {"nombre": "Supermarket Key", "cat": "Comercio", "lat": 4.3041, "lon": -74.8015, "icon": "shopping-cart", "color": "orange",
     "serv": "Especialistas en licores, carnes frías de alta calidad y productos importados.", "hr": "7:00 AM - 9:00 PM", "ubi": "Calle 12 Carrera 14"},

    # SALUD Y EMERGENCIAS
    {"nombre": "Clínica La Júnical", "cat": "Salud", "lat": 4.3145, "lon": -74.8065, "icon": "plus-square", "color": "red",
     "serv": "Centro de alta complejidad, urgencias 24h, cuidados intensivos y cirugía especializada.", "hr": "24 Horas", "ubi": "Calle 20 # 10-52"},
    {"nombre": "Clínica Colsubsidio", "cat": "Salud", "lat": 4.3048, "lon": -74.8072, "icon": "hospital-o", "color": "red",
     "serv": "Atención primaria, laboratorio, farmacia y medicina externa para afiliados y particulares.", "hr": "6:00 AM - 8:00 PM", "ubi": "Carrera 10 # 14-22"},

    # LOGÍSTICA
    {"nombre": "Terminal de Transportes", "cat": "Logística", "lat": 4.3068, "lon": -74.8082, "icon": "bus", "color": "black",
     "serv": "Salida de buses intermunicipales a Bogotá, Neiva e Ibagué. Taxis urbanos seguros.", "hr": "24 Horas", "ubi": "Calle 15 con Carrera 10"}
]

# --- 5. LÓGICA DE NAVEGACIÓN (BIENVENIDA -> APP) ---
if not st.session_state.acceso_concedido:
    st.markdown("""
        <div class="welcome-screen">
            <h1 class="welcome-title">Bienvenido a Turismap</h1>
            <p class="welcome-subtitle">La guía definitiva de Girardot: Turismo, Salud y Comercio</p>
        </div>
    """, unsafe_allow_html=True)
    
    col_l, col_c, col_r = st.columns([2, 1, 2])
    with col_c:
        st.button("CLICK PARA EMPEZAR", on_click=entrar_a_la_app, use_container_width=True)

else:
    # --- INTERFAZ PRINCIPAL ---
    st.sidebar.title("📍 Panel de Control")
    st.sidebar.markdown("---")
    
    search_query = st.sidebar.text_input("🔍 ¿Qué buscas?", placeholder="Catedral, Salud, Jumbo...")
    
    categorias_unicas = sorted(list(set([l['cat'] for l in db_lugares])))
    filtro_cat = st.sidebar.multiselect("Filtrar por tipo:", categorias_unicas, default=categorias_unicas)

    # Filtrado dinámico
    datos_filtrados = [
        l for l in db_lugares 
        if (l['cat'] in filtro_cat) and 
        (search_query.lower() in l['nombre'].lower() or search_query.lower() in l['serv'].lower())
    ]

    st.title("🏙️ Directorio y Mapa Maestro de Girardot")
    st.write(f"Mostrando **{len(datos_filtrados)}** puntos clave en el mapa.")

    # Generación del Mapa
    m = folium.Map(location=[4.3040, -74.8040], zoom_start=15, control_scale=True)
    
    for l in datos_filtrados:
        # Popups con estilo
        popup_content = f"""
        <div style="font-family: Arial; width: 220px;">
            <h4 style="margin:0; color:#D35400;">{l['nombre']}</h4>
            <p style="font-size:12px;">{l['serv']}</p>
            <p style="font-size:11px;"><b>Horario:</b> {l['hr']}</p>
        </div>
        """
        folium.Marker(
            location=[l['lat'], l['lon']],
            popup=folium.Popup(popup_content, max_width=300),
            tooltip=l.get('nombre'),
            icon=folium.Icon(color=l['color'], icon=l['icon'], prefix='fa')
        ).add_to(m)

    st_folium(m, width="100%", height=600)

    # --- 6. FICHAS TÉCNICAS (CON MÁXIMA LEGIBILIDAD) ---
    st.markdown("---")
    st.header("📋 Fichas de Información Detallada")

    if not datos_filtrados:
        st.warning("No se encontraron resultados. Ajusta los filtros.")
    else:
        # Grid de 2 columnas para aprovechar el espacio y dar tamaño a los puntos importantes
        for i in range(0, len(datos_filtrados), 2):
            c1, c2 = st.columns(2)
            
            # Ficha 1
            with c1:
                item = datos_filtrados[i]
                st.markdown(f"""
                <div class="place-card">
                    <div class="badge">{item['cat']}</div>
                    <h2>{item['nombre']}</h2>
                    <p>{item['serv']}</p>
                    <div class="data-container">
                        <div class="data-block"><b>HORARIO:</b><br>{item['hr']}</div>
                        <div class="data-block"><b>UBICACIÓN:</b><br>{item['ubi']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Ficha 2
            if i + 1 < len(datos_filtrados):
                with c2:
                    item = datos_filtrados[i+1]
                    st.markdown(f"""
                    <div class="place-card">
                        <div class="badge">{item['cat']}</div>
                        <h2>{item['nombre']}</h2>
                        <p>{item['serv']}</p>
                        <div class="data-container">
                            <div class="data-block"><b>HORARIO:</b><br>{item['hr']}</div>
                            <div class="data-block"><b>UBICACIÓN:</b><br>{item['ubi']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    if st.sidebar.button("Cerrar Sesión / Volver al Inicio"):
        st.session_state.acceso_concedido = False
        st.rerun()