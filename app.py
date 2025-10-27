import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from database import init_db, get_db, close_db, Transaccion, Presupuesto, Objetivo
from sqlalchemy import extract
from pdf_report import generar_reporte_pdf

st.set_page_config(
    page_title="Gestor de Finanzas",
    page_icon="💰",
    layout="wide"
)

init_db()

CATEGORIAS_GASTOS = ['Alimentación', 'Transporte', 'Vivienda', 'Entretenimiento', 'Salud', 'Educación', 'Servicios', 'Otros']
CATEGORIAS_INGRESOS = ['Salario', 'Freelance', 'Inversiones', 'Otros']

def agregar_transaccion(fecha, tipo, categoria, monto, descripcion):
    db = get_db()
    try:
        nueva_transaccion = Transaccion(
            fecha=fecha,
            tipo=tipo,
            categoria=categoria,
            monto=monto,
            descripcion=descripcion
        )
        db.add(nueva_transaccion)
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        st.error(f"Error al guardar: {str(e)}")
        return False
    finally:
        close_db(db)

def obtener_transacciones():
    db = get_db()
    try:
        transacciones = db.query(Transaccion).all()
        data = [{
            'id': t.id,
            'fecha': t.fecha,
            'tipo': t.tipo,
            'categoria': t.categoria,
            'monto': t.monto,
            'descripcion': t.descripcion
        } for t in transacciones]
        return data
    finally:
        close_db(db)

def borrar_todas_transacciones():
    db = get_db()
    try:
        db.query(Transaccion).delete()
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        st.error(f"Error al borrar: {str(e)}")
        return False
    finally:
        close_db(db)

def obtener_presupuestos():
    db = get_db()
    try:
        presupuestos = db.query(Presupuesto).all()
        data = [{
            'id': p.id,
            'categoria': p.categoria,
            'limite_mensual': p.limite_mensual
        } for p in presupuestos]
        return data
    finally:
        close_db(db)

def guardar_presupuesto(categoria, limite_mensual):
    db = get_db()
    try:
        presupuesto_existente = db.query(Presupuesto).filter_by(categoria=categoria).first()
        if presupuesto_existente:
            presupuesto_existente.limite_mensual = limite_mensual
        else:
            nuevo_presupuesto = Presupuesto(categoria=categoria, limite_mensual=limite_mensual)
            db.add(nuevo_presupuesto)
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        st.error(f"Error al guardar presupuesto: {str(e)}")
        return False
    finally:
        close_db(db)

def obtener_objetivos():
    db = get_db()
    try:
        objetivos = db.query(Objetivo).all()
        data = [{
            'id': o.id,
            'nombre': o.nombre,
            'monto_objetivo': o.monto_objetivo,
            'monto_actual': o.monto_actual,
            'fecha_limite': o.fecha_limite,
            'completado': o.completado
        } for o in objetivos]
        return data
    finally:
        close_db(db)

def guardar_objetivo(nombre, monto_objetivo, fecha_limite=None):
    db = get_db()
    try:
        nuevo_objetivo = Objetivo(
            nombre=nombre,
            monto_objetivo=monto_objetivo,
            monto_actual=0.0,
            fecha_limite=fecha_limite,
            completado='No'
        )
        db.add(nuevo_objetivo)
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        st.error(f"Error al guardar objetivo: {str(e)}")
        return False
    finally:
        close_db(db)

def actualizar_objetivo(objetivo_id, monto_aporte):
    db = get_db()
    try:
        objetivo = db.query(Objetivo).filter_by(id=objetivo_id).first()
        if objetivo:
            objetivo.monto_actual += monto_aporte
            if objetivo.monto_actual >= objetivo.monto_objetivo:
                objetivo.completado = 'Sí'
            db.commit()
            return True
        return False
    except Exception as e:
        db.rollback()
        st.error(f"Error al actualizar objetivo: {str(e)}")
        return False
    finally:
        close_db(db)

st.title("💰 Gestor de Finanzas Personales")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Dashboard", 
    "➕ Nueva Transacción", 
    "📋 Historial",
    "💵 Presupuestos",
    "🎯 Objetivos",
    "📈 Análisis"
])

