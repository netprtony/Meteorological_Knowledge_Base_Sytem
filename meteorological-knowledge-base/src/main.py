"""
Meteorological Knowledge Base + Inference Engine
- Knowledge base: 60+ IF-THEN rules (simple meteorological heuristics)
- Forward chaining (data-driven) and Backward chaining (goal-driven)
- Explanation module: returns chain of rules/facts leading to conclusions
"""
from typing import List, Dict, Any, Tuple, Set
from collections import deque

# ------------------------
# Data structures
# ------------------------
class Rule:
    def __init__(self, id: str, antecedents: List[str], consequent: str, prob: float = 1.0, note: str = ""):
        self.id = id
        self.antecedents = antecedents
        self.consequent = consequent
        self.prob = prob
        self.note = note

    def __repr__(self):
        return f"Rule({self.id}: IF {' AND '.join(self.antecedents)} THEN {self.consequent} [p={self.prob}])"

# ------------------------
# Knowledge base (60+ rules)
# ------------------------
KB: List[Rule] = []

def add(id, ants, cons, prob=1.0, note=""):
    KB.append(Rule(id, ants, cons, prob, note))

# Basic pressure/temperature/humidity rules
add('R01', ['pressure_low'], 'air_converging', 0.9, 'Áp suất thấp thường gây ra sự hội tụ không khí')
add('R02', ['pressure_high'], 'stable_air', 0.9, 'Áp suất cao → điều kiện ổn định hơn')
add('R03', ['pressure_falling'], 'approaching_low_pressure', 0.85, 'Áp suất giảm cho thấy hệ thống áp suất thấp đang đến gần')
add('R04', ['pressure_rising'], 'approaching_high_pressure', 0.85, 'Áp suất tăng cho thấy hệ áp suất cao đang đến gần')

add('R05', ['humidity_high'], 'moist_boundary_layer', 0.9, 'Độ ẩm cao tạo lớp biên ẩm')
add('R06', ['dew_point_high'], 'moist_near_surface', 0.9, 'Điểm sương cao = ẩm gần bề mặt')
add('R07', ['temp_drop_rapid'], 'instability_increase', 0.85, 'Nhiệt độ giảm nhanh tăng độ bất ổn')
add('R08', ['temp_gradient_strong'], 'front_present', 0.8, 'Gradient nhiệt độ mạnh = có front')

# Fronts and precipitation
add('R09', ['front_present', 'moist_boundary_layer'], 'front_precip_potential', 0.9, 'Front + ẩm = khả năng mưa')
add('R10', ['approaching_low_pressure', 'moist_boundary_layer'], 'increased_rain_chance', 0.85, 'Áp thấp đến + ẩm = tăng khả năng mưa')
add('R11', ['air_converging', 'moist_near_surface'], 'cloud_development', 0.9, 'Không khí hội tụ + ẩm = phát triển mây')
add('R12', ['cloud_development', 'instability_increase'], 'showers_possible', 0.9, 'Mây phát triển + bất ổn = có thể mưa rào')
add('R13', ['cloud_development', 'lift_strong'], 'thunderstorm_potential', 0.9, 'Mây + lực nâng mạnh = tiềm năng dông')

# Wind-related
add('R14', ['wind_from_sea', 'moist_boundary_layer'], 'sea_breeze_moist', 0.8, 'Gió biển + ẩm = gió biển ẩm')
add('R15', ['sea_breeze_moist', 'instability_increase'], 'afternoon_showers_likely', 0.85, 'Gió biển ẩm + bất ổn = mưa chiều')
add('R16', ['gusty_winds', 'pressure_falling'], 'front_approaching', 0.8, 'Gió giật + áp suất giảm = front đang đến')
add('R17', ['wind_convergence'], 'lift_present', 0.85, 'Gió hội tụ = có lực nâng')
add('R18', ['lift_present', 'moist_boundary_layer'], 'cloud_development', 0.9, 'Lực nâng + ẩm = phát triển mây')

