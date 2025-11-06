from typing import Dict, Any
import streamlit as st
from utils.translations import get_translation as translate

def input_form() -> Dict[str, Any]:
    st.header("Nhập Thông Tin Khí Tượng")
    
    measurements = {}
    
    # Áp suất
    st.subheader(translate("pressure_section"))
    col1, col2 = st.columns(2)
    with col1:
        measurements['pressure_hpa'] = st.number_input(
            translate("pressure_hpa"), 
            min_value=950.0, 
            max_value=1050.0, 
            value=1002.0,
            step=1.0
        )
    with col2:
        measurements['pressure_trend'] = st.selectbox(
            translate("pressure_trend"),
            ['steady', 'falling', 'rising'],
            index=['steady', 'falling', 'rising'].index('falling'),
            format_func=lambda x: translate(f"trend_{x}"),
        )
    
    # Nhiệt độ
    st.subheader(translate("temperature_section"))
    col1, col2, col3 = st.columns(3)
    with col1:
        measurements['temp_c'] = st.number_input(
            translate("temp_c"),
            min_value=-50.0,
            max_value=50.0,
            value=25.0,
            step=0.5
        )
    with col2:
        measurements['dew_point_c'] = st.number_input(
            translate("dew_point_c"),
            min_value=-50.0,
            max_value=50.0,
            value=22.0,
            step=0.5
        )
    with col3:
        measurements['temp_change_6h'] = st.number_input(
            translate("temp_change_6h"),
            min_value=-20.0,
            max_value=20.0,
            value=-3.0,
            step=0.5
        )
    
    # Độ ẩm và gió
    st.subheader(translate("humidity_wind_section"))
    col1, col2 = st.columns(2)
    with col1:
        measurements['humidity_pct'] = st.slider(
            translate("humidity_pct"),
            min_value=0,
            max_value=100,
            value=85
        )
    with col2:
        measurements['wind_speed_mps'] = st.number_input(
            translate("wind_speed_mps"),
            min_value=0.0,
            max_value=50.0,
            value=5.0,
            step=0.5
        )
    
    measurements['wind_dir'] = st.selectbox(
        translate("wind_dir"),
        ['north', 'south', 'east', 'west', 'sea', 'onshore'],
        index=['north', 'south', 'east', 'west', 'sea', 'onshore'].index('sea'),
        format_func=lambda x: translate(f"wind_{x}")
    )
    
    # Mây và thời gian
    st.subheader(translate("cloud_time_section"))
    col1, col2 = st.columns(2)
    with col1:
        measurements['cloud_cover_pct'] = st.slider(
            translate("cloud_cover_pct"),
            min_value=0,
            max_value=100,
            value=60
        )
    with col2:
        measurements['time_of_day'] = st.radio(
            translate("time_of_day"),
            ['day', 'night'],
            index=['day', 'night'].index('day'),
            format_func=lambda x: translate(f"time_{x}")
        )
    
    # Các yếu tố bổ sung
    with st.expander(translate("advanced_options")):
        col1, col2 = st.columns(2)
        with col1:
            measurements['temp_gradient'] = st.number_input(
                translate("temp_gradient"),
                min_value=0.0,
                max_value=20.0,
                value=0.0,
                step=0.5
            )
            measurements['shear'] = st.number_input(
                translate("shear"),
                min_value=0.0,
                max_value=50.0,
                value=0.0,
                step=1.0
            )
            measurements['lift'] = st.number_input(
                translate("lift"),
                min_value=0.0,
                max_value=5.0,
                value=1.2,
                step=0.1
            )
        
        with col2:
            measurements['orographic'] = st.checkbox(translate("orographic"))
            measurements['urban_heat_island'] = st.checkbox(translate("urban_heat_island"))
            measurements['lake_effect'] = st.checkbox(translate("lake_effect"))
            measurements['cold_advection'] = st.checkbox(translate("cold_advection"))
            measurements['wind_convergence'] = st.checkbox(translate("wind_convergence"))
    
    # Các front
    with st.expander(translate("fronts")):
        measurements['cold_front'] = st.checkbox(translate("cold_front"))
        measurements['warm_sector'] = st.checkbox(translate("warm_sector"))
        measurements['occluded_front'] = st.checkbox(translate("occluded_front"))
    
    return measurements if st.button(translate("analyze"), type="primary") else None