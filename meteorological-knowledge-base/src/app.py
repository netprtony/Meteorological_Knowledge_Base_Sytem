import streamlit as st
import sys
from pathlib import Path

# Thêm thư mục hiện tại vào path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import trực tiếp từ main.py trong cùng thư mục
from main import (
    observations_from_measurements, 
    forward_chain, 
    backward_chain,
    summarize_forecast
)
from components.input_form import input_form
from components.results_display import display_results
from components.explanation_view import display_explanation
from utils.translations import translate

def main():
    st.set_page_config(
        page_title="Hệ thống suy diễn khí tượng",
        page_icon="🌤️",
        layout="wide"
    )
    
    st.title("🌤️ " + translate("title"))
    st.markdown("---")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header(translate("navigation"))
        mode = st.radio(
            translate("select_mode"),
            [translate("forward_chain"), translate("backward_chain")]
        )
        
        st.markdown("---")
        st.markdown("### 📖 Hướng dẫn")
        st.markdown("""
        **Suy diễn tiến (Forward):**
        - Từ dữ liệu đầu vào → suy ra kết luận
        - Phù hợp để phân tích tổng quan
        
        **Suy diễn lùi (Backward):**
        - Chứng minh một mục tiêu cụ thể
        - Phù hợp để kiểm tra giả thuyết
        """)
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header(translate("input_data"))
        measurements = input_form()
    
    with col2:
        if measurements:
            # Convert measurements to facts
            st.info("🔄 Đang xử lý dữ liệu...")
            facts = observations_from_measurements(measurements)
            
            # Display initial facts
            with st.expander("📋 Các sự kiện ban đầu được nhận diện", expanded=False):
                if facts:
                    cols = st.columns(2)
                    fact_list = sorted(list(facts))
                    for idx, fact in enumerate(fact_list):
                        with cols[idx % 2]:
                            st.markdown(f"✓ `{fact}`")
                else:
                    st.warning("Không có sự kiện nào được nhận diện từ dữ liệu đầu vào.")
            
            st.markdown("---")
            
            if mode == translate("forward_chain"):
                st.header(translate("forward_results"))
                
                # Perform forward chaining
                derived_facts, applied_rules = forward_chain(facts)
                
                # Display results
                display_results(derived_facts, applied_rules)
                
                # Display forecast summary
                st.markdown("---")
                st.subheader("📊 " + translate("forecast_summary"))
                forecast = summarize_forecast(derived_facts, applied_rules)
                
                if forecast:
                    for msg in forecast:
                        st.info(msg)
                else:
                    st.success("✅ Không có cảnh báo đặc biệt.")
                
                # Display explanation
                st.markdown("---")
                st.header(translate("explanation"))
                display_explanation(applied_rules, "forward")
                
            else:  # Backward chaining
                st.header(translate("backward_results"))
                
                # Goal selection
                goal_options = {
                    'likely_rain': '🌧️ Khả năng mưa cao',
                    'thunderstorm_potential': '⛈️ Tiềm năng dông',
                    'fog_possible': '🌫️ Có thể có sương mù',
                    'snow_possible': '🌨️ Có thể có tuyết',
                    'frost_possible': '❄️ Có thể có sương giá',
                    'heat_alert': '🌡️ Cảnh báo nóng',
                    'showers_possible': '🌦️ Có thể mưa rào',
                    'possible_thunderstorms': '⛈️ Có thể có dông'
                }
                
                goal = st.selectbox(
                    translate("select_goal"),
                    options=list(goal_options.keys()),
                    format_func=lambda x: goal_options[x]
                )
                
                col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
                with col_btn1:
                    prove_button = st.button(translate("prove_goal"), type="primary", use_container_width=True)
                
                if prove_button:
                    # Perform backward chaining
                    satisfied, proof = backward_chain(goal, facts)
                    
                    # Display results
                    st.markdown("---")
                    display_results(None, None, satisfied, proof, goal)
                    
                    # Display explanation
                    st.markdown("---")
                    st.header(translate("explanation"))
                    display_explanation(proof, "backward")
        else:
            st.info("👈 Vui lòng nhập dữ liệu và nhấn nút **Phân tích** để bắt đầu.")

if __name__ == "__main__":
    main()