# Temperature extremes
add('R19', ['high_temp', 'high_humidity'], 'heat_index_high', 0.9, 'Nhiệt độ cao + độ ẩm cao = chỉ số nhiệt cao')
add('R20', ['low_temp', 'dew_point_near_temp'], 'frost_risk', 0.9, 'Nhiệt độ thấp + điểm sương gần = nguy cơ sương giá')
add('R21', ['clear_night', 'low_temp'], 'radiational_cooling', 0.85, 'Đêm quang đãng + nhiệt độ thấp = bức xạ làm lạnh')
add('R22', ['radiational_cooling', 'dew_point_low'], 'frost_possible', 0.8, 'Bức xạ làm lạnh + điểm sương thấp = có thể sương giá')

# Fog and visibility
add('R23', ['calm_winds', 'high_humidity', 'cooling_night'], 'fog_possible', 0.9, 'Gió yên + ẩm cao + đêm lạnh = có thể sương mù')
add('R24', ['fog_possible', 'dense_moist_layer'], 'dense_fog', 0.85, 'Có sương mù + lớp ẩm dày = sương mù dày đặc')
add('R25', ['moist_near_surface', 'cooling_night'], 'low_cloud_or_fog', 0.9, 'Ẩm gần mặt + đêm lạnh = mây thấp/sương mù')

# Thunderstorm / severe
add('R26', ['instability_increase', 'shear_moderate'], 'supercell_potential', 0.5, 'Bất ổn + wind shear = tiềm năng supercell')
add('R27', ['instability_increase', 'lift_strong', 'moist_boundary_layer'], 'severe_thunderstorm_possible', 0.85, 'Bất ổn + lực nâng + ẩm = dông mạnh')
add('R28', ['severe_thunderstorm_possible', 'gusty_winds'], 'damaging_wind_risk', 0.8, 'Dông mạnh + gió giật = nguy cơ gió phá hoại')
add('R29', ['severe_thunderstorm_possible', 'large_hail_indicators'], 'hail_possible', 0.75, 'Dông mạnh + chỉ báo mưa đá = có thể mưa đá')

# Snow / freezing precipitation
add('R30', ['temp_at_surface_below_0', 'moist_boundary_layer'], 'snow_possible', 0.9, 'Nhiệt độ <0°C + ẩm = có thể tuyết')
add('R31', ['temp_profile_warm_above_cold_below', 'moist_boundary_layer'], 'freezing_rain_possible', 0.85, 'Profile nhiệt đặc biệt = mưa đóng băng')
add('R32', ['cold_advection', 'moist_boundary_layer'], 'wintry_mixing_possible', 0.8, 'Chuyển vận lạnh + ẩm = trộn mùa đông')

# Cyclogenesis / tropical
add('R33', ['sea_surface_temp_high', 'low_pressure'], 'tropical_development_potential', 0.6, 'Nhiệt độ mặt biển cao + áp thấp = phát triển nhiệt đới')
add('R34', ['tropical_development_potential', 'low_shear'], 'tropical_cyclone_possible', 0.6, 'Phát triển nhiệt đới + shear thấp = xoáy nhiệt đới')

# Local effects
add('R35', ['orographic_lift', 'moist_boundary_layer'], 'mountain_precip_enhanced', 0.9, 'Nâng địa hình + ẩm = mưa núi tăng')
add('R36', ['urban_heat_island', 'night'], 'temp_min_elevated', 0.8, 'Đảo nhiệt đô thị + đêm = nhiệt độ tối thiểu cao')
add('R37', ['lake_effect_fetch', 'cold_air_over_warm_water'], 'lake_effect_snow_possible', 0.9, 'Hiệu ứng hồ = tuyết hiệu ứng hồ')

# Diurnal cycles
add('R38', ['solar_heating', 'moist_boundary_layer'], 'daytime_instability', 0.9, 'Nắng + ẩm = bất ổn ban ngày')
add('R39', ['daytime_instability', 'sea_breeze_moist'], 'afternoon_scattered_showers', 0.85, 'Bất ổn ban ngày + gió biển = mưa rào chiều')

