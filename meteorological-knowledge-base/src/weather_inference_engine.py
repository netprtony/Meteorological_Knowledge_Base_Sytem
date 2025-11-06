"""
Meteorological Knowledge Base + Inference Engine (Refactored)
- Knowledge base: Loaded from JSON files
- Forward chaining (data-driven) and Backward chaining (goal-driven)
- Explanation module: returns chain of rules/facts leading to conclusions
"""
from typing import List, Dict, Any, Tuple, Set, Optional
import json
from pathlib import Path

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
# Configuration Loader
# ------------------------
class ConfigLoader:
    """Loads configuration from JSON files"""
    
    @staticmethod
    def load_json(filepath: str) -> Dict[str, Any]:
        """Load JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def load_rules(filepath: str = 'rules.json') -> List[Rule]:
        """Load rules from JSON file"""
        data = ConfigLoader.load_json(filepath)
        rules = []
        for r in data['rules']:
            rules.append(Rule(
                id=r['id'],
                antecedents=r['antecedents'],
                consequent=r['consequent'],
                prob=r['probability'],
                note=r['note']
            ))
        return rules
    
    @staticmethod
    def load_observation_config(filepath: str = 'observation_config.json') -> Dict[str, Any]:
        """Load observation configuration"""
        return ConfigLoader.load_json(filepath)
    
    @staticmethod
    def load_forecast_messages(filepath: str = 'forecast_messages.json') -> Dict[str, Any]:
        """Load forecast messages"""
        return ConfigLoader.load_json(filepath)

# ------------------------
# Knowledge Base Manager
# ------------------------
class KnowledgeBase:
    """Manages the knowledge base and rules"""
    
    def __init__(self, rules_file: str = 'rules.json'):
        self.rules: List[Rule] = ConfigLoader.load_rules(rules_file)
        self.rules_by_consequent: Dict[str, List[Rule]] = {}
        self._index_rules()
    
    def _index_rules(self):
        """Create index for faster rule lookup"""
        for rule in self.rules:
            if rule.consequent not in self.rules_by_consequent:
                self.rules_by_consequent[rule.consequent] = []
            self.rules_by_consequent[rule.consequent].append(rule)
    
    def get_rules_for_consequent(self, consequent: str) -> List[Rule]:
        """Get all rules that can derive a specific consequent"""
        return self.rules_by_consequent.get(consequent, [])
    
    def get_all_rules(self) -> List[Rule]:
        """Get all rules"""
        return self.rules

# ------------------------
# Observation Processor
# ------------------------
class ObservationProcessor:
    """Converts measurements to facts based on configuration"""
    
    def __init__(self, config_file: str = 'observation_config.json'):
        self.config = ConfigLoader.load_observation_config(config_file)
    
    def process(self, measurements: Dict[str, Any]) -> Set[str]:
        """Convert measurements to atomic facts"""
        facts = set()
        
        # Process pressure
        facts.update(self._process_pressure(measurements))
        
        # Process temperature
        facts.update(self._process_temperature(measurements))
        
        # Process dew point
        facts.update(self._process_dew_point(measurements))
        
        # Process humidity
        facts.update(self._process_humidity(measurements))
        
        # Process wind
        facts.update(self._process_wind(measurements))
        
        # Process cloud cover
        facts.update(self._process_cloud_cover(measurements))
        
        # Process sea surface temperature
        facts.update(self._process_sea_surface_temp(measurements))
        
        # Process derived measurements
        facts.update(self._process_derived_measurements(measurements))
        
        # Process time conditions
        facts.update(self._process_time_conditions(measurements))
        
        # Process boolean flags
        facts.update(self._process_boolean_flags(measurements))
        
        return facts
    
    def _process_pressure(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        p = meas.get('pressure_hpa')
        if p is not None:
            cfg = self.config['observation_mappings']['pressure']
            if p < cfg['low_threshold']:
                facts.update(cfg['facts']['below_low'])
            elif p > cfg['high_threshold']:
                facts.update(cfg['facts']['above_high'])
        
        trend = meas.get('pressure_trend')
        if trend == 'falling':
            facts.add('pressure_falling')
        elif trend == 'rising':
            facts.add('pressure_rising')
        
        return facts
    
    def _process_temperature(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        temp = meas.get('temp_c')
        if temp is not None:
            cfg = self.config['observation_mappings']['temperature']
            if temp >= cfg['high_threshold']:
                facts.update(cfg['facts']['above_high'])
            if temp <= cfg['low_threshold']:
                facts.update(cfg['facts']['below_low'])
        return facts
    
    def _process_dew_point(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        temp = meas.get('temp_c')
        dew = meas.get('dew_point_c')
        
        if dew is not None:
            cfg = self.config['observation_mappings']['dew_point']
            if dew >= cfg['high_threshold']:
                facts.update(cfg['facts']['above_high'])
            if dew <= cfg['low_threshold']:
                facts.update(cfg['facts']['below_low'])
            
            if temp is not None and abs(temp - dew) <= cfg['temp_dew_diff_threshold']:
                facts.update(cfg['facts']['near_temp'])
        
        return facts
    
    def _process_humidity(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        hum = meas.get('humidity_pct')
        if hum is not None:
            cfg = self.config['observation_mappings']['humidity']
            if hum >= cfg['high_threshold']:
                facts.update(cfg['facts']['above_high'])
            if hum <= cfg['low_threshold']:
                facts.update(cfg['facts']['below_low'])
        return facts
    
    def _process_wind(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        wind = meas.get('wind_speed_mps', 0)
        wdir = meas.get('wind_dir')
        
        cfg = self.config['observation_mappings']['wind_speed']
        if wind >= cfg['gusty_threshold']:
            facts.update(cfg['facts']['above_gusty'])
        if wind <= cfg['calm_threshold']:
            facts.update(cfg['facts']['below_calm'])
        
        # Wind direction
        if wdir in self.config['wind_directions']:
            facts.update(self.config['wind_directions'][wdir])
        
        return facts
    
    def _process_cloud_cover(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        cloud = meas.get('cloud_cover_pct')
        if cloud is not None:
            cfg = self.config['observation_mappings']['cloud_cover']
            if cloud >= cfg['cloudy_threshold']:
                facts.update(cfg['facts']['above_cloudy'])
            if cloud <= cfg['clear_threshold']:
                facts.update(cfg['facts']['below_clear'])
        return facts
    
    def _process_sea_surface_temp(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        sst = meas.get('sea_surface_temp_c')
        if sst is not None:
            cfg = self.config['observation_mappings']['sea_surface_temp']
            if sst >= cfg['high_threshold']:
                facts.update(cfg['facts']['above_high'])
        return facts
    
    def _process_derived_measurements(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        
        # Temperature change
        temp_change = meas.get('temp_change_6h', 0)
        cfg_temp = self.config['observation_mappings']['temperature_change']
        if temp_change <= cfg_temp['rapid_drop_threshold']:
            facts.update(cfg_temp['facts']['rapid_drop'])
        
        # Temperature gradient
        temp_grad = meas.get('temp_gradient', 0)
        cfg_grad = self.config['observation_mappings']['temperature_gradient']
        if temp_grad >= cfg_grad['strong_threshold']:
            facts.update(cfg_grad['facts']['strong'])
        
        # Wind shear
        shear = meas.get('shear', 0)
        cfg_shear = self.config['observation_mappings']['wind_shear']
        if shear >= cfg_shear['strong_threshold']:
            facts.update(cfg_shear['facts']['strong'])
        elif shear >= cfg_shear['moderate_threshold']:
            facts.update(cfg_shear['facts']['moderate'])
        elif shear < cfg_shear['low_threshold']:
            facts.update(cfg_shear['facts']['low'])
        
        # Lift
        lift = meas.get('lift')
        if lift is not None:
            cfg_lift = self.config['observation_mappings']['lift']
            if lift >= cfg_lift['strong_threshold']:
                facts.update(cfg_lift['facts']['strong'])
            if lift >= cfg_lift['present_threshold']:
                facts.update(cfg_lift['facts']['present'])
        
        return facts
    
    def _process_time_conditions(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        time_of_day = meas.get('time_of_day')
        cloud = meas.get('cloud_cover_pct')
        wind = meas.get('wind_speed_mps', 0)
        hum = meas.get('humidity_pct')
        
        if time_of_day == 'day':
            cfg = self.config['time_conditions']['day']
            facts.update(cfg['base_facts'])
            if cloud is None or cloud < cfg['with_sun']['cloud_threshold']:
                facts.update(cfg['with_sun']['facts'])
        else:
            cfg = self.config['time_conditions']['night']
            facts.update(cfg['base_facts'])
            if cloud is None or cloud < cfg['clear_night']['cloud_threshold']:
                facts.update(cfg['clear_night']['facts'])
            
            cool_cfg = cfg['cooling_night']
            if wind <= cool_cfg['wind_threshold'] and (hum is not None and hum >= cool_cfg['humidity_threshold']):
                facts.update(cool_cfg['facts'])
        
        return facts
    
    def _process_boolean_flags(self, meas: Dict[str, Any]) -> Set[str]:
        facts = set()
        flags = self.config['boolean_flags']
        
        for flag_name, flag_facts in flags.items():
            if meas.get(flag_name):
                facts.update(flag_facts)
        
        return facts

# ------------------------
# Inference Engine
# ------------------------
class InferenceEngine:
    """Performs forward and backward chaining"""
    
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb
    
    def forward_chain(self, initial_facts: Set[str]) -> Tuple[Set[str], List[Tuple[str, Rule]]]:
        """Forward chaining: derive conclusions from initial facts"""
        facts = set(initial_facts)
        applied = []
        changed = True
        max_iterations = 100
        iteration = 0
        
        while changed and iteration < max_iterations:
            changed = False
            iteration += 1
            
            for rule in self.kb.get_all_rules():
                if rule.consequent in facts:
                    continue
                
                if all(a in facts for a in rule.antecedents):
                    facts.add(rule.consequent)
                    applied.append((rule.consequent, rule))
                    changed = True
                    break
        
        return facts, applied
    
    def backward_chain(self, goal: str, facts: Set[str], seen_goals: Optional[Set[str]] = None, 
                      depth: int = 0, max_depth: int = 20) -> Tuple[bool, Any]:
        """Backward chaining: prove a goal from known facts"""
        if seen_goals is None:
            seen_goals = set()
        
        if depth > max_depth:
            return False, {'goal': goal, 'error': 'max_depth_exceeded'}
        
        if goal in seen_goals:
            return False, {'goal': goal, 'error': 'circular_dependency'}
        
        if goal in facts:
            return True, {'fact': goal, 'depth': depth}
        
        seen_goals_copy = seen_goals.copy()
        seen_goals_copy.add(goal)
        
        supporting_rules = self.kb.get_rules_for_consequent(goal)
        
        if not supporting_rules:
            return False, {'goal': goal, 'error': 'no_supporting_rules', 'depth': depth}
        
        for rule in supporting_rules:
            all_satisfied = True
            subproofs = []
            
            for ant in rule.antecedents:
                sat, sub = self.backward_chain(ant, facts, seen_goals_copy, depth + 1, max_depth)
                if not sat:
                    all_satisfied = False
                    break
                subproofs.append(sub)
            
            if all_satisfied:
                return True, {
                    'rule': rule.id,
                    'antecedents': rule.antecedents,
                    'consequent': rule.consequent,
                    'subproofs': subproofs,
                    'note': rule.note,
                    'depth': depth
                }
        
        return False, {
            'goal': goal, 
            'tried_rules': len(supporting_rules),
            'failed_antecedent': goal,
            'depth': depth
        }

# ------------------------
# Explanation Module
# ------------------------
class ExplanationModule:
    """Renders explanations for inference results"""
    
    @staticmethod
    def render_forward_explanation(applied: List[Tuple[str, Rule]]) -> str:
        """Generate explanation for forward chaining"""
        lines = []
        lines.append('Chuỗi suy diễn tiến (theo thứ tự):')
        for new_fact, rule in applied:
            lines.append(f"- Áp dụng {rule.id}: NẾU {' VÀ '.join(rule.antecedents)} THÌ {rule.consequent}  (→ suy ra: {new_fact})")
        return '\n'.join(lines)
    
    @staticmethod
    def render_backward_explanation(proof: Dict[str, Any], indent: int = 0) -> str:
        """Generate explanation for backward chaining"""
        pad = '  ' * indent
        if 'fact' in proof:
            return f"{pad}✓ Sự kiện đã biết: {proof['fact']}"
        if 'goal' in proof:
            return f"{pad}✗ Không chứng minh được: {proof['goal']}"
        if 'rule' in proof:
            s = f"{pad}📋 Sử dụng {proof['rule']}: NẾU {' VÀ '.join(proof['antecedents'])} THÌ {proof['consequent']}"
            for sp in proof.get('subproofs', []):
                s += '\n' + ExplanationModule.render_backward_explanation(sp, indent + 1)
            return s
        return f"{pad}- Cấu trúc chứng minh không xác định"

# ------------------------
# Forecast Summarizer
# ------------------------
class ForecastSummarizer:
    """Generates human-readable forecast summaries"""
    
    def __init__(self, messages_file: str = 'forecast_messages.json'):
        self.messages = ConfigLoader.load_forecast_messages(messages_file)
    
    def summarize(self, facts: Set[str], applied: List[Tuple[str, Rule]]) -> List[str]:
        """Generate forecast summary from derived facts"""
        messages = []
        
        # Main alert messages
        alert_msgs = self.messages['alert_messages']
        alerts = [f for f in facts if f in alert_msgs]
        
        for alert in sorted(alerts):
            msg = alert_msgs[alert]
            messages.append(f"{msg['icon']} {msg['message']}")
        
        # Additional alerts
        add_alerts = self.messages['additional_alerts']
        for alert, msg in add_alerts.items():
            if alert in facts:
                messages.append(f"{msg['icon']} {msg['message']}")
        
        # Default messages
        if not messages:
            defaults = self.messages['default_messages']
            if 'stable_air' in facts:
                msg = defaults['stable']
                messages.append(f"{msg['icon']} {msg['message']}")
            else:
                msg = defaults['no_alerts']
                messages.append(f"{msg['icon']} {msg['message']}")
        
        return messages

# ------------------------
# Main Weather System
# ------------------------
class WeatherInferenceSystem:
    """Main weather inference system"""
    
    def __init__(self, 
                 rules_file: str = '../config/rules.json', 
                 obs_config_file: str = '../config/observation_config.json',
                 forecast_msg_file: str = '../config/forecast_messages.json'):
        # Convert relative paths to absolute paths
        base_dir = Path(__file__).parent
        self.kb = KnowledgeBase(str(base_dir / rules_file))
        self.obs_processor = ObservationProcessor(str(base_dir / obs_config_file))
        self.inference_engine = InferenceEngine(self.kb)
        self.explainer = ExplanationModule()
        self.summarizer = ForecastSummarizer(str(base_dir / forecast_msg_file))
    
    def analyze(self, measurements: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze weather measurements and return results"""
        # Process observations
        facts = self.obs_processor.process(measurements)
        
        # Forward chaining
        derived_facts, applied = self.inference_engine.forward_chain(facts)
        
        # Generate summary
        forecast = self.summarizer.summarize(derived_facts, applied)
        
        return {
            'initial_facts': list(facts),
            'derived_facts': list(derived_facts),
            'applied_rules': [(f, r.id) for f, r in applied],
            'forecast': forecast
        }
    
    def prove_goal(self, goal: str, measurements: Dict[str, Any]) -> Dict[str, Any]:
        """Prove a specific goal using backward chaining"""
        facts = self.obs_processor.process(measurements)
        satisfied, proof = self.inference_engine.backward_chain(goal, facts)
        
        return {
            'goal': goal,
            'satisfied': satisfied,
            'proof': proof,
            'explanation': self.explainer.render_backward_explanation(proof)
        }

# ------------------------
# Demo
# ------------------------
if __name__ == '__main__':
    print("=== HỆ THỐNG SUY DIỄN TRI THỨC KHÍ TƯỢNG (REFACTORED) ===\n")
    
    # Initialize system
    system = WeatherInferenceSystem()
    
    # Sample measurements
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
    
    # Analyze weather
    result = system.analyze(measurements)
    
    print('Các sự kiện ban đầu:', result['initial_facts'])
    print(f'\n=== SUY DIỄN TIẾN ===')
    print(f'Đã suy ra {len(result["derived_facts"])} sự kiện')
    print(f'\n=== DỰ BÁO ===')
    for msg in result['forecast']:
        print(msg)
    
    # Test backward chaining
    print('\n=== SUY DIỄN LÙI ===')
    goal_result = system.prove_goal('thunderstorm_potential', measurements)
    print(f'Mục tiêu: {goal_result["goal"]}')
    print(f'Kết quả: {goal_result["satisfied"]}')
    print(goal_result['explanation'])