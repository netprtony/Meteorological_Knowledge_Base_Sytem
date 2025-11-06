"""
Hệ thống dịch thuật cho ứng dụng
"""

TRANSLATIONS = {
    # Main titles
    "title": "Hệ thống Suy diễn Tri thức Khí tượng",
    "navigation": "Điều hướng",
    "select_mode": "Chọn chế độ suy diễn",
    "forward_chain": "Suy diễn tiến (Forward Chaining)",
    "backward_chain": "Suy diễn lùi (Backward Chaining)",
    
    # Input form
    "input_data": "Nhập số liệu khí tượng",
    "pressure_section": "📊 Áp suất khí quyển",
    "temperature_section": "🌡️ Nhiệt độ",
    "humidity_wind_section": "💧 Độ ẩm & Gió",
    "cloud_time_section": "☁️ Mây & Thời gian",
    "advanced_options": "⚙️ Tùy chọn nâng cao",
    "fronts": "🌊 Các Front",
    
    # Input fields
    "pressure_hpa": "Áp suất (hPa)",
    "pressure_trend": "Xu hướng áp suất",
    "trend_steady": "Ổn định",
    "trend_falling": "Giảm",
    "trend_rising": "Tăng",
    "temp_c": "Nhiệt độ (°C)",
    "dew_point_c": "Điểm sương (°C)",
    "temp_change_6h": "Biến đổi nhiệt độ 6h (°C)",
    "humidity_pct": "Độ ẩm (%)",
    "wind_speed_mps": "Tốc độ gió (m/s)",
    "wind_dir": "Hướng gió",
    "wind_north": "Bắc",
    "wind_south": "Nam",
    "wind_east": "Đông",
    "wind_west": "Tây",
    "wind_sea": "Từ biển",
    "wind_onshore": "Vào bờ",
    "cloud_cover_pct": "Độ che phủ mây (%)",
    "time_of_day": "Thời điểm",
    "time_day": "Ban ngày",
    "time_night": "Ban đêm",
    
    # Advanced options
    "temp_gradient": "Gradient nhiệt độ (°C/100km)",
    "shear": "Wind shear (m/s/km)",
    "lift": "Lực nâng (m/s)",
    "orographic": "Nâng địa hình",
    "urban_heat_island": "Đảo nhiệt đô thị",
    "lake_effect": "Hiệu ứng hồ",
    "cold_advection": "Sự chuyển vận lạnh",
    "wind_convergence": "Gió hội tụ",
    "cold_front": "Front lạnh",
    "warm_sector": "Khu vực ấm",
    "occluded_front": "Front bị che",
    
    # Buttons
    "analyze": "🔍 Phân tích",
    "prove_goal": "🎯 Chứng minh mục tiêu",
    
    # Results
    "forward_results": "📊 Kết quả suy diễn tiến",
    "backward_results": "🎯 Kết quả suy diễn lùi",
    "analysis_complete": "✅ Phân tích hoàn tất!",
    "forecast_summary": "📋 Tóm tắt dự báo",
    "derived_facts": "📝 Các sự kiện suy ra",
    "total_facts": "Tổng số sự kiện",
    "rules_applied": "Số luật áp dụng",
    "select_goal": "Chọn mục tiêu cần chứng minh",
    "goal_proved": "✅ Đã chứng minh được mục tiêu",
    "goal_not_proved": "❌ Không chứng minh được mục tiêu",
    "proof_tree": "🌳 Cây chứng minh",
    
    # Explanation
    "explanation": "💡 Giải thích",
    "no_rules_applied": "Không có luật nào được áp dụng",
    "forward_explanation_intro": "Dưới đây là chuỗi suy diễn theo thứ tự thời gian:",
    "rule_id": "Mã luật",
    "antecedents": "Điều kiện tiên đề",
    "consequent": "Kết luận",
    "confidence": "Độ tin cậy",
    "derived": "Suy ra",
    "fact": "Sự kiện",
    "cannot_prove": "Không chứng minh được",
    "known_fact": "Sự kiện đã biết",
    "applied_rule": "Áp dụng luật",
    "subproofs": "Chứng minh con",
}

def translate(key: str) -> str:
    """Lấy bản dịch tiếng Việt cho một key"""
    return TRANSLATIONS.get(key, key)

def get_translation(key: str) -> str:
    """Alias cho hàm translate"""
    return translate(key)