# Combined heuristics
add('R40', ['increased_rain_chance'], 'likely_rain', 0.8, 'Tăng khả năng mưa = có thể mưa')
add('R41', ['showers_possible'], 'possible_showers', 0.9, 'Có thể mưa rào')
add('R42', ['thunderstorm_potential'], 'possible_thunderstorms', 0.85, 'Tiềm năng dông = có thể dông')
add('R43', ['afternoon_showers_likely'], 'likely_afternoon_showers', 0.9, 'Có thể mưa chiều')
add('R44', ['dense_fog'], 'reduced_visibility', 0.95, 'Sương mù dày = giảm tầm nhìn')
add('R45', ['heat_index_high'], 'heat_alert', 0.9, 'Chỉ số nhiệt cao = cảnh báo nóng')
add('R46', ['frost_possible'], 'frost_alert', 0.85, 'Có thể sương giá = cảnh báo sương giá')
add('R47', ['snow_possible'], 'snow_alert', 0.9, 'Có thể tuyết = cảnh báo tuyết')
add('R48', ['hail_possible'], 'hail_alert', 0.8, 'Có thể mưa đá = cảnh báo mưa đá')
add('R49', ['damaging_wind_risk'], 'wind_alert', 0.85, 'Nguy cơ gió = cảnh báo gió')
add('R50', ['tropical_cyclone_possible'], 'tropical_cyclone_alert', 0.7, 'Có thể xoáy nhiệt đới = cảnh báo bão')

# Additional linking rules
add('R51', ['approaching_low_pressure', 'wind_from_sea'], 'moist_onshore_flow', 0.85, 'Áp thấp đến + gió biển = luồng ẩm từ biển')
add('R52', ['moist_onshore_flow', 'front_present'], 'front_precip_potential', 0.9, 'Luồng ẩm + front = khả năng mưa front')
add('R53', ['moist_onshore_flow', 'lift_present'], 'cloud_development', 0.9, 'Luồng ẩm + lực nâng = phát triển mây')
add('R54', ['cloud_development', 'stable_air'], 'stratus_layer_likely', 0.8, 'Phát triển mây + không khí ổn định = tầng stratus')
add('R55', ['stratus_layer_likely', 'cooling_night'], 'fog_possible', 0.85, 'Tầng stratus + đêm lạnh = có thể sương mù')
add('R56', ['clear_sky', 'calm_winds', 'night'], 'cooling_night', 0.9, 'Trời quang + gió yên + đêm = đêm lạnh')
add('R57', ['warm_sector', 'moist_boundary_layer'], 'showers_possible', 0.8, 'Khu vực ấm + ẩm = có thể mưa rào')
add('R58', ['cold_front', 'moist_boundary_layer'], 'convective_precip_likely', 0.85, 'Front lạnh + ẩm = mưa đối lưu')
add('R59', ['occluded_front', 'moist_boundary_layer'], 'widespread_precip_likely', 0.9, 'Front bị che + ẩm = mưa rộng')
add('R60', ['pressure_falling', 'humidity_high', 'temp_drop_rapid'], 'rapid_weather_change', 0.9, 'Áp suất giảm + ẩm cao + nhiệt độ giảm = thời tiết thay đổi nhanh')