with tab2:
    st.header("Agregar Nueva Transacción")
    
    col1, col2 = st.columns(2)
    
    with col1:
        tipo_transaccion = st.selectbox("Tipo de Transacción", ["Gasto", "Ingreso"])
        
        if tipo_transaccion == "Gasto":
            categoria = st.selectbox("Categoría", CATEGORIAS_GASTOS)
        else:
            categoria = st.selectbox("Categoría", CATEGORIAS_INGRESOS)
        
        monto = st.number_input("Monto ($)", min_value=0.01, step=0.01, format="%.2f")
    
    with col2:
        fecha = st.date_input("Fecha", datetime.now())
        descripcion = st.text_input("Descripción", placeholder="Ej: Compra en el supermercado")
    
    if st.button("💾 Guardar Transacción", use_container_width=True):
        if monto > 0:
            if agregar_transaccion(fecha, tipo_transaccion, categoria, monto, descripcion):
                st.success(f"✅ {tipo_transaccion} de ${monto:.2f} guardado correctamente")
                st.rerun()
        else:
            st.error("⚠️ El monto debe ser mayor a 0")

with tab1:
    transacciones = obtener_transacciones()
    
    if len(transacciones) == 0:
        st.info("👋 No hay transacciones registradas. Agrega tu primera transacción en la pestaña 'Nueva Transacción'.")
    else:
        df = pd.DataFrame(transacciones)
        df['fecha'] = pd.to_datetime(df['fecha'])
        
        st.header("Resumen Financiero")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_ingresos = df[df['tipo'] == 'Ingreso']['monto'].sum()
        total_gastos = df[df['tipo'] == 'Gasto']['monto'].sum()
        balance = total_ingresos - total_gastos
        
        with col1:
            st.metric("💵 Total Ingresos", f"${total_ingresos:,.2f}")
        
        with col2:
            st.metric("💸 Total Gastos", f"${total_gastos:,.2f}")
        
        with col3:
            st.metric("💰 Balance", f"${balance:,.2f}", delta=f"{balance:,.2f}")
        
        with col4:
            if total_ingresos > 0:
                porcentaje_gastado = (total_gastos / total_ingresos) * 100
                st.metric("📊 % Gastado", f"{porcentaje_gastado:.1f}%")
            else:
                st.metric("📊 % Gastado", "0%")
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Gastos por Categoría")
            gastos_df = df[df['tipo'] == 'Gasto'].groupby('categoria')['monto'].sum().reset_index()
            
            if len(gastos_df) > 0:
                fig_bar = px.bar(
                    gastos_df,
                    x='categoria',
                    y='monto',
                    labels={'categoria': 'Categoría', 'monto': 'Monto ($)'},
                    color='monto',
                    color_continuous_scale='Reds'
                )
                fig_bar.update_layout(showlegend=False, height=350)
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("No hay gastos registrados")
        
        with col2:
            st.subheader("🥧 Distribución de Gastos")
            if len(gastos_df) > 0:
                fig_pie = px.pie(
                    gastos_df,
                    values='monto',
                    names='categoria',
                    hole=0.4
                )
                fig_pie.update_layout(height=350)
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No hay gastos registrados")
        
        st.markdown("---")
        st.subheader("📉 Evolución Temporal de Ingresos y Gastos")
        
        df_temporal = df.copy()
        df_temporal = df_temporal.sort_values('fecha')
        
        ingresos_por_fecha = df_temporal[df_temporal['tipo'] == 'Ingreso'].groupby('fecha')['monto'].sum().reset_index()
        gastos_por_fecha = df_temporal[df_temporal['tipo'] == 'Gasto'].groupby('fecha')['monto'].sum().reset_index()
        
        fig_line = go.Figure()
        
        if len(ingresos_por_fecha) > 0:
            fig_line.add_trace(go.Scatter(
                x=ingresos_por_fecha['fecha'],
                y=ingresos_por_fecha['monto'],
                mode='lines+markers',
                name='Ingresos',
                line=dict(color='green', width=3),
                marker=dict(size=8)
            ))
        
        if len(gastos_por_fecha) > 0:
            fig_line.add_trace(go.Scatter(
                x=gastos_por_fecha['fecha'],
                y=gastos_por_fecha['monto'],
                mode='lines+markers',
                name='Gastos',
                line=dict(color='red', width=3),
                marker=dict(size=8)
            ))
        
        fig_line.update_layout(
            xaxis_title='Fecha',
            yaxis_title='Monto ($)',
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig_line, use_container_width=True)

