import streamlit as st
from pathlib import Path
from weather_inference_engine import WeatherInferenceSystem
from components.input_form import input_form
from components.results_display import display_results, display_proof_tree
from components.explanation_view import display_explanation

def main():
    st.set_page_config(
        page_title="Hệ thống suy diễn khí tượng",
        page_icon="🌤️",
        layout="wide"
    )

    # Initialize system
    system = WeatherInferenceSystem()
    
    # Header
    st.title("🌤️ Hệ thống suy diễn khí tượng")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Điều hướng")
        mode = st.radio(
            "Chọn chế độ suy diễn",
            ["Suy diễn tiến", "Suy diễn lùi"]
        )

    # Main content layout
    col1, col2 = st.columns([1, 1])

    # Input section
    with col1:
        st.header("📝 Dữ liệu đầu vào")
        measurements = input_form()

        # Goal selection for backward chaining
        goal = None
        if mode == "Suy diễn lùi":
            st.markdown("---")
            st.header("🎯 Chọn mục tiêu")
            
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
                "Chọn mục tiêu cần chứng minh",
                options=list(goal_options.keys()),
                format_func=lambda x: goal_options[x]
            )

    # Results section
    with col2:
        if not measurements:
            st.info("👈 Vui lòng nhập dữ liệu đầu vào để bắt đầu phân tích")
        else:
            with st.spinner("🔄 Đang xử lý dữ liệu..."):
                # Process measurements
                result = system.analyze(measurements)
                facts = set(result['initial_facts'])

                # Display initial facts
                with st.expander("📋 Các sự kiện ban đầu", expanded=False):
                    if facts:
                        cols = st.columns(2)
                        fact_list = sorted(list(facts))
                        for idx, fact in enumerate(fact_list):
                            with cols[idx % 2]:
                                st.markdown(f"✓ `{fact}`")
                    else:
                        st.warning("Không có sự kiện nào được nhận diện.")

                st.markdown("---")

                # Forward chaining mode
                if mode == "Suy diễn tiến":
                    st.header("📊 Kết quả suy diễn tiến")
                    
                    # Display derived facts
                    derived_facts = set(result['derived_facts'])
                    applied_rules = result['applied_rules']
                    display_results(derived_facts, applied_rules)

                    # Display forecast
                    st.markdown("---")
                    st.subheader("🔮 Dự báo")
                    for msg in result['forecast']:
                        st.info(msg)

                    # Display explanation
                    st.markdown("---")
                    st.header("💡 Giải thích")
                    display_explanation(applied_rules, "forward")

                # Backward chaining mode - Chạy trực tiếp khi có goal
                elif mode == "Suy diễn lùi" and goal:
                    st.header("🎯 Kết quả chứng minh")
                    
                    with st.spinner("🔄 Đang chứng minh..."):
                        # Gọi trực tiếp prove_goal như trong file engine
                        goal_result = system.prove_goal(goal, measurements)
                        
                        st.write("**Debug - Goal Result:**")
                        st.json({
                            'goal': goal_result['goal'],
                            'satisfied': goal_result['satisfied'],
                            'proof_keys': list(goal_result['proof'].keys())
                        })
                        
                        # Hiển thị kết quả tổng quan
                        if goal_result['satisfied']:
                            st.success(f"✅ **Đã chứng minh được mục tiêu:** {goal_options[goal]}")
                            st.balloons()
                        else:
                            st.error(f"❌ **Không thể chứng minh mục tiêu:** {goal_options[goal]}")
                        
                        # Hiển thị thống kê
                        col_stat1, col_stat2 = st.columns(2)
                        with col_stat1:
                            depth = goal_result['proof'].get('depth', 0)
                            st.metric("Độ sâu chứng minh", depth)
                        with col_stat2:
                            rules_used = len([r for r in str(goal_result['explanation']).split('\n') if '📋' in r])
                            st.metric("Số quy tắc sử dụng", rules_used)
                        
                        # Hiển thị cây chứng minh
                        st.markdown("---")
                        st.subheader("🌳 Cây chứng minh chi tiết")
                        with st.expander("Xem các bước chứng minh", expanded=True):
                            st.write("**Proof Object:**")
                            st.json(goal_result['proof'])
                            
                            st.write("**Cây chứng minh:**")
                            display_proof_tree(goal_result['proof'])
                            
                            if not goal_result['satisfied']:
                                st.info("💡 Gợi ý: Kiểm tra lại các dữ liệu đầu vào hoặc thử với mục tiêu khác")
                        
                        # Hiển thị giải thích text
                        st.markdown("---")
                        st.header("💡 Giải thích quá trình chứng minh")
                        with st.expander("Xem giải thích chi tiết", expanded=True):
                            st.text(goal_result['explanation'])

if __name__ == "__main__":
    main()