# ------------------------
# Utility functions
# ------------------------
def observations_from_measurements(meas: Dict[str, Any]) -> Set[str]:
    """Chuyển đổi số đo khí tượng thành các sự kiện nguyên tử."""
    facts = set()
    
    # Áp suất
    p = meas.get('pressure_hpa')
    if p is not None:
        if p < 1005:
            facts.add('pressure_low')
            facts.add('low_pressure')
        elif p > 1020:
            facts.add('pressure_high')
    
    trend = meas.get('pressure_trend')
    if trend == 'falling':
        facts.add('pressure_falling')
    elif trend == 'rising':
        facts.add('pressure_rising')

    # Nhiệt độ
    temp = meas.get('temp_c')
    dew = meas.get('dew_point_c')
    if temp is not None:
        if temp >= 30:
            facts.add('high_temp')
        if temp <= 0:
            facts.add('low_temp')
            facts.add('temp_at_surface_below_0')
    
    if dew is not None and temp is not None:
        if dew >= 18:
            facts.add('dew_point_high')
        if dew <= 0:
            facts.add('dew_point_low')
        if abs(temp - dew) <= 1.5:
            facts.add('dew_point_near_temp')
    
    # Độ ẩm
    hum = meas.get('humidity_pct')
    if hum is not None:
        if hum >= 75:
            facts.add('humidity_high')
            facts.add('high_humidity')
        if hum <= 30:
            facts.add('humidity_low')

    # Gió
    wind = meas.get('wind_speed_mps', 0)
    wdir = meas.get('wind_dir')
    if wind >= 10:
        facts.add('gusty_winds')
    if wind <= 2:
        facts.add('calm_winds')
    if wdir in ('sea', 'onshore'):
        facts.add('wind_from_sea')
    if meas.get('wind_convergence'):
        facts.add('wind_convergence')

    # Mây
    cloud = meas.get('cloud_cover_pct')
    if cloud is not None:
        if cloud >= 70:
            facts.add('cloud_development')
        if cloud <= 10:
            facts.add('clear_sky')

    # Nhiệt độ mặt biển
    sst = meas.get('sea_surface_temp_c')
    if sst and sst >= 28:
        facts.add('sea_surface_temp_high')

    # Thời gian trong ngày
    if meas.get('time_of_day') == 'day':
        facts.add('day')
        if cloud is None or cloud < 50:
            facts.add('solar_heating')
    else:
        facts.add('night')
        if cloud is None or cloud < 30:
            facts.add('clear_night')
        if wind <= 2 and (hum is not None and hum >= 80):
            facts.add('cooling_night')

    # Các yếu tố dẫn xuất
    if meas.get('temp_change_6h', 0) <= -2:
        facts.add('temp_drop_rapid')
    if meas.get('temp_gradient', 0) >= 6:
        facts.add('temp_gradient_strong')
    
    # Wind shear
    shear_val = meas.get('shear', 0)
    if shear_val >= 20:
        facts.add('shear_strong')
    elif shear_val >= 10:
        facts.add('shear_moderate')
    elif shear_val < 5:
        facts.add('low_shear')
    
    # Lực nâng
    if meas.get('lift') and meas.get('lift') >= 1.0:
        facts.add('lift_strong')
    if meas.get('lift') and meas.get('lift') >= 0.5:
        facts.add('lift_present')
    
    # Các hiệu ứng địa phương
    if meas.get('orographic'):
        facts.add('orographic_lift')
    if meas.get('urban_heat_island'):
        facts.add('urban_heat_island')
    if meas.get('lake_effect'):
        facts.add('lake_effect_fetch')
    if meas.get('cold_advection'):
        facts.add('cold_advection')
    
    # Các front
    if meas.get('cold_front'):
        facts.add('cold_front')
    if meas.get('occluded_front'):
        facts.add('occluded_front')
    if meas.get('warm_sector'):
        facts.add('warm_sector')

    return facts

# ------------------------
# Forward chaining
# ------------------------
def forward_chain(initial_facts: Set[str]) -> Tuple[Set[str], List[Tuple[str, Rule]]]:
    """Suy diễn tiến: từ các sự kiện ban đầu suy ra kết luận."""
    facts = set(initial_facts)
    applied = []
    changed = True
    max_iterations = 100
    iteration = 0
    
    while changed and iteration < max_iterations:
        changed = False
        iteration += 1
        
        for rule in KB:
            if rule.consequent in facts:
                continue
            
            if all(a in facts for a in rule.antecedents):
                facts.add(rule.consequent)
                applied.append((rule.consequent, rule))
                changed = True
                break
    
    return facts, applied

