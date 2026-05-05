import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import datetime

from data_generator import FatigueDataGenerator
from model import FatigueModel

st.set_page_config(
    page_title="Hidden Fatigue Monitor",
    page_icon="🧠",
    layout="wide"
)

# Initialize Session State
if 'generator' not in st.session_state:
    st.session_state.generator = FatigueDataGenerator()
    
if 'model' not in st.session_state:
    st.session_state.model = FatigueModel()
    with st.spinner("Training baseline model..."):
        train_df = st.session_state.generator.generate_training_data(2000)
        st.session_state.model.train(train_df)

if 'history' not in st.session_state:
    st.session_state.history = []

if 'run_simulation' not in st.session_state:
    st.session_state.run_simulation = False

# Sidebar Controls
with st.sidebar:
    st.title("⚙️ Controls")
    
    start_btn = st.button("Start Monitoring" if not st.session_state.run_simulation else "Stop Monitoring", use_container_width=True)
    if start_btn:
        st.session_state.run_simulation = not st.session_state.run_simulation
        
    st.markdown("---")
    st.subheader("Simulate Intervention")
    force_fatigue = st.slider("Inject Fatigue Level", 0.0, 1.0, 0.0, 0.05)
    
    st.markdown("---")
    st.caption("Live monitoring of real-time usage metrics and derived hidden fatigue patterns.")

# Main Dashboard Layout
st.title("🧠 Real-time Hidden Fatigue Detection")
st.markdown("Monitoring continuous behavioral inputs and inferring cognitive state.")

placeholder = st.empty()

# Real-time Loop
while True:
    if st.session_state.run_simulation:
        # Generate new data point
        force_val = force_fatigue if force_fatigue > 0 else None
        new_point = st.session_state.generator.generate_point(inject_fatigue=force_val)
        
        # Predict
        label, score, _ = st.session_state.model.predict(new_point)
        
        new_entry = new_point.copy()
        new_entry['pred_label'] = label
        new_entry['pred_score'] = score
        new_entry['time_str'] = datetime.datetime.fromtimestamp(new_point['timestamp']).strftime('%H:%M:%S')
        
        st.session_state.history.append(new_entry)
        
        # Keep recent history
        if len(st.session_state.history) > 60:
            st.session_state.history = st.session_state.history[-60:]

    history_df = pd.DataFrame(st.session_state.history)
    
    with placeholder.container():
        if not history_df.empty:
            latest = history_df.iloc[-1]
            score = latest['pred_score']
            label = latest['pred_label']
            
            # Layout Header Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            col1.metric("Fatigue Score", f"{score:.1f}%")
            
            # Determine color for level
            lvl_color = "normal"
            if label == "High":
                lvl_color = "inverse"
            col2.metric("Fatigue Level", label, delta=None, delta_color=lvl_color)
            
            col3.metric("Typing WPM", f"{latest['wpm']:.1f}", f"{-latest['wpm_drop']:.1f}" if latest['wpm_drop'] > 0 else "")
            col4.metric("CPU Workload", f"{latest['cpu_usage']:.1f}%", f"{latest['cpu_usage'] - 20:.1f}%")
            
            # Alerts
            if label == "High":
                st.error("🚨 **CRITICAL FATIGUE DETECTED:** Take a break immediately. Continuing work may cause errors.")
            elif label == "Medium":
                st.warning("⚠️ **ELEVATED FATIGUE:** Consider slowing down, stretching, or hydrating.")
            else:
                st.success("✅ **STABLE STATE:** User performing within optimal cognitive thresholds.")
                
            st.markdown("---")
            
            # Charts row 1
            c1, c2 = st.columns(2)
            
            with c1:
                fig1 = px.line(history_df, x='time_str', y='pred_score', title="Fatigue % Trend", markers=True, range_y=[0, 100])
                fig1.add_hrect(y0=66, y1=100, line_width=0, fillcolor="red", opacity=0.2, annotation_text="High")
                fig1.add_hrect(y0=33, y1=66, line_width=0, fillcolor="orange", opacity=0.2, annotation_text="Medium")
                fig1.add_hrect(y0=0, y1=33, line_width=0, fillcolor="green", opacity=0.2, annotation_text="Low")
                st.plotly_chart(fig1, use_container_width=True)
                
            with c2:
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(x=history_df['time_str'], y=history_df['wpm'], mode='lines', name='WPM'))
                fig2.add_trace(go.Scatter(x=history_df['time_str'], y=history_df['errors']*10, mode='lines', name='Errors x 10', line=dict(dash='dot')))
                fig2.update_layout(title="Behavioral Degradation (Typing & Errors)")
                st.plotly_chart(fig2, use_container_width=True)
                
            # Charts row 2
            c3, c4 = st.columns(2)
            
            with c3:
                fig3 = px.area(history_df, x='time_str', y='cpu_usage', title="System Metric: CPU Usage (%)", range_y=[0, 100])
                st.plotly_chart(fig3, use_container_width=True)
                
            with c4:
                fig4 = px.bar(history_df, x='time_str', y=['idle_inc', 'pause_inc', 'switch_inc'], title="Deviation Factors Over Time")
                st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("Click 'Start Monitoring' to begin the simulation.")
            
    if not st.session_state.run_simulation:
        break
        
    time.sleep(2)