with tab3:
    st.header("Historial de Transacciones")
    
    transacciones = obtener_transacciones()
    
    if len(transacciones) == 0:
        st.info("👋 No hay transacciones registradas.")
    else:
        df = pd.DataFrame(transacciones)
        df['fecha'] = pd.to_datetime(df['fecha'])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filtro_tipo = st.multiselect(
                "Filtrar por Tipo",
                options=['Gasto', 'Ingreso'],
                default=['Gasto', 'Ingreso']
            )
        
        with col2:
            todas_categorias = df['categoria'].unique().tolist()
            filtro_categoria = st.multiselect(
                "Filtrar por Categoría",
                options=todas_categorias,
                default=todas_categorias
            )
        
        with col3:
            fecha_min = df['fecha'].min().date()
            fecha_max = df['fecha'].max().date()
            fecha_inicio = st.date_input("Desde", fecha_min, min_value=fecha_min, max_value=fecha_max)
            fecha_fin = st.date_input("Hasta", fecha_max, min_value=fecha_min, max_value=fecha_max)
        
        df_filtrado = df[
            (df['tipo'].isin(filtro_tipo)) &
            (df['categoria'].isin(filtro_categoria)) &
            (df['fecha'].dt.date >= fecha_inicio) &
            (df['fecha'].dt.date <= fecha_fin)
        ].copy()
        
        df_filtrado = df_filtrado.sort_values('fecha', ascending=False)
        
        st.markdown(f"**Mostrando {len(df_filtrado)} de {len(df)} transacciones**")
        
        df_display = df_filtrado.copy()
        df_display['fecha'] = df_display['fecha'].dt.strftime('%Y-%m-%d')
        df_display['monto'] = df_display['monto'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(
            df_display[['fecha', 'tipo', 'categoria', 'monto', 'descripcion']],
            use_container_width=True,
            hide_index=True,
            column_config={
                'fecha': st.column_config.TextColumn('Fecha'),
                'tipo': st.column_config.TextColumn('Tipo'),
                'categoria': st.column_config.TextColumn('Categoría'),
                'monto': st.column_config.TextColumn('Monto'),
                'descripcion': st.column_config.TextColumn('Descripción')
            }
        )
        
        st.markdown("---")
        
        col1, col2, col3, col4 = st.columns([1, 2, 2, 1])
        
        with col2:
            csv_data = df_filtrado[['fecha', 'tipo', 'categoria', 'monto', 'descripcion']].to_csv(index=False)
            st.download_button(
                label="📥 Exportar a CSV",
                data=csv_data,
                file_name=f"transacciones_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col3:
            pdf_buffer = generar_reporte_pdf(df_filtrado)
            st.download_button(
                label="📄 Exportar a PDF",
                data=pdf_buffer,
                file_name=f"reporte_financiero_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        
        with col4:
            if st.button("🗑️ Borrar Todas", use_container_width=True):
                if borrar_todas_transacciones():
                    st.success("Transacciones eliminadas")
                    st.rerun()

with tab4:
    st.header("💵 Presupuestos Mensuales por Categoría")
    
    st.subheader("Configurar Presupuestos")
    
    col1, col2 = st.columns(2)
    
    with col1:
        categoria_presupuesto = st.selectbox("Categoría de Gasto", CATEGORIAS_GASTOS, key="presupuesto_categoria")
        limite_presupuesto = st.number_input("Límite Mensual ($)", min_value=0.01, step=10.0, format="%.2f")
    
    with col2:
        st.write("")
        st.write("")
        if st.button("💾 Guardar Presupuesto", use_container_width=True):
            if guardar_presupuesto(categoria_presupuesto, limite_presupuesto):
                st.success(f"✅ Presupuesto guardado: {categoria_presupuesto} - ${limite_presupuesto:.2f}")
                st.rerun()
    
    st.markdown("---")
    st.subheader("Estado de Presupuestos del Mes Actual")
    
    presupuestos = obtener_presupuestos()
    transacciones = obtener_transacciones()
    
    if len(presupuestos) > 0 and len(transacciones) > 0:
        df_trans = pd.DataFrame(transacciones)
        df_trans['fecha'] = pd.to_datetime(df_trans['fecha'])
        
        mes_actual = datetime.now().month
        año_actual = datetime.now().year
        
        gastos_mes_actual = df_trans[
            (df_trans['tipo'] == 'Gasto') & 
            (df_trans['fecha'].dt.month == mes_actual) & 
            (df_trans['fecha'].dt.year == año_actual)
        ]
        
        if len(gastos_mes_actual) > 0:
            gastos_por_categoria = gastos_mes_actual.groupby('categoria')['monto'].sum().to_dict()
        else:
            gastos_por_categoria = {}
        
        for presupuesto in presupuestos:
            categoria = presupuesto['categoria']
            limite = presupuesto['limite_mensual']
            gastado = gastos_por_categoria.get(categoria, 0)
            porcentaje = (gastado / limite * 100) if limite > 0 else 0
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**{categoria}**")
                st.progress(min(porcentaje / 100, 1.0))
            
            with col2:
                st.metric("Gastado", f"${gastado:,.2f}")
            
            with col3:
                st.metric("Límite", f"${limite:,.2f}")
            
            if porcentaje >= 100:
                st.error(f"⚠️ Has excedido el presupuesto de {categoria} en ${gastado - limite:.2f}")
            elif porcentaje >= 80:
                st.warning(f"⚠️ Estás cerca del límite de {categoria} ({porcentaje:.1f}%)")
            
            st.markdown("---")
    elif len(presupuestos) > 0:
        st.info("Tienes presupuestos configurados pero no hay transacciones este mes.")
    else:
        st.info("No hay presupuestos configurados. Crea tu primer presupuesto arriba.")

with tab5:
    st.header("🎯 Objetivos Financieros")
    
    st.subheader("Crear Nuevo Objetivo")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        nombre_objetivo = st.text_input("Nombre del Objetivo", placeholder="Ej: Vacaciones 2025")
    
    with col2:
        monto_objetivo = st.number_input("Monto Objetivo ($)", min_value=0.01, step=100.0, format="%.2f")
    
    with col3:
        usar_fecha_limite = st.checkbox("¿Establecer fecha límite?", value=False)
        if usar_fecha_limite:
            fecha_limite_obj = st.date_input("Fecha Límite", value=datetime.now().date())
        else:
            fecha_limite_obj = None
    
    if st.button("💾 Crear Objetivo", use_container_width=True):
        if nombre_objetivo and monto_objetivo > 0:
            if guardar_objetivo(nombre_objetivo, monto_objetivo, fecha_limite_obj):
                st.success(f"✅ Objetivo '{nombre_objetivo}' creado")
                st.rerun()
        else:
            st.error("⚠️ Completa el nombre y el monto del objetivo")
    
    st.markdown("---")
    st.subheader("Mis Objetivos")
    
    objetivos = obtener_objetivos()
    
    if len(objetivos) > 0:
        for objetivo in objetivos:
            porcentaje_completado = (objetivo['monto_actual'] / objetivo['monto_objetivo'] * 100) if objetivo['monto_objetivo'] > 0 else 0
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                if objetivo['completado'] == 'Sí':
                    st.success(f"✅ **{objetivo['nombre']}** - ¡Objetivo Completado!")
                else:
                    st.write(f"**{objetivo['nombre']}**")
                
                st.progress(min(porcentaje_completado / 100, 1.0))
                
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Ahorrado", f"${objetivo['monto_actual']:,.2f}")
                with col_b:
                    st.metric("Objetivo", f"${objetivo['monto_objetivo']:,.2f}")
                with col_c:
                    faltante = max(0, objetivo['monto_objetivo'] - objetivo['monto_actual'])
                    st.metric("Faltante", f"${faltante:,.2f}")
            
            with col2:
                if objetivo['completado'] == 'No':
                    monto_aporte = st.number_input(
                        "Aporte ($)", 
                        min_value=0.01, 
                        step=10.0, 
                        key=f"aporte_{objetivo['id']}"
                    )
                    if st.button("➕ Aportar", key=f"btn_{objetivo['id']}"):
                        if actualizar_objetivo(objetivo['id'], monto_aporte):
                            st.success(f"✅ Aporte registrado")
                            st.rerun()
            
            if objetivo['fecha_limite']:
                st.caption(f"📅 Fecha límite: {objetivo['fecha_limite']}")
            
            st.markdown("---")
    else:
        st.info("No hay objetivos creados. Crea tu primer objetivo arriba.")

with tab6:
    st.header("📈 Análisis Comparativo")
    
    transacciones = obtener_transacciones()
    
    if len(transacciones) == 0:
        st.info("No hay suficientes datos para análisis.")
    else:
        df = pd.DataFrame(transacciones)
        df['fecha'] = pd.to_datetime(df['fecha'])
        df['mes'] = df['fecha'].dt.to_period('M')
        df['mes_str'] = df['fecha'].dt.strftime('%Y-%m')
        
        st.subheader("Comparación Mensual de Gastos e Ingresos")
        
        gastos_mensuales = df[df['tipo'] == 'Gasto'].groupby('mes_str')['monto'].sum().reset_index()
        ingresos_mensuales = df[df['tipo'] == 'Ingreso'].groupby('mes_str')['monto'].sum().reset_index()
        
        fig_comparativo = go.Figure()
        
        if len(gastos_mensuales) > 0:
            fig_comparativo.add_trace(go.Bar(
                x=gastos_mensuales['mes_str'],
                y=gastos_mensuales['monto'],
                name='Gastos',
                marker_color='red'
            ))
        
        if len(ingresos_mensuales) > 0:
            fig_comparativo.add_trace(go.Bar(
                x=ingresos_mensuales['mes_str'],
                y=ingresos_mensuales['monto'],
                name='Ingresos',
                marker_color='green'
            ))
        
        fig_comparativo.update_layout(
            barmode='group',
            xaxis_title='Mes',
            yaxis_title='Monto ($)',
            height=400
        )
        
        st.plotly_chart(fig_comparativo, use_container_width=True)
        
        st.markdown("---")
        st.subheader("Gastos por Categoría - Comparación Mensual")
        
        meses_disponibles = sorted(df['mes_str'].unique())
        
        if len(meses_disponibles) >= 2:
            col1, col2 = st.columns(2)
            
            with col1:
                mes_1 = st.selectbox("Primer Mes", meses_disponibles, index=0)
            
            with col2:
                mes_2 = st.selectbox("Segundo Mes", meses_disponibles, index=min(1, len(meses_disponibles)-1))
            
            gastos_mes_1 = df[(df['tipo'] == 'Gasto') & (df['mes_str'] == mes_1)].groupby('categoria')['monto'].sum()
            gastos_mes_2 = df[(df['tipo'] == 'Gasto') & (df['mes_str'] == mes_2)].groupby('categoria')['monto'].sum()
            
            comparacion_df = pd.DataFrame({
                mes_1: gastos_mes_1,
                mes_2: gastos_mes_2
            }).fillna(0)
            
            comparacion_df['diferencia'] = comparacion_df[mes_2] - comparacion_df[mes_1]
            comparacion_df['cambio_%'] = ((comparacion_df[mes_2] - comparacion_df[mes_1]) / comparacion_df[mes_1] * 100).replace([float('inf'), -float('inf')], 0).fillna(0)
            
            st.dataframe(
                comparacion_df.style.format({
                    mes_1: "${:,.2f}",
                    mes_2: "${:,.2f}",
                    'diferencia': "${:,.2f}",
                    'cambio_%': "{:.1f}%"
                }),
                use_container_width=True
            )
            
            st.markdown("---")
            st.subheader("Predicción de Gastos (Basado en Promedio)")
            
            promedio_gastos = df[df['tipo'] == 'Gasto'].groupby('mes_str')['monto'].sum().mean()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Promedio Mensual de Gastos", f"${promedio_gastos:,.2f}")
            
            with col2:
                mes_actual = datetime.now().month
                año_actual = datetime.now().year
                gastos_mes_actual = df[
                    (df['tipo'] == 'Gasto') & 
                    (df['fecha'].dt.month == mes_actual) & 
                    (df['fecha'].dt.year == año_actual)
                ]['monto'].sum()
                
                diferencia_promedio = gastos_mes_actual - promedio_gastos
                st.metric(
                    "Gastos del Mes Actual", 
                    f"${gastos_mes_actual:,.2f}",
                    delta=f"${diferencia_promedio:,.2f}",
                    delta_color="inverse"
                )
        else:
            st.info("Necesitas datos de al menos 2 meses para comparar.")

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.9em;'>
        💰 Gestor de Finanzas Personales | Desarrollado con Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