# ------------------------
# Backward chaining - IMPROVED VERSION
# ------------------------
def backward_chain(goal: str, facts: Set[str], seen_goals=None, depth=0, max_depth=20) -> Tuple[bool, Any]:
    """Suy diễn lùi: chứng minh một mục tiêu từ các sự kiện đã biết.
    
    CÁCH HOẠT ĐỘNG:
    1. Nếu goal đã có trong facts -> trả về True
    2. Tìm tất cả các luật có thể suy ra goal
    3. Với mỗi luật, thử chứng minh TẤT CẢ các tiền đề
    4. Nếu tất cả tiền đề được chứng minh -> goal được chứng minh
    """
    # Khởi tạo seen_goals để tránh vòng lặp
    if seen_goals is None:
        seen_goals = set()
    
    # Kiểm tra độ sâu tối đa
    if depth > max_depth:
        return False, {'goal': goal, 'error': 'max_depth_exceeded'}
    
    # Kiểm tra vòng lặp
    if goal in seen_goals:
        return False, {'goal': goal, 'error': 'circular_dependency'}
    
    # Nếu mục tiêu đã có trong các sự kiện đã biết
    if goal in facts:
        return True, {'fact': goal, 'depth': depth}
    
    # Thêm goal vào seen_goals
    seen_goals_copy = seen_goals.copy()
    seen_goals_copy.add(goal)
    
    # Tìm các luật có thể suy ra mục tiêu
    supporting_rules = [r for r in KB if r.consequent == goal]
    
    if not supporting_rules:
        return False, {'goal': goal, 'error': 'no_supporting_rules', 'depth': depth}
    
    # Thử từng luật
    for rule in supporting_rules:
        all_satisfied = True
        subproofs = []
        failed_antecedent = None
        
        # Thử chứng minh tất cả các tiền đề
        for ant in rule.antecedents:
            sat, sub = backward_chain(ant, facts, seen_goals_copy, depth + 1, max_depth)
            if not sat:
                all_satisfied = False
                failed_antecedent = ant
                break
            subproofs.append(sub)
        
        # Nếu tất cả tiền đề đều thỏa mãn
        if all_satisfied:
            return True, {
                'rule': rule.id,
                'antecedents': rule.antecedents,
                'consequent': rule.consequent,
                'subproofs': subproofs,
                'note': rule.note,
                'depth': depth
            }
    
    # Không chứng minh được bằng bất kỳ luật nào
    return False, {
        'goal': goal, 
        'tried_rules': len(supporting_rules),
        'depth': depth
    }

# ------------------------
# Explanation rendering
# ------------------------
def render_forward_explanation(applied: List[Tuple[str, Rule]]) -> str:
    """Tạo chuỗi giải thích cho forward chaining."""
    lines = []
    lines.append('Chuỗi suy diễn tiến (theo thứ tự):')
    for new_fact, rule in applied:
        lines.append(f"- Áp dụng {rule.id}: NẾU {' VÀ '.join(rule.antecedents)} THÌ {rule.consequent}  (→ suy ra: {new_fact})")
    return '\n'.join(lines)

def render_backward_explanation(proof, indent=0) -> str:
    """Tạo chuỗi giải thích cho backward chaining."""
    pad = '  ' * indent
    if 'fact' in proof:
        return f"{pad}✓ Sự kiện đã biết: {proof['fact']}"
    if 'goal' in proof:
        return f"{pad}✗ Không chứng minh được: {proof['goal']}"
    if 'rule' in proof:
        s = f"{pad}📋 Sử dụng {proof['rule']}: NẾU {' VÀ '.join(proof['antecedents'])} THÌ {proof['consequent']}"
        for sp in proof.get('subproofs', []):
            s += '\n' + render_backward_explanation(sp, indent + 1)
        return s
    return f"{pad}- Cấu trúc chứng minh không xác định"

