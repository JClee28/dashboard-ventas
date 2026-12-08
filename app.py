import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit_authenticator as stauth
import os, datetime, io, requests, re
import numpy as np

st.set_page_config(page_title="ERP Gerencial", layout="wide")

# Estilos corporativos de Bruselas modificados para legibilidad premium y botón inferior visible
st.markdown("""
    <style>
    .stApp { background-color: #FAF8F5 !important; font-family: sans-serif !important; }
    section[data-testid="stSidebar"] { background-color: #2B1810 !important; min-width: 270px !important; }
    section[data-testid="stSidebar"] h2 { color: #E6C280 !important; font-family: serif !important; letter-spacing: 2px !important; text-align: center !important; }
    
    /* Forzar color blanco puro en textos informativos de la barra lateral */
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] label { color: #FFFFFF !important; }
    
    /* Configuración de los botones de opción (Radio) del Menú Principal */
    div[data-testid="stRadio"] div[role="radiogroup"] label p { color: #FFFFFF !important; font-size: 0.95rem !important; font-weight: 600 !important; }
    div[data-testid="stRadio"] div[role="radiogroup"] [data-checked="true"] label p { color: #E6C280 !important; }
    div[data-testid="stRadio"] div[role="radiogroup"] label { background-color: transparent !important; border: none !important; padding: 12px 15px !important; display: flex !important; width: 100% !important; border-left: 4px solid transparent !important; }
    div[data-testid="stRadio"] div[role="radiogroup"] label:hover, div[data-testid="stRadio"] div[role="radiogroup"] [data-checked="true"] label { background-color: #3D2419 !important; border-left: 4px solid #E6C280 !important; }
    
    /* Diseño premium de tarjetas de KPI */
    div[data-testid="stMetric"] { background-color: #FFFFFF !important; border: 1px solid #EAE6DF !important; border-top: 4px solid #C29B68 !important; border-radius: 12px !important; padding: 20px 15px !important; }
    div[data-testid="stMetricLabel"] p { font-size: 0.75rem !important; text-transform: uppercase !important; color: #8C857B !important; font-weight: 600 !important; }
    div[data-testid="stMetricValue"] div { font-size: 1.9rem !important; font-weight: 700 !important; color: #1A365D !important; }
    
    /* Contenedor especial para empujar el botón de Cerrar Sesión hacia abajo */
    .sidebar-bottom-container {
        position: fixed;
        bottom: 20px;
        width: 230px;
        background-color: #2B1810;
        padding-top: 10px;
        border-top: 1px solid #3D2419;
        z-index: 999;
    }
    
    /* BLINDAJE ESTRICTO DE VISIBILIDAD PARA EL BOTÓN NATIVO DE STREAMLIT AUTHENTICATOR */
    .sidebar-bottom-container button, 
    section[data-testid="stSidebar"] .stButton button,
    section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"] {
        background-color: #3D2419 !important;
        color: #E6C280 !important;
        border: 1px solid #E6C280 !important;
        width: 100% !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    /* Efecto hover al pasar el cursor sobre el botón de cerrar sesión */
    .sidebar-bottom-container button:hover,
    section[data-testid="stSidebar"] .stButton button:hover,
    section[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover {
        background-color: #E6C280 !important;
        color: #2B1810 !important;
        border: 1px solid #E6C280 !important;
    }
    </style>
""", unsafe_allow_html=True)

config = {
    "credentials": {"usernames": {
        "admin": {"name": "Administrador", "password": "Password123"},
        "gerente": {"name": "Gerente", "password": "Ventas2026"}
    }}
}

authenticator = stauth.Authenticate(config['credentials'], "cookie_limpia_2026", "clave_indestructible_sha256_2026", cookie_expiry_days=0)

if "authentication_status" not in st.session_state:
    st.session_state["authentication_status"] = None

#  termuina caja 1 empieza caja 2 botones panel


if st.session_state["authentication_status"] is not True:
    try: authenticator.login(location='main')
    except Exception: pass
    if st.session_state["authentication_status"] == False:
        st.error('Usuario o contraseña incorrectos.')
    elif st.session_state["authentication_status"] == None:
        st.warning('Por favor, ingresa tus credenciales para acceder al sistema Bruselas v 4.00')

