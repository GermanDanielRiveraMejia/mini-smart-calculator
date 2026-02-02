import streamlit as st
import pandas as pd
from datetime import datetime

def agregar_nuevo_gasto(tipo_gasto, monto, descripcion, fecha):
    nueva_fila = {
        "Tipo de Gasto": tipo_gasto,
        "Monto": monto,
        "Descripción": descripcion,
        "Fecha": fecha
    }
    
    st.session_state.gastos_data = pd.concat(
        [st.session_state.gastos_data,
         pd.DataFrame([nueva_fila])
        ],
        ignore_index=True
    )
    
    st.session_state.total_gastos = st.session_state.gastos_data["Monto"].sum()

def limpiar_datos():
    st.session_state.gastos_data = pd.DataFrame(
        columns=["Tipo de Gasto", "Monto", "Descripción", "Fecha"]
    )
    st.session_state.total_gastos = 0
    st.session_state.ingreso_mensual = 0
    st.session_state.nombre = ""

if "gastos_data" not in st.session_state:
    st.session_state.gastos_data = pd.DataFrame(
        columns=["Tipo de Gasto", "Monto", "Descripción", "Fecha"]
    )

if "total_gastos" not in st.session_state:
    st.session_state.total_gastos = 0

if "ingreso_mensual" not in st.session_state:
    st.session_state.ingreso_mensual = 0

if "nombre" not in st.session_state:
    st.session_state.nombre = ""

st.title("Calculadora de Gastos Mensuales Universitarios")

st.markdown("---")

with st.container():
    st.subheader("Información Personal")
    
    col1, col2 = st.columns(2)
    
    with col1:
        nombre = st.text_input("Nombre del Estudiante", 
                              value=st.session_state.nombre,
                              key="input_nombre")
        
    with col2:
        ingreso_mensual = st.number_input("Ingreso Mensual (Lps)", 
                                         min_value=0.0, 
                                         value=float(st.session_state.ingreso_mensual),
                                         step=100.0,
                                         key="input_ingreso")
    
    if st.button("Guardar Información"):
        st.session_state.nombre = nombre
        st.session_state.ingreso_mensual = ingreso_mensual
        st.success("Información guardada exitosamente!")

st.markdown("---")

with st.container():
    st.subheader("Resumen Financiero Mensual")
    
    if st.session_state.nombre:
        st.write(f"**Estudiante:** {st.session_state.nombre}")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="Ingreso Mensual",
            value=f"Lps {st.session_state.ingreso_mensual:,.2f}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="Total Gastos",
            value=f"Lps {st.session_state.total_gastos:,.2f}",
            delta=None,
            delta_color="inverse"
        )
    
    with col3:
        neto = st.session_state.ingreso_mensual - st.session_state.total_gastos
        delta_color = "normal" if neto >= 0 else "inverse"
        
        st.metric(
            label="Saldo Neto",
            value=f"Lps {neto:,.2f}",
            delta=f"Lps {neto:,.2f}",
            delta_color=delta_color
        )
    
    # Barra de progreso para gastos
    if st.session_state.ingreso_mensual > 0:
        porcentaje_gastos = (st.session_state.total_gastos / st.session_state.ingreso_mensual) * 100
        st.progress(min(porcentaje_gastos / 100, 1.0))
        st.caption(f"Gastos: {porcentaje_gastos:.1f}% del ingreso mensual")

st.markdown("---")

with st.container():
    st.subheader("Registrar Nuevo Gasto")
    
    # Inicializar variables para limpiar
    if "ultimo_gasto_registrado" not in st.session_state:
        st.session_state.ultimo_gasto_registrado = False
    
    with st.form("gasto_form"):
        # Si se registró un gasto anteriormente, usar valores por defecto
        if st.session_state.ultimo_gasto_registrado:
            monto_default = 0.0
            descripcion_default = ""
            fecha_default = datetime.now().date()
            st.session_state.ultimo_gasto_registrado = False
        else:
            monto_default = 0.0
            descripcion_default = ""
            fecha_default = datetime.now().date()
        
        col1, col2 = st.columns(2)
        
        with col1:
            tipo_gasto = st.selectbox(
                "Tipo de Gasto Universitario",
                options=[
                    "Matrícula", 
                    "Mensualidad", 
                    "Libros", 
                    "Transporte",
                    "Alimentación",
                    "Materiales",
                    "Tecnología",
                    "Alojamiento",
                    "Otros"
                ]
            )
            
            monto = st.number_input(
                "Monto (Lps)",
                min_value=0.0,
                value=monto_default,
                step=100.0,
                help="Ingresa el monto del gasto"
            )
        
        with col2:
            descripcion = st.text_input(
                "Descripción",
                value=descripcion_default,
                help="Ej: 'Libros de cálculo', 'Pase de transporte mensual'"
            )
            
            fecha = st.date_input(
                "Fecha del Gasto",
                value=fecha_default
            )
        
        registrar_button = st.form_submit_button("Registrar Gasto")
        
        if registrar_button:
            if monto > 0:
                agregar_nuevo_gasto(tipo_gasto, monto, descripcion, fecha)
                st.success(f"Gasto de '{tipo_gasto}' registrado exitosamente!")
                # Marcar que se registró un gasto para limpiar campos en el próximo render
                st.session_state.ultimo_gasto_registrado = True
                st.rerun()
            else:
                st.warning("Por favor ingresa un monto mayor a 0")

st.markdown("---")

with st.container():
    st.subheader("Historial de Gastos")
    
    if not st.session_state.gastos_data.empty:
        st.dataframe(
            st.session_state.gastos_data,
            use_container_width=True,
            hide_index=True
        )
        
        st.subheader("Estadísticas por Tipo de Gasto")
        
        col1, col2 = st.columns(2)
        
        with col1:
            gastos_por_tipo = st.session_state.gastos_data.groupby("Tipo de Gasto")["Monto"].sum()
            st.write("**Total por tipo de gasto:**")
            for tipo, total in gastos_por_tipo.items():
                st.write(f"• {tipo}: Lps {total:,.2f}")
        
        with col2:
            if len(st.session_state.gastos_data) > 0:
                st.write(f"**Total de registros:** {len(st.session_state.gastos_data)}")
    else:
        st.info("No hay gastos registrados todavía. Agrega tu gasto!")

st.markdown("---")

with st.container():
    st.subheader("Opciones")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Limpiar Todos los Datos", type="secondary"):
            limpiar_datos()
            st.rerun()

with st.container():
    st.subheader("Recomendaciones")
    
    if st.session_state.ingreso_mensual > 0:
        neto = st.session_state.ingreso_mensual - st.session_state.total_gastos
        
        if neto < 0:
            st.error(f"**Atención:** Tienes un déficit de Lps {abs(neto):,.2f}. Estás gastando más de lo que ingresas.")
        elif neto > 0:
            st.success(f"Excelente! Te encuentras en números positvos, Saldo Actual: Lps. {neto:,.2f}")
        else:
            st.warning("Actualmente te encuentras tus ingresos netos son 0")