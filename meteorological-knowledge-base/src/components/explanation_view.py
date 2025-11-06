import streamlit as st
from utils.translations import get_translation as translate
from weather_inference_engine import ExplanationModule
def display_explanation(data, mode="forward"):
    if mode == "forward":
        st.markdown("### 🧩 Chuỗi suy diễn tiến")
        if not data:
            st.info("Không có quy tắc nào được áp dụng.")
        else:
            for fact, rule_id in data:
                st.markdown(f"- **{rule_id}** → Suy ra `{fact}`")
    else:  # backward
        st.markdown("### 🔎 Giải thích suy diễn lùi")
        if not data:
            st.info("Không có dữ liệu giải thích.")
            return
        if isinstance(data, dict):  # ✅ proof dict
            text = ExplanationModule.render_backward_explanation(data)
            st.code(text)
        elif isinstance(data, str):
            st.code(data)

def display_forward_explanation(applied_rules):
    """Giải thích cho forward chaining"""
    if not applied_rules:
        st.info(translate("no_rules_applied"))
        return
    
    st.markdown(translate("forward_explanation_intro"))
    
    for idx, (fact, rule_data) in enumerate(applied_rules, 1):
        try:
            # Handle different types of rule_data
            if isinstance(rule_data, dict):
                rule_id = rule_data.get('id', '')
                antecedents = rule_data.get('antecedents', [])
                consequent = rule_data.get('consequent', '')
                probability = rule_data.get('probability', 1.0)
                note = rule_data.get('note', '')
            elif isinstance(rule_data, str):
                # If rule_data is a string, use it as the rule_id
                rule_id = rule_data
                antecedents = []
                consequent = fact
                probability = 1.0
                note = ''
            else:
                # Assume it's a Rule object
                rule_id = rule_data.id
                antecedents = rule_data.antecedents
                consequent = rule_data.consequent
                probability = rule_data.prob
                note = rule_data.note

            with st.expander(f"Bước {idx}: {rule_id} → {fact}"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**{translate('rule_id')}:** {rule_id}")
                    if antecedents:
                        st.markdown(f"**{translate('antecedents')}:**")
                        for ant in antecedents:
                            st.markdown(f"  - `{ant}`")
                    st.markdown(f"**{translate('consequent')}:** `{consequent}`")
                    if note:
                        st.caption(f"💡 {note}")
                
                with col2:
                    st.metric(translate("confidence"), f"{probability:.0%}")
                    st.markdown(f"**{translate('derived')}:**")
                    st.success(f"`{fact}`")
                    
        except Exception as e:
            st.error(f"Lỗi hiển thị luật {idx}: {str(e)}")
            continue

def display_backward_explanation(proof: dict, level: int = 0) -> None:
    """Hiển thị giải thích cho suy diễn lùi"""
    indent = "　" * level

    if 'fact' in proof:
        st.markdown(f"{indent}✅ **Sự kiện đã biết:** `{proof['fact']}`")
        
    elif 'rule' in proof and 'subproofs' in proof:
        # Hiển thị quy tắc được áp dụng
        with st.container():
            st.markdown(f"{indent}📋 **Quy tắc {proof['rule']}:**")
            
            # Hiển thị điều kiện và kết luận
            cols = st.columns([3, 1])
            with cols[0]:
                st.markdown(f"{indent}**IF:** `{' AND '.join(proof['antecedents'])}`")
                st.markdown(f"{indent}**THEN:** `{proof['consequent']}`")
            with cols[1]:
                st.success("✓ Thỏa mãn")
            
            # Hiển thị ghi chú nếu có
            if proof.get('note'):
                st.info(f"{indent}💡 {proof['note']}")
            
            # Hiển thị các chứng minh con
            if proof['subproofs']:
                st.markdown(f"{indent}**Chứng minh các điều kiện:**")
                for subproof in proof['subproofs']:
                    display_backward_explanation(subproof, level + 1)
                    
    elif 'error' in proof:
        # Hiển thị lỗi
        error_messages = {
            'no_supporting_rules': '❌ Không tìm thấy quy tắc nào để chứng minh',
            'max_depth_exceeded': '⚠️ Vượt quá độ sâu cho phép',
            'circular_dependency': '⚠️ Phát hiện vòng lặp trong quá trình chứng minh'
        }
        st.error(f"{indent}{error_messages.get(proof['error'], proof['error'])}")