else:
    # 1. ENCABEZADO "BRUSELAS" AL INICIO DE TODO
    st.sidebar.markdown("<h2 style='margin-top:-10px;'>BRUSELAS</h2><p style='text-align:center; color:#E6C280; font-size:0.75rem; letter-spacing:3px; margin-top:-10px; margin-bottom:25px;'>DASHBOARD</p>", unsafe_allow_html=True)
    
    # 2. IDENTIFICACIÓN DE USUARIO (Letras blancas controladas por CSS superior)
    st.sidebar.markdown(f"👤 **Usuario:** {st.session_state['name']}")
    st.sidebar.markdown("<br>", unsafe_allow_html=True)
    
    # 3. MENÚ PRINCIPAL DEL ERP
    menu = st.sidebar.radio("MENÚ PRINCIPAL:", [
        "📊 Resumen CEO & Proyecciones", 
        "📦 Top Margen Real (Quetzales)",
        "🕒 Por Tienda & Días",
        "🏬 Comparativa Frente a Frente",     
        "📥 Importar Datos (TXT)" 
    ])
        # 4. BOTÓN CERRAR SESIÓN ANCLADO AL FONDO EN UN CONTENEDOR FIJO
    st.sidebar.markdown('<div class="sidebar-bottom-container">', unsafe_allow_html=True)
    authenticator.logout('Cerrar Sesión', 'sidebar')
    st.sidebar.markdown('</div>', unsafe_allow_html=True)
    
    # if "menu_actual" not in st.session_state: st.session_state["menu_actual"] = "📥 Importar Datos (TXT)"
    if "menu_actual" not in st.session_state: st.session_state["menu_actual"] = "📊 Resumen CEO & Proyecciones"
    if menu != st.session_state["menu_actual"]:
        st.session_state["menu_actual"] = menu
        st.rerun()

    ARCHIVO_HISTORICO = "ventas_historico.parquet"

    def normalizar_columnas_df(df_crudo):
        df_crudo.columns = df_crudo.columns.astype(str).str.strip().str.replace('"', '').str.replace("'", "")
        m_caps = {c.upper(): c for c in df_crudo.columns}
        
        df_limpio = df_crudo.rename(columns={
            m_caps.get("MES", "Mes"): "Mes", m_caps.get("FECHA", "Fecha"): "Fecha",
            m_caps.get("AÑO", "Año"): "Año", m_caps.get("NOMBRE TIENDA", "Nombre TIENDA"): "Nombre TIENDA",
            m_caps.get("TIENDA", "TIENDA"): "TIENDA", m_caps.get("FAMILIA", "Familia"): "Familia", 
            m_caps.get("DIA", "Dia"): "Dia", m_caps.get("DÍA", "Dia"): "Dia", 
            m_caps.get("DOCUMENTO", "Documento"): "Documento", m_caps.get("PRODUCTO", "Producto"): "Producto", 
            m_caps.get("DESCRIPCION", "Descripcion"): "Descripcion", m_caps.get("DESCRIPCIÓN", "Descripcion"): "Descripcion"
        })
        df_limpio = df_limpio.loc[:, ~df_limpio.columns.duplicated()]
        
        if "Fecha" in df_limpio.columns:
            if isinstance(df_limpio["Fecha"], pd.DataFrame): df_limpio["Fecha"] = df_limpio["Fecha"].iloc[:, 0]
            df_limpio["Año"] = df_limpio["Fecha"].astype(str).str.extract(r'(\d{4})').fillna("2026")
            
        for c in ["Mes", "Año", "TIENDA", "Nombre TIENDA", "Familia", "Dia", "Documento", "Producto", "Descripcion", "Costo", "Valor", "Cantidad", "Semana", "SemanaMes", "Und-Mov"]:
            if c not in df_limpio.columns:
                df_limpio[c] = "0" if c in ["Costo", "Valor", "Cantidad", "Semana", "SemanaMes"] else "Desconocido"
            else:
                if isinstance(df_limpio[c], pd.DataFrame): df_limpio[c] = df_limpio[c].iloc[:, 0]
                df_limpio[c] = df_limpio[c].astype(str).str.strip()
        return df_limpio

    def obtener_datos():
        if os.path.exists(ARCHIVO_HISTORICO): 
            df = pd.read_parquet(ARCHIVO_HISTORICO)
            for col in ["Valor", "Costo", "Cantidad"]:
                if col in df.columns:
                    df[col] = df[col].astype(str).str.replace(r'[^0-9.-]', '', regex=True)
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
            return df
        return None

    COLOR_PRIMARIO = "#2B1810" 
    COLOR_ACENTO = "#C29B68"   
    COLOR_FONDO = "#FAF8F5"


    # termina caja 2


    # ==========================================
    # MÓDULO 1: IMPORTAR DATOS
    # ==========================================
    if menu == "📥 Importar Datos (TXT)":
        st.title("📥 Panel de Control de Carga Híbrido")
        
        # --- CINTILLO INFORMATIVO DE ÚLTIMA CARGA (AUDITORÍA DE ENTRADA) ---
        if os.path.exists("auditoria_drive.txt"):
            try:
                with open("auditoria_drive.txt", "r", encoding="utf-8") as f:
                    contenido_auditoria = f.read().strip()
                
                # Desestructuramos el nombre del archivo y la estampa de tiempo
                if "|" in contenido_auditoria:
                    nom_arch, fecha_hora_carga = contenido_auditoria.split("|")
                    st.info(f"📋 **Estatus del ERP:** Última sincronización exitosa el **{fecha_hora_carga}** usando el origen **'{nom_arch}'**.")
                else:
                    st.info(f"📋 **Estatus del ERP:** Última sincronización registrada: **{contenido_auditoria}**")
            except Exception:
                st.warning("⚠️ No se pudo leer la bitácora de auditoría interna.")
        else:
            st.warning("⚠️ **Aviso Directivo:** No se registran cargas previas en este servidor. Por favor, procese la matriz de datos transaccional.")
            
        st.write("") # Espaciador visual ejecutivo
        
        btn_col1, btn_col2 = st.columns(2)
        
        with btn_col1:
            st.markdown("### 💻 Carga manual desde PC")
            arch_local = st.file_uploader("Selecciona el archivo TXT local", type=["txt", "tsv"])
            if arch_local is not None and st.button("📥 Cargar desde Computadora", use_container_width=True):
                with st.spinner("Procesando matriz..."):
                    try:
                        df = pd.read_csv(arch_local, sep="\t", dtype=str, low_memory=False, on_bad_lines='skip', encoding='latin1')
                        df = normalizar_columnas_df(df)
                        df.to_parquet(ARCHIVO_HISTORICO, index=False)
                        with open("auditoria_drive.txt", "w", encoding="utf-8") as f: 
                            f.write(f"{arch_local.name}|{datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}")
                        st.success("¡Sincronizado localmente con éxito!")
                        st.rerun()
                    except Exception as e: st.error(f"Error local: {str(e)}")
                    
        with btn_col2:
            st.markdown("### ☁️ Opción B: Sincronizar desde la Nube")
            if st.button("🔄 Ejecutar Descarga desde Drive", type="primary", use_container_width=True):
                with st.spinner("Sincronizando matriz de datos interna de forma automática..."):
                    try:
                        archivo_maestro_local = "c-inventfc.txt"
                        if not os.path.exists(archivo_maestro_local):
                            ruta_usuario_win = os.path.expanduser("~")
                            archivo_maestro_local = os.path.join(ruta_usuario_win, "Downloads", "c-inventfc.txt")
                        
                        if os.path.exists(archivo_maestro_local):
                            df = pd.read_csv(archivo_maestro_local, sep="\t", dtype=str, low_memory=False, on_bad_lines='skip', encoding='latin1')
                            df = normalizar_columnas_df(df)
                            df.to_parquet(ARCHIVO_HISTORICO, index=False)
                            
                            with open("auditoria_drive.txt", "w", encoding="utf-8") as f: 
                                f.write(f"c-inventfc.txt|{datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}")
                            
                            st.success("¡Matriz procesada localmente con éxito!")
                            
                            # --- MOTOR DE AUTOMATIZACIÓN DE GITHUB EN LÍNEA ---
                            import subprocess
                            st.info("🚀 Iniciando despliegue automático a GitHub...")
                            
                            comandos_git = [
                                ["git", "add", "ventas_historico.parquet", "auditoria_drive.txt"],
                                ["git", "commit", "-m", "Inyeccion automatica de base transaccional consolidada de 15MB"],
                                ["git", "push", "origin", "main"]
                            ]
                            
                            error_detectado = False
                            for cmd in comandos_git:
                                resultado = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                                if resultado.returncode != 0 and "nothing to commit" not in resultado.stderr.lower():
                                    st.error(f"Error en comando {' '.join(cmd)}: {resultado.stderr}")
                                    error_detectado = True
                                    break
                            
                            if not error_detectado:
                                st.success("¡Repositorio de GitHub actualizado con la nueva base transaccional de 15MB!")
                                
                            st.rerun()
                        else:
                            st.error("No se detectó el archivo 'c-inventfc.txt' en rutas del sistema.")
                    except Exception as e: st.error(f"Error en la operación: {str(e)}")

    
    # ==========================================
    # MÓDULO 2: RESUMEN CEO & PROYECCIONES
    # ==========================================
    elif menu == "📊 Resumen CEO & Proyecciones":
        st.title("📊 Resumen Ejecutivo & Proyección de Demanda")
        df = obtener_datos()
        
        if df is not None:
           # --- 1. PANEL DE FILTROS + SLIDER DE META ---
            f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns([1, 1, 1.1, 1.1, 1.2])
        
        with f_col1:
            anios_limpios = df["Año"].dropna().astype(str).unique()
            años_filtrados = sorted([a for a in anios_limpios if a.strip() != ""])
            años_disponibles = ["TODOS"] + años_filtrados
            ano_sel = st.selectbox("📅 Año de Análisis", años_disponibles, index=len(años_disponibles)-1)
        
        with f_col2:
            meses_disp = ["TODOS", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
            mes_sel = st.selectbox("📆 Mes para KPIs", meses_disp, index=0)
        
        with f_col3:
            tiendas_limpias = df["Nombre TIENDA"].dropna().astype(str).unique()
            tiendas_filtradas = sorted([t for t in tiendas_limpias if t.strip() != ""])
            tiendas_disp = ["TODAS"] + tiendas_filtradas
            tienda_sel = st.selectbox("🏬 Sucursal", tiendas_disp)
            
        with f_col4:
            familias_limpias = df["Familia"].dropna().astype(str).unique()
            familias_filtradas = sorted([f for f in familias_limpias if f.strip() != ""])
            familias_disp = ["TODAS"] + familias_filtradas
            familia_sel = st.selectbox("📦 Familia", familias_disp)

        with f_col5:
            pct_meta = st.slider(
                "🎯 Meta Crecimiento (%)",
                min_value=-20,
                max_value=50,
                value=5,
                step=1,
                format="%d%%",
                key="ventas_slider_meta"
            )

        factor_meta = 1 + (pct_meta / 100.0)

        # --- 2. MAPEO CRONOLÓGICO SEGURO ---
        meses_map = {
            "Enero": 1, "Febrero": 2, "Marzo": 3, "Abril": 4, "Mayo": 5, "Junio": 6,
            "Julio": 7, "Agosto": 8, "Septiembre": 9, "Octubre": 10, "Noviembre": 11, "Diciembre": 12
        }
        nombres_meses = {v: k for k, v in meses_map.items()}
        
        df_time = df.copy()
        df_time["Mes_Limpio"] = df_time["Mes"].astype(str).str.strip().str.capitalize()
        df_time["Mes_Num"] = df_time["Mes_Limpio"].map(meses_map).fillna(1).astype(int)
        
        if tienda_sel != "TODAS":
            df_time = df_time[df_time["Nombre TIENDA"].astype(str) == tienda_sel]
        if familia_sel != "TODAS":
            df_time = df_time[df_time["Familia"].astype(str) == familia_sel]
            
        if ano_sel != "TODOS":
            df_ano_tendencia = df_time[df_time["Año"].astype(str) == str(ano_sel)]
            df_cronologico_base = df_time[df_time["Año"].astype(str) == str(ano_sel)]
        else:
            df_ano_tendencia = df_time.copy()
            df_cronologico_base = df_time.copy()

        df_cronologico = df_cronologico_base.groupby(["Año", "Mes_Limpio", "Mes_Num"]).agg({"Valor": "sum"}).reset_index()
        df_cronologico = df_cronologico.rename(columns={"Mes_Limpio": "Mes"})
        df_cronologico["Año_Int"] = df_cronologico["Año"].astype(int)
        df_cronologico = df_cronologico.sort_values(by=["Año_Int", "Mes_Num"]).reset_index(drop=True)
        
        # Etiqueta con nombre corto del mes y año: "Ene 26", "Feb 26", etc.
        df_cronologico["Eje_X_Corto"] = df_cronologico["Mes"].str[:3] + " " + df_cronologico["Año_Int"].astype(str).str[-2:]

        # --- 3. CÁLCULO DE PROYECCIÓN DEL MES EN CURSO Y AVANCE REAL ---
        if len(df_cronologico) >= 2:
            fila_cerrada = df_cronologico.iloc[-2]
            fila_actual = df_cronologico.iloc[-1]

            mes_cerrado_nombre = fila_cerrada["Mes"]
            ano_cerrado_num = int(fila_cerrada["Año_Int"])
            monto_mes_cerrado = fila_cerrada["Valor"]

            mes_obj_nombre = fila_actual["Mes"]
            mes_obj_num = int(fila_actual["Mes_Num"])
            ano_obj_num = int(fila_actual["Año_Int"])
            eje_x_objetivo = fila_actual["Eje_X_Corto"]
            monto_avance_actual = fila_actual["Valor"]

            df_cerrados = df_cronologico.iloc[:-1].copy()

        elif len(df_cronologico) == 1:
            fila_cerrada = df_cronologico.iloc[-1]
            mes_cerrado_nombre = fila_cerrada["Mes"]
            ano_cerrado_num = int(fila_cerrada["Año_Int"])
            monto_mes_cerrado = fila_cerrada["Valor"]

            ultimo_idx = int(fila_cerrada["Mes_Num"])
            mes_obj_num = (ultimo_idx % 12) + 1
            ano_obj_num = ano_cerrado_num + 1 if ultimo_idx == 12 else ano_cerrado_num
            mes_obj_nombre = nombres_meses[mes_obj_num]
            eje_x_objetivo = f"{mes_obj_nombre[:3]} {str(ano_obj_num)[-2:]}"
            monto_avance_actual = 0

            df_cerrados = df_cronologico.copy()
        else:
            mes_cerrado_nombre = "N/A"
            ano_cerrado_num = 2026
            monto_mes_cerrado = 0
            mes_obj_nombre = "Siguiente"
            ano_obj_num = 2026
            eje_x_objetivo = "Dic 26"
            monto_avance_actual = 0
            df_cerrados = pd.DataFrame(columns=["Eje_X_Corto", "Valor", "Mes"])

        base_calculo = monto_mes_cerrado
        origen_base = f"vs {mes_cerrado_nombre} {ano_cerrado_num}"

        ano_anterior_obj = ano_obj_num - 1
        venta_ano_ant = df_time[
            (df_time["Año"].astype(int) == ano_anterior_obj) & 
            (df_time["Mes_Num"] == mes_obj_num)
        ]["Valor"].sum()

        if venta_ano_ant > 0:
            base_calculo = venta_ano_ant
            origen_base = f"vs {mes_obj_nombre} {ano_anterior_obj}"

        prediccion_mes_actual = base_calculo * factor_meta
        pct_cumplimiento = (monto_avance_actual / prediccion_mes_actual * 100) if prediccion_mes_actual > 0 else 0

        # --- 4. LÓGICA DEL FILTRO DE MES INDEPENDIENTE (Para KPIs) ---
        df_mes_especifico = df_ano_tendencia.copy()
        if mes_sel != "TODOS":
            df_mes_especifico = df_mes_especifico[df_mes_especifico["Mes_Limpio"] == mes_sel.capitalize()]

        v_totales = df_mes_especifico["Valor"].sum()
        c_totales = df_mes_especifico["Costo"].sum()
        m_total_q = v_totales - c_totales
        porcentaje_margen = (m_total_q / v_totales) * 100 if v_totales != 0 else 0

        def fmt_q(val):
            if abs(val) >= 1e6:
                return f"Q {val / 1e6:,.2f}M"
            elif abs(val) >= 1e3:
                return f"Q {val / 1e3:,.1f}K"
            return f"Q {val:,.2f}"

        m1, m2, m3 = st.columns(3)
        sufijo_titulo = f" - {ano_sel}" if ano_sel != "TODOS" else " - HISTÓRICO TOTAL"
        titulo_ventas = f"VENTAS NETAS ({mes_sel.upper()}{sufijo_titulo})" if mes_sel != "TODOS" else f"VENTAS NETAS TOTALES{sufijo_titulo}"
        titulo_margen = f"MARGEN DE UTILIDAD ({mes_sel.upper()}{sufijo_titulo})" if mes_sel != "TODOS" else f"MARGEN DE UTILIDAD BRUTA{sufijo_titulo}"
        
        with m1:
            st.metric(titulo_ventas, fmt_q(v_totales), f"Exacto: Q {v_totales:,.2f}")
        with m2:
            st.metric(titulo_margen, fmt_q(m_total_q), f"% {porcentaje_margen:,.1f} margen")
        with m3:
            signo = "+" if pct_meta >= 0 else ""
            color_badge = "#09AB3B" if pct_meta >= 0 else "#FF2B2B"
            bg_badge = "rgba(9, 171, 59, 0.1)" if pct_meta >= 0 else "rgba(255, 43, 43, 0.1)"
            flecha = "↑" if pct_meta >= 0 else "↓"

            st.markdown(f"""
            <div style="padding: 12px 16px; border-radius: 10px; border: 1px solid rgba(49, 51, 63, 0.2); background-color: transparent;">
                <div style="font-size: 13px; opacity: 0.85; margin-bottom: 4px; font-weight: 600;">
                    🎯 PROYECCIÓN {mes_obj_nombre.upper()} {ano_obj_num} ({signo}{pct_meta}%)
                </div>
                <div style="font-size: 30px; font-weight: 700; line-height: 1.15; margin-bottom: 6px;">
                    {fmt_q(prediccion_mes_actual)}
                </div>
                <div style="display: inline-block; padding: 3px 8px; border-radius: 6px; background-color: {bg_badge}; color: {color_badge}; font-size: 12px; font-weight: 600; line-height: 1.35;">
                    {flecha} Base: {fmt_q(base_calculo)}<br>
                    <span style="font-weight: 500;">({origen_base})</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("📉 Tendencia de Ventas Mensual, Proyección y Avance Real")
        st.caption("Ingresos mensuales cerrados, meta proyectada y avance acumulado del mes en curso (Q quetzales)")
        
        # --- 5. GRÁFICA DE TENDENCIA ESTILO BARRAS DORADAS + LÍNEA + PROYECCIÓN ---
        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=df_cerrados["Eje_X_Corto"],
            y=df_cerrados["Valor"],
            name="Venta Cerrada Q",
            width=0.45,
            marker_color="#D9B36C",
            marker_line_color="#C29B68",
            marker_line_width=1,
            customdata=df_cerrados["Mes"],
            hovertemplate="<b>Periodo:</b> %{x} (%{customdata})<br><b>Venta Real:</b> Q %{y:,.2f}<extra></extra>"
        ))

        fig.add_trace(go.Scatter(
            x=df_cerrados["Eje_X_Corto"],
            y=df_cerrados["Valor"],
            mode="lines+markers",
            name="Tendencia Real",
            line=dict(color="#1A365D", width=2.5, shape="spline"),
            marker=dict(size=7, color="#1A365D"),
            hoverinfo="skip"
        ))

        if monto_avance_actual > 0:
            fig.add_trace(go.Bar(
                x=[eje_x_objetivo],
                y=[monto_avance_actual],
                name=f"Avance {mes_obj_nombre} ({pct_cumplimiento:.1f}%)",
                width=0.45,
                marker_color="rgba(46, 139, 87, 0.78)",
                marker_line_color="#2E8B57",
                marker_line_width=1.5,
                hovertemplate=f"<b>Periodo:</b> %{{x}} ({mes_obj_nombre})<br><b>Avance Actual:</b> Q %{{y:,.2f}}<br><b>Cumplimiento Meta:</b> {pct_cumplimiento:.1f}%<extra></extra>"
            ))

        if not df_cerrados.empty:
            x_proy = [df_cerrados["Eje_X_Corto"].iloc[-1], eje_x_objetivo]
            y_proy = [df_cerrados["Valor"].iloc[-1], prediccion_mes_actual]
            
            fig.add_trace(go.Scatter(
                x=x_proy,
                y=y_proy,
                mode="lines+markers",
                name=f"Meta {mes_obj_nombre} ({signo}{pct_meta}%)",
                line=dict(color="#C29B68", width=3, dash="dash"),
                marker=dict(size=10, symbol="diamond", color="#1A365D", line=dict(width=1.5, color="#C29B68")),
                hovertemplate=f"<b>Periodo:</b> %{{x}} ({mes_obj_nombre})<br><b>Meta Proyectada:</b> Q %{{y:,.2f}}<extra></extra>"
            ))

        fig.update_layout(
            barmode="overlay",
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                itemclick=False,
                itemdoubleclick=False
            ),
            margin=dict(l=20, r=20, t=40, b=20),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(
                title="",
                type="category",
                gridcolor="#EAE6DF",
                tickangle=-45,
                tickfont=dict(size=10),
                fixedrange=True
            ),
            yaxis=dict(
                title="Montos de Venta (Q)",
                gridcolor="#EAE6DF",
                tickprefix="Q ",
                fixedrange=True
            )
        )

        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})   


        # --- 6. DISTRIBUCIÓN COMERCIAL DEL PERIODO (GRÁFICAS INFERIORES) ---
        st.markdown("---")
        st.subheader("📊 Distribución Comercial del Periodo Completo")
        
        col_inf1, col_inf2 = st.columns([1.2, 1])

        with col_inf1:
            st.markdown("#### Ventas por Sucursal (Mayor a Menor)")
            df_suc = df_mes_especifico.groupby("Nombre TIENDA")["Valor"].sum().reset_index()
            df_suc = df_suc.sort_values(by="Valor", ascending=False)

            fig_suc = px.bar(
                df_suc,
                x="Nombre TIENDA",
                y="Valor",
                color_discrete_sequence=["#2B1B12"],
                labels={"Nombre TIENDA": "", "Valor": "Ventas (Q)"}
            )
            fig_suc.update_traces(
                marker_line_color="#C29B68",
                marker_line_width=0.8,
                hovertemplate="<b>Sucursal:</b> %{x}<br><b>Ventas:</b> Q %{y:,.2f}<extra></extra>"
            )
            fig_suc.update_layout(
                margin=dict(l=10, r=10, t=15, b=20),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    title="",
                    tickangle=-45,
                    tickfont=dict(size=9),
                    fixedrange=True
                ),
                yaxis=dict(
                    title="Ventas (Q)",
                    gridcolor="#EAE6DF",
                    fixedrange=True
                )
            )
            st.plotly_chart(fig_suc, use_container_width=True, config={"displayModeBar": False})

        with col_inf2:
            st.markdown("#### Participación de Ventas por Familia de Producto")
            df_fam = df_mes_especifico.groupby("Familia")["Valor"].sum().reset_index()
            df_fam = df_fam.sort_values(by="Valor", ascending=False)

            paleta_corporativa = [
                "#2B1B12", "#C29B68", "#4A3222", "#E2D5C3",
                "#8C7A6B", "#1A365D", "#7A3B2E", "#5C6B73"
            ]

            fig_fam = px.pie(
                df_fam,
                values="Valor",
                names="Familia",
                hole=0.45,
                color_discrete_sequence=paleta_corporativa
            )
            fig_fam.update_traces(
                textposition="inside",
                textinfo="percent+label",
                insidetextorientation="radial",
                hovertemplate="<b>Familia:</b> %{label}<br><b>Ventas:</b> Q %{value:,.2f}<br><b>Participación:</b> %{percent}<extra></extra>"
            )
            fig_fam.update_layout(
                margin=dict(l=10, r=10, t=15, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(
                    orientation="h",
                    yanchor="top",
                    y=-0.05,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=10),
                    itemclick=False,
                    itemdoubleclick=False
                )
            )
            st.plotly_chart(fig_fam, use_container_width=True, config={"displayModeBar": False})


    


     # ==========================================
    # MÓDULO 3: COMPARATIVA FRENTE A FRENTE (BLINDADO MÓVIL)
    # ==========================================
    elif menu == "🏬 Comparativa Frente a Frente":
        st.title("🏬 Comparador de Rendimiento Comercial Frente a Frente")
        df = obtener_datos()
        
        if df is not None:
            # --- 1. PANEL DE FILTROS SUPERIORES CRUZADOS PROTEGIDOS ---
            f_col1, f_col2, f_col3 = st.columns(3)
            
            with f_col1:
                anios_limpios = df["Año"].dropna().astype(str).unique()
                anios_filtrados = sorted([a for a in anios_limpios if a.strip() != ""])
                años_disp = ["TODOS"] + anios_filtrados
                ano_sel = st.selectbox("📅 Año de Análisis", años_disp, index=len(años_disp)-1, key="ff_ano")
                
            with f_col2:
                meses_disp = ["TODOS", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
                mes_sel = st.selectbox("📆 Mes de Análisis", meses_disp, key="ff_mes")
                
            with f_col3:
                familias_limpias = df["Familia"].dropna().astype(str).unique()
                familias_filtradas = sorted([f for f in familias_limpias if f.strip() != ""])
                familias_disp = ["TODAS"] + familias_filtradas
                familia_sel = st.selectbox("📦 Filtrar por Familia", familias_disp, key="ff_familia")

            # --- 2. NORMALIZACIÓN Y FILTRADO UNIFICADO (SOPORTA "TODOS" EN AÑO) ---
            meses_map = {
                "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6,
                "JULIO": 7, "AGOSTO": 8, "SEPTIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12
            }

            df_filtrado = df.copy()
            df_filtrado["Mes_Upper"] = df_filtrado["Mes"].astype(str).str.strip().str.upper()
            df_filtrado["Mes_Num"] = df_filtrado["Mes_Upper"].map(meses_map).fillna(99).astype(int)

            if ano_sel != "TODOS":
                df_filtrado = df_filtrado[df_filtrado["Año"].astype(str) == str(ano_sel)]
            if mes_sel != "TODOS":
                df_filtrado = df_filtrado[df_filtrado["Mes_Upper"] == mes_sel.strip().upper()]
            if familia_sel != "TODAS":
                df_filtrado = df_filtrado[df_filtrado["Familia"].astype(str) == familia_sel]

            if df_filtrado.empty:
                st.warning("⚠️ No se encontraron registros para los filtros seleccionados.")
                st.stop()

            # --- 3. KPIs SUPERIORES MACRO (3 TARJETAS COMPLETAS) ---
            v_totales = df_filtrado["Valor"].sum()
            c_totales = df_filtrado["Costo"].sum()
            m_total_q = v_totales - c_totales
            pct_margen_global = (m_total_q / v_totales * 100) if v_totales != 0 else 0

            def fmt_q(val):
                if abs(val) >= 1e6:
                    return f"Q {val / 1e6:,.2f}M"
                elif abs(val) >= 1e3:
                    return f"Q {val / 1e3:,.1f}K"
                return f"Q {val:,.2f}"

            m1, m2, m3 = st.columns(3)
            titulo_ventas = f"VENTAS NETAS ({mes_sel.upper()})" if mes_sel != "TODOS" else "VENTAS NETAS TOTALES"
            titulo_margen = f"MARGEN DE UTILIDAD ({mes_sel.upper()})" if mes_sel != "TODOS" else "MARGEN DE UTILIDAD BRUTA"
            
            with m1:
                st.metric(titulo_ventas, fmt_q(v_totales), f"Exacto: Q {v_totales:,.2f}")
            with m2:
                st.metric(titulo_margen, fmt_q(m_total_q), f"Rentabilidad: {pct_margen_global:,.1f}%")
            with m3:
                st.metric("SUCURSALES ACTIVAS", f"{df_filtrado['Nombre TIENDA'].nunique()} tiendas", f"Costo: {fmt_q(c_totales)}")

            st.markdown("---")
            
            # --- 4. SELECTORES PARALELOS TIENDA A vs TIENDA B ---
            tiendas_limpias = df["Nombre TIENDA"].dropna().astype(str).unique()
            tiendas_disponibles = sorted([t for t in tiendas_limpias if t.strip() != ""])
            
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                tienda_a = st.selectbox("🏬 Seleccione Tienda A (Control)", tiendas_disponibles, index=0, key="ff_tienda_a")
            with col_t2:
                idx_b = 1 if len(tiendas_disponibles) > 1 else 0
                tienda_b = st.selectbox("🏬 Seleccione Tienda B (Objetivo)", tiendas_disponibles, index=idx_b, key="ff_tienda_b")
                
            df_a = df_filtrado[df_filtrado["Nombre TIENDA"].astype(str) == tienda_a]
            df_b = df_filtrado[df_filtrado["Nombre TIENDA"].astype(str) == tienda_b]
            
            v_a, c_a = df_a["Valor"].sum(), df_a["Costo"].sum()
            m_a = v_a - c_a
            u_a = df_a["Cantidad"].sum()
            ticket_a = v_a / df_a["Documento"].nunique() if df_a["Documento"].nunique() > 0 else 0
            
            v_b, c_b = df_b["Valor"].sum(), df_b["Costo"].sum()
            m_b = v_b - c_b
            u_b = df_b["Cantidad"].sum()
            ticket_b = v_b / df_b["Documento"].nunique() if df_b["Documento"].nunique() > 0 else 0
            
            col_t_a, col_t_b = st.columns(2)
            with col_t_a:
                st.markdown(f"#### 🏛️ {tienda_a}")
                st.metric("VENTAS TOTALES", f"Q {v_a / 1e6:,.2f}M" if v_a >= 1e5 else f"Q {v_a:,.2f}")
                st.metric("MARGEN NETO GENERADO", f"Q {m_a / 1e6:,.2f}M" if m_a >= 1e5 else f"Q {m_a:,.2f}")
                st.metric("UNIDADES VENDIDAS", f"{int(u_a):,}")
                st.metric("TICKET PROMEDIO", f"Q {ticket_a:,.2f}")
                
            with col_t_b:
                st.markdown(f"#### 🏛️ {tienda_b}")
                st.metric("VENTAS TOTALES", f"Q {v_b / 1e6:,.2f}M" if v_b >= 1e5 else f"Q {v_b:,.2f}", delta=f"Q {(v_b - v_a):,.2f}")
                st.metric("MARGEN NETO GENERADO", f"Q {m_b / 1e6:,.2f}M" if m_b >= 1e5 else f"Q {m_b:,.2f}", delta=f"Q {(m_b - m_a):,.2f}")
                st.metric("UNIDADES VENDIDAS", f"{int(u_b):,}", delta=f"{int(u_b - u_a):,}")
                st.metric("TICKET PROMEDIO", f"Q {ticket_b:,.2f}", delta=f"Q {(ticket_b - ticket_a):,.2f}")

                st.markdown("---")
            st.subheader("📊 Comparativa Mensual Cruzada de Ventas")
            
            # --- 5. AGRUPACIÓN CRONOLÓGICA (EVITA ORDEN ALFABÉTICO Y SUMAS ENTRE AÑOS) ---
            df_ambas = pd.concat([df_a, df_b], ignore_index=True)

            if not df_ambas.empty:
                df_ambas["Año_Int"] = df_ambas["Año"].astype(int)
                varios_anos = df_ambas["Año_Int"].nunique() > 1

                # Plantilla completa de periodos ordenados para que ambas tiendas compartan el mismo eje
                periodos = df_ambas[["Año_Int", "Mes_Num", "Mes_Upper"]].drop_duplicates().sort_values(["Año_Int", "Mes_Num"])
                periodos["Etiqueta_X"] = periodos.apply(
                    lambda r: f"{r['Mes_Upper'][:3]} {str(r['Año_Int'])[-2:]}" if varios_anos else r["Mes_Upper"],
                    axis=1
                )
                orden_eje_x = periodos["Etiqueta_X"].tolist()

                def preparar_serie_tienda(df_sub, nombre_t):
                    df_temp = df_sub.copy()
                    df_temp["Año_Int"] = df_temp["Año"].astype(int)
                    grp = df_temp.groupby(["Año_Int", "Mes_Num", "Mes_Upper"])["Valor"].sum().reset_index()
                    merged = pd.merge(periodos, grp, on=["Año_Int", "Mes_Num", "Mes_Upper"], how="left").fillna({"Valor": 0})
                    merged["Tienda"] = nombre_t
                    return merged

                df_serie_a = preparar_serie_tienda(df_a, tienda_a)
                df_serie_b = preparar_serie_tienda(df_b, tienda_b)

                fig_comp = go.Figure()

                fig_comp.add_trace(go.Bar(
                    x=df_serie_a["Etiqueta_X"],
                    y=df_serie_a["Valor"],
                    name=tienda_a,
                    marker_color=COLOR_PRIMARIO,
                    hovertemplate=f"<b>{tienda_a}:</b> Q %{{y:,.2f}}<extra></extra>"
                ))

                fig_comp.add_trace(go.Bar(
                    x=df_serie_b["Etiqueta_X"],
                    y=df_serie_b["Valor"],
                    name=tienda_b,
                    marker_color=COLOR_ACENTO,
                    hovertemplate=f"<b>{tienda_b}:</b> Q %{{y:,.2f}}<extra></extra>"
                ))

                fig_comp.update_layout(
                    barmode="group",
                    hovermode="x unified",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="white",
                    margin=dict(l=10, r=10, t=40, b=20),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="left",
                        x=0,
                        itemclick=False,
                        itemdoubleclick=False
                    ),
                    xaxis=dict(
                        title="",
                        type="category",
                        categoryorder="array",
                        categoryarray=orden_eje_x,
                        tickangle=-45 if varios_anos else 0,
                        tickfont=dict(size=10),
                        fixedrange=True
                    ),
                    yaxis=dict(
                        title="Ventas (Q)",
                        gridcolor="#EAE6DF",
                        tickprefix="Q ",
                        fixedrange=True
                    )
                )

                st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("ℹ️ No hay datos comparativos para las tiendas y filtros seleccionados.")
        else:
            st.warning("No hay datos cargados.")




    # ==========================================
    # MÓDULO 4: TOP MARGEN REAL (QUETZALES)
    # ==========================================
    elif menu == "📦 Top Margen Real (Quetzales)":
        st.title("📦 Productos Premium de Máximo Margen de Utilidad")
        st.markdown("Esta pestaña exclusiva identifica los productos que le inyectan más **Quetzales netos** a la caja registradora.")
        df = obtener_datos()
        
        if df is not None:
            # --- 1. PANEL DE FILTROS COMPLETO CON EXTRACCIÓN INMUNIZADA ---
            f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        
        with f_col1:
            anios_limpios = df["Año"].dropna().astype(str).unique()
            anios_filtrados = sorted([a for a in anios_limpios if a.strip() != ""])
            años_disp = ["TODOS"] + anios_filtrados
            ano_sel = st.selectbox("📅 Año", años_disp, index=len(años_disp)-1, key="tm_ano")
            
        with f_col2:
            meses_disp = ["TODOS", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
            mes_sel = st.selectbox("📆 Mes", meses_disp, key="tm_mes")
            
        with f_col3:
            tiendas_limpias = df["Nombre TIENDA"].dropna().astype(str).unique()
            tiendas_filtradas = sorted([t for t in tiendas_limpias if t.strip() != ""])
            tiendas_disp = ["TODAS"] + tiendas_filtradas
            tienda_sel = st.selectbox("🏬 Sucursal", tiendas_disp, key="tm_tienda")
            
        with f_col4:
            familias_limpias = df["Familia"].dropna().astype(str).unique()
            familias_filtradas = sorted([f for f in familias_limpias if f.strip() != ""])
            familias_disp = ["TODAS"] + familias_filtradas
            familia_sel = st.selectbox("📦 Familia de Producto", familias_disp, key="tm_familia")

        # --- 2. FILTRADO CRUZADO UNIFICADO (SOPORTA "TODOS" EN AÑO Y MES) ---
        df_margen = df.copy()
        df_margen["Mes_Limpio"] = df_margen["Mes"].astype(str).str.strip().str.capitalize()

        if ano_sel != "TODOS":
            df_margen = df_margen[df_margen["Año"].astype(str) == str(ano_sel)]
        if mes_sel != "TODOS":
            df_margen = df_margen[df_margen["Mes_Limpio"] == mes_sel.capitalize()]
        if tienda_sel != "TODAS":
            df_margen = df_margen[df_margen["Nombre TIENDA"].astype(str) == tienda_sel]
        if familia_sel != "TODAS":
            df_margen = df_margen[df_margen["Familia"].astype(str) == familia_sel]

        if df_margen.empty:
            st.warning("⚠️ No se encontraron registros de productos para los filtros seleccionados.")
            st.stop()

        # Cálculo exacto de utilidad neta
        df_margen["Margen_Quetzales"] = df_margen["Valor"] - df_margen["Costo"]

        # --- 3. KPIs SUPERIORES COMPLETOS (3 TARJETAS) ---
        v_totales = df_margen["Valor"].sum()
        c_totales = df_margen["Costo"].sum()
        m_total_q = df_margen["Margen_Quetzales"].sum()
        pct_margen_global = (m_total_q / v_totales * 100) if v_totales != 0 else 0

        def fmt_q(val):
            if abs(val) >= 1e6:
                return f"Q {val / 1e6:,.2f}M"
            elif abs(val) >= 1e3:
                return f"Q {val / 1e3:,.1f}K"
            return f"Q {val:,.2f}"

        m1, m2, m3 = st.columns(3)
        sufijo_mes = f" ({mes_sel.upper()})" if mes_sel != "TODOS" else ""
        
        with m1:
            st.metric(
                label=f"VENTAS NETAS{sufijo_mes}",
                value=fmt_q(v_totales),
                delta=f"Exacto: Q {v_totales:,.2f}"
            )
        with m2:
            st.metric(
                label=f"MARGEN DE UTILIDAD{sufijo_mes}",
                value=fmt_q(m_total_q),
                delta=f"Costo: {fmt_q(c_totales)}",
                delta_color="normal"
            )
        with m3:
            st.metric(
                label="RENTABILIDAD BRUTA %",
                value=f"{pct_margen_global:.1f}%",
                delta=f"{df_margen['Producto'].nunique():,} productos evaluados",
                delta_color="normal"
            )

        st.markdown("---")

        # --- 4. AGRUPACIÓN Y SELECTOR DE TOP PRODUCTOS ---
        c_tit, c_top = st.columns([2.5, 1])
        with c_tit:
            st.subheader("🏆 Productos con Mayor Retorno Neto en Quetzales (Q)")
        with c_top:
            opcion_top = st.selectbox(
                "Mostrar en gráfica:",
                options=["Top 15 Productos", "Top 10 Productos", "Top 25 Productos", "Todos los Productos"],
                index=0,
                key="tm_top_sel"
            )

        top_productos_all = df_margen.groupby(["Producto", "Descripcion"]).agg({
            "Margen_Quetzales": "sum",
            "Valor": "sum",
            "Costo": "sum",
            "Cantidad": "sum"
        }).reset_index()

        top_productos_all["% Margen Bruto"] = (top_productos_all["Margen_Quetzales"] / top_productos_all["Valor"] * 100).fillna(0)
        top_productos_all = top_productos_all.sort_values(by="Margen_Quetzales", ascending=False).reset_index(drop=True)

        if opcion_top == "Top 10 Productos":
            top_grafica = top_productos_all.head(10).copy()
        elif opcion_top == "Top 15 Productos":
            top_grafica = top_productos_all.head(15).copy()
        elif opcion_top == "Top 25 Productos":
            top_grafica = top_productos_all.head(25).copy()
        else:
            top_grafica = top_productos_all.copy()

        # --- 5. GRÁFICO DE BARRAS HORIZONTALES BLINDADO MÓVIL ---
        fig_margen = px.bar(
            top_grafica,
            x="Margen_Quetzales",
            y="Descripcion",
            orientation="h",
            color_discrete_sequence=[COLOR_ACENTO],
            custom_data=["Producto", "Cantidad", "Valor", "% Margen Bruto"]
        )

        fig_margen.update_traces(
            marker_line_color="#2B1B12",
            marker_line_width=0.8,
            hovertemplate=(
                "<b>%{y}</b> (SKU: %{customdata[0]})<br>"
                "<b>Margen Neto:</b> Q %{x:,.2f}<br>"
                "<b>Venta Total:</b> Q %{customdata[2]:,.2f}<br>"
                "<b>Unidades:</b> %{customdata[1]:,.0f} | <b>Margen:</b> %{customdata[3]:.1f}%<extra></extra>"
            )
        )

        fig_margen.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="white",
            margin=dict(l=10, r=20, t=15, b=20),
            height=max(380, len(top_grafica) * 28),
            xaxis=dict(
                title="Margen de Utilidad Acumulado (Q)",
                tickprefix="Q ",
                gridcolor="#EAE6DF",
                fixedrange=True  # <--- Bloqueo táctil horizontal
            ),
            yaxis=dict(
                title="",
                categoryorder="total ascending",
                tickfont=dict(size=10),
                fixedrange=True  # <--- Bloqueo táctil vertical
            )
        )

        st.plotly_chart(fig_margen, use_container_width=True, config={"displayModeBar": False})

        # --- 6. TABLA DE AUDITORÍA DIRECTIVA ---
        st.subheader("📋 Matriz de Auditoría de Margen Real")
        tabla_formateada = top_grafica.copy()
        tabla_formateada["Margen_Quetzales"] = tabla_formateada["Margen_Quetzales"].map("Q {:,.2f}".format)
        tabla_formateada["Valor"] = tabla_formateada["Valor"].map("Q {:,.2f}".format)
        tabla_formateada["Costo"] = tabla_formateada["Costo"].map("Q {:,.2f}".format)
        tabla_formateada["Cantidad"] = tabla_formateada["Cantidad"].astype(int).map("{:,}".format)
        tabla_formateada["% Margen Bruto"] = tabla_formateada["% Margen Bruto"].map("{:.1f}%".format)
        
        st.dataframe(tabla_formateada, use_container_width=True, hide_index=True)

     
    # ==========================================
    # MÓDULO 5: POR TIENDA & DÍAS (BLINDADO MÓVIL)
    # ==========================================
    elif menu == "🕒 Por Tienda & Días":
        st.title("🕒 Análisis Operacional por Tienda y Días de la Semana")
        st.markdown("Este reporte estratégico identifica los días de mayor carga transaccional para optimizar la logística, inventarios y asignación de personal en las sucursales de Bruselas.")
        df = obtener_datos()
        
        if df is not None:
            # --- 1. PANEL DE FILTROS EN COLUMNAS CON EXTRACCIÓN PROTEGIDA ---
            f_col1, f_col2, f_col3 = st.columns(3)
            
            with f_col1:
                anios_limpios = df["Año"].dropna().astype(str).unique()
                años_disp = ["TODOS"] + sorted([a for a in anios_limpios if a.strip() != ""])
                ano_sel = st.selectbox("📅 Seleccione Año", años_disp, index=len(años_disp)-1, key="td_v_ano")
                
            with f_col2:
                meses_disp = ["TODOS", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
                mes_sel = st.selectbox("📆 Seleccione Mes", meses_disp, key="td_v_mes")
                
            with f_col3:
                tiendas_limpias = df["Nombre TIENDA"].dropna().astype(str).unique()
                tiendas_disp = ["TODAS"] + sorted([t for t in tiendas_limpias if t.strip() != ""])
                tienda_sel = st.selectbox("🏬 Seleccione Sucursal", tiendas_disp, key="td_v_tienda")

            # --- 2. FILTRADO CRUZADO UNIFICADO (SOPORTA "TODOS" EN AÑO Y MES) ---
            df_ops = df.copy()
            df_ops["Mes_Limpio"] = df_ops["Mes"].astype(str).str.strip().str.capitalize()

            if ano_sel != "TODOS":
                df_ops = df_ops[df_ops["Año"].astype(str) == str(ano_sel)]
            if mes_sel != "TODOS":
                df_ops = df_ops[df_ops["Mes_Limpio"] == mes_sel.capitalize()]
            if tienda_sel != "TODAS":
                df_ops = df_ops[df_ops["Nombre TIENDA"].astype(str) == tienda_sel]

            if df_ops.empty:
                st.warning("⚠️ No se encontraron registros operacionales para los filtros seleccionados.")
                st.stop()

            # --- 3. KPIs SUPERIORES EJECUTIVOS (3 TARJETAS COMPLETAS) ---
            v_totales = df_ops["Valor"].sum()
            c_totales = df_ops["Costo"].sum()
            m_total_q = v_totales - c_totales
            pct_margen = (m_total_q / v_totales * 100) if v_totales != 0 else 0
            total_tickets = df_ops["Documento"].nunique() if "Documento" in df_ops.columns else 0
            ticket_prom_global = (v_totales / total_tickets) if total_tickets > 0 else 0

            def fmt_q(val):
                if abs(val) >= 1e6:
                    return f"Q {val / 1e6:,.2f}M"
                elif abs(val) >= 1e3:
                    return f"Q {val / 1e3:,.1f}K"
                return f"Q {val:,.2f}"

            m1, m2, m3 = st.columns(3)
            sufijo_mes = f" ({mes_sel.upper()})" if mes_sel != "TODOS" else ""

            with m1:
                st.metric(
                    label=f"VENTAS NETAS{sufijo_mes}",
                    value=fmt_q(v_totales),
                    delta=f"Exacto: Q {v_totales:,.2f}"
                )
            with m2:
                st.metric(
                    label=f"MARGEN DE UTILIDAD{sufijo_mes}",
                    value=fmt_q(m_total_q),
                    delta=f"Rentabilidad: {pct_margen:,.1f}%",
                    delta_color="normal"
                )
            with m3:
                st.metric(
                    label="TICKET PROMEDIO GLOBAL",
                    value=f"Q {ticket_prom_global:,.2f}",
                    delta=f"{total_tickets:,} transacciones registradas",
                    delta_color="normal"
                )

            st.markdown("---")

            # --- 4. NORMALIZACIÓN DEL DÍA DE LA SEMANA ---
            if "Dia" in df_ops.columns:
                df_ops["Dia_Semana"] = df_ops["Dia"].astype(str).str.strip().str.capitalize()
            else:
                df_ops["Dia_Semana"] = "Desconocido"

            dias_orden = ["Lunes", "Martes", "Miércoles", "Miercoles", "Jueves", "Viernes", "Sábado", "Sabado", "Domingo"]
            
            df_dias = df_ops.groupby("Dia_Semana").agg({
                "Valor": "sum",
                "Documento": "nunique",
                "Cantidad": "sum"
            }).reset_index()
            
            df_dias["Ticket_Promedio"] = (df_dias["Valor"] / df_dias["Documento"]).fillna(0)
            df_dias["Orden_Semana"] = df_dias["Dia_Semana"].apply(lambda x: dias_orden.index(x) if x in dias_orden else 99)
            df_dias = df_dias.sort_values("Orden_Semana").reset_index(drop=True)
            df_dias = df_dias.drop(columns=["Orden_Semana"])

            # --- 5. GRÁFICA AVANZADA COMBINADA CON DOBLE EJE Y ---
            from plotly.subplots import make_subplots
            
            fig_combinado = make_subplots(specs=[[{"secondary_y": True}]])
            
            fig_combinado.add_trace(
                go.Bar(
                    x=df_dias["Dia_Semana"],
                    y=df_dias["Valor"],
                    name="Venta Total (Q)",
                    width=0.5,
                    marker_color=COLOR_PRIMARIO,
                    text=df_dias["Valor"],
                    texttemplate="Q %{y:,.2s}",
                    textposition="inside",
                    customdata=df_dias["Documento"],
                    hovertemplate="<b>%{x}</b><br><b>Venta Total:</b> Q %{y:,.2f}<br><b>Tickets:</b> %{customdata:,}<extra></extra>"
                ),
                secondary_y=False
            )
            
            fig_combinado.add_trace(
                go.Scatter(
                    x=df_dias["Dia_Semana"],
                    y=df_dias["Ticket_Promedio"],
                    name="Ticket Promedio (Q)",
                    mode="lines+markers+text",
                    line=dict(color=COLOR_ACENTO, width=4),
                    marker=dict(size=10, color="#1A365D"),
                    text=df_dias["Ticket_Promedio"],
                    texttemplate="Q %{text:,.0f}",
                    textposition="top center",
                    hovertemplate="<b>%{x}</b><br><b>Ticket Promedio:</b> Q %{y:,.2f}<extra></extra>"
                ),
                secondary_y=True
            )
            # --- 6. AJUSTES PREMIUM DE DISEÑO Y BLOQUEO TÁCTIL EN CELULAR ---
            max_venta = df_dias["Valor"].max() if not df_dias.empty else 100
            max_ticket = df_dias["Ticket_Promedio"].max() if not df_dias.empty else 100
            min_ticket = df_dias["Ticket_Promedio"].min() if not df_dias.empty else 0

            fig_combinado.update_layout(
                title="Distribución de Ventas y Ticket Promedio por Día de la Semana",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="white",
                hovermode="x unified",
                margin=dict(l=10, r=10, t=55, b=20),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    itemclick=False,
                    itemdoubleclick=False
                ),
                xaxis=dict(
                    showgrid=True,
                    gridcolor="#EAE6DF",
                    fixedrange=True
                )
            )
            
            fig_combinado.update_yaxes(
                title_text="Monto Acumulado (Q)", 
                showgrid=True, 
                gridcolor="#EAE6DF", 
                tickformat=",.2s",
                range=[0, max_venta * 1.15],
                fixedrange=True,
                secondary_y=False
            )
            
            fig_combinado.update_yaxes(
                title_text="Ticket Promedio (Q)", 
                showgrid=False, 
                tickprefix="Q ",
                tickformat=",.0f",
                range=[max(0, min_ticket * 0.85), max_ticket * 1.12],
                fixedrange=True,
                secondary_y=True
            )
            
            st.plotly_chart(fig_combinado, use_container_width=True, config={"displayModeBar": False})

            st.markdown("---")
            st.subheader("📋 Matriz de Productividad Semanal")
            
            # --- 7. MOTOR DE EXPORTACIÓN NATIVA ULTRA COMPATIBLE (CSV UTF-8) ---
            csv_data = df_dias.to_csv(index=False, sep=";", encoding="utf-8-sig")
            
            st.download_button(
                label="📥 Exportar Matriz Operativa a Excel (CSV)",
                data=csv_data,
                file_name=f"Flujo_Semanal_Bruselas_{datetime.datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.write("")

            # Formateo de presentación visual para la tabla
            tabla_ops = df_dias.copy()
            tabla_ops["Valor"] = tabla_ops["Valor"].map("Q {:,.2f}".format)
            tabla_ops["Documento"] = tabla_ops["Documento"].astype(int).map("{:,}".format)
            tabla_ops["Ticket_Promedio"] = tabla_ops["Ticket_Promedio"].map("Q {:,.2f}".format)
            tabla_ops["Cantidad"] = tabla_ops["Cantidad"].astype(int).map("{:,}".format)
            
            tabla_ops = tabla_ops[[
                "Dia_Semana", "Valor", "Documento", "Ticket_Promedio", "Cantidad"
            ]]
            
            tabla_ops = tabla_ops.rename(columns={
                "Dia_Semana": "Día de la Semana", 
                "Valor": "Venta Total", 
                "Documento": "Tickets Emitidos", 
                "Ticket_Promedio": "Ticket Promedio",
                "Cantidad": "Unidades Vendidas"
            })
            
            st.dataframe(tabla_ops, use_container_width=True, hide_index=True)

        else:
            st.warning("Por favor realice la carga de la base transaccional histórica para visualizar el análisis operacional.")


            
            

