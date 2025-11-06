import streamlit as st
from utils.translations import get_translation as translate

def display_explanation(data, mode="forward"):
    """Hiển thị giải thích chi tiết về quá trình suy diễn"""
    
    if mode == "forward":
        display_forward_explanation(data)
    else:
        display_backward_explanation(data)

def display_forward_explanation(applied_rules):
    """Giải thích cho forward chaining"""
    if not applied_rules:
        st.info(translate("no_rules_applied"))
        return
    
    st.markdown(translate("forward_explanation_intro"))
    
    for idx, (fact, rule) in enumerate(applied_rules, 1):
        with st.expander(f"Bước {idx}: {rule.id} → {fact}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**{translate('rule_id')}:** {rule.id}")
                st.markdown(f"**{translate('antecedents')}:**")
                for ant in rule.antecedents:
                    st.markdown(f"  - `{ant}`")
                st.markdown(f"**{translate('consequent')}:** `{rule.consequent}`")
                if rule.note:
                    st.caption(f"💡 {rule.note}")
            
            with col2:
                st.metric(translate("confidence"), f"{rule.prob:.0%}")
                st.markdown(f"**{translate('derived')}:**")
                st.success(f"`{fact}`")

def display_backward_explanation(proof, level=0):
    """Giải thích cho backward chaining"""
    indent = "　" * level
    
    if 'fact' in proof:
        st.markdown(f"{indent}✓ **{translate('known_fact')}:** `{proof['fact']}`")
    elif 'goal' in proof:
        st.markdown(f"{indent}✗ **{translate('cannot_prove')}:** `{proof['goal']}`")
    elif 'rule' in proof:
        with st.container():
            st.markdown(f"{indent}📋 **{translate('applied_rule')}:** {proof['rule']}")
            st.markdown(f"{indent}**IF:** `{' AND '.join(proof['antecedents'])}`")
            st.markdown(f"{indent}**THEN:** `{proof['consequent']}`")
            
            if 'subproofs' in proof:
                st.markdown(f"{indent}**{translate('subproofs')}:**")
                for sub in proof['subproofs']:
                    display_backward_explanation(sub, level + 1)