# ------------------------
# Forecast summary
# ------------------------
def summarize_forecast(facts: Set[str], applied: List[Tuple[str, Rule]]) -> List[str]:
    """Tạo tóm tắt dự báo dễ đọc từ các sự kiện suy ra."""
    messages = []
    
    alert_messages = {
        'likely_rain': '🌧️ Có khả năng cao sẽ mưa.',
        'possible_showers': '🌦️ Có khả năng xuất hiện mưa rào hoặc mưa rải rác.',
        'showers_possible': '🌦️ Có khả năng xuất hiện mưa rào.',
        'likely_afternoon_showers': '⛈️ Khả năng cao có mưa rào vào buổi chiều.',
        'possible_thunderstorms': '⛈️ Có khả năng xuất hiện dông/giông.',
        'thunderstorm_potential': '⛈️ Có tiềm năng xuất hiện dông.',
        'dense_fog': '🌫️ Sương mù dày đặc, tầm nhìn bị hạn chế.',
        'fog_possible': '🌫️ Có khả năng xuất hiện sương mù.',
        'heat_alert': '🌡️ Cảnh báo nóng - chỉ số nhiệt cao, chú ý phòng tránh.',
        'heat_index_high': '🌡️ Chỉ số nhiệt cao, có thể gây khó chịu.',
        'frost_alert': '❄️ Cảnh báo sương giá - có nguy cơ băng giá.',
        'frost_possible': '❄️ Có khả năng xuất hiện sương giá.',
        'snow_alert': '🌨️ Cảnh báo tuyết - có khả năng tuyết rơi.',
        'snow_possible': '🌨️ Có khả năng tuyết rơi.',
        'wind_alert': '💨 Cảnh báo gió mạnh - đề phòng gió giật.',
        'damaging_wind_risk': '💨 Nguy cơ gió phá hoại, cần đề phòng.',
        'tropical_cyclone_alert': '🌀 Cảnh báo xoáy nhiệt đới/bão.',
        'reduced_visibility': '👁️ Tầm nhìn bị giảm do sương mù hoặc mây thấp.',
        'hail_alert': '🧊 Cảnh báo mưa đá.',
    }
    
    alerts = [f for f in facts if f in alert_messages]
    
    for alert in sorted(alerts):
        messages.append(alert_messages[alert])
    
    if 'rapid_weather_change' in facts:
        messages.append('⚠️ Thời tiết có thể thay đổi nhanh chóng.')
    if 'severe_thunderstorm_possible' in facts:
        messages.append('⚠️ Có khả năng xuất hiện dông mạnh.')
    if 'convective_precip_likely' in facts:
        messages.append('🌧️ Khả năng cao có mưa đối lưu.')
    
    if not messages:
        if 'stable_air' in facts:
            messages.append('☀️ Thời tiết ổn định, không có hiện tượng đáng chú ý.')
        else:
            messages.append('✅ Không có hiện tượng thời tiết đáng chú ý theo dữ liệu đầu vào.')
    
    return messages

# ------------------------
# Demo
# ------------------------
if __name__ == '__main__':
    print("=== HỆ THỐNG SUY DIỄN TRI THỨC KHÍ TƯỢNG ===\n")
    
    measurements = {
        'pressure_hpa': 1002,
        'pressure_trend': 'falling',
        'temp_c': 25,
        'dew_point_c': 22,
        'humidity_pct': 85,
        'wind_dir': 'sea',
        'wind_speed_mps': 5,
        'cloud_cover_pct': 60,
        'time_of_day': 'day',
        'temp_change_6h': -3,
        'lift': 1.2,
    }

    facts = observations_from_measurements(measurements)
    print('Các sự kiện ban đầu:', facts)

    derived_facts, applied = forward_chain(facts)
    print('\n=== SUY DIỄN TIẾN ===')
    print(f'Đã suy ra {len(derived_facts)} sự kiện')

    print('\n=== SUY DIỄN LÙI ===')
    print('Chứng minh "likely_rain":')
    sat, proof = backward_chain('likely_rain', facts)
    print(f'Kết quả: {sat}')
    print(render_backward_explanation(proof))