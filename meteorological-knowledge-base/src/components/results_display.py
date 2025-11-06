from typing import Set, List, Tuple
import streamlit as st
from main import summarize_forecast
from utils.translations import translate

def display_results(derived_facts=None, applied_rules=None, satisfied=None, proof=None, goal=None):
    """Hiển thị kết quả suy diễn"""
    
    if derived_facts is not None and applied_rules is not None:
        # Forward chaining results
        st.success(translate("analysis_complete"))
        
        # Display statistics
        col1, col2 = st.columns(2)
        with col1:
            st.metric(translate("total_facts"), len(derived_facts))
        with col2:
            st.metric(translate("rules_applied"), len(applied_rules))
        
        # Display derived facts
        with st.expander(translate("derived_facts"), expanded=True):
            if derived_facts:
                facts_list = sorted(list(derived_facts))
                # Display in 3 columns
                cols = st.columns(3)
                for idx, fact in enumerate(facts_list):
                    with cols[idx % 3]:
                        st.markdown(f"✓ `{fact}`")
            else:
                st.info("Không có sự kiện nào được suy ra.")
    
    elif satisfied is not None and proof is not None:
        # Backward chaining results
        if satisfied:
            st.success(f"✅ {translate('goal_proved')}: **{goal}**")
            st.balloons()
        else:
            st.error(f"❌ {translate('goal_not_proved')}: **{goal}**")
            st.info("💡 Thử điều chỉnh dữ liệu đầu vào để có thể chứng minh được mục tiêu này.")
        
        # Display proof summary
        st.markdown("---")
        st.subheader("📊 Tóm tắt chứng minh")
        
        if satisfied:
            # Count proof depth
            def count_proof_depth(p):
                if 'subproofs' in p:
                    return 1 + max([count_proof_depth(sp) for sp in p['subproofs']], default=0)
                return 1
            
            def count_rules_used(p):
                if 'rule' in p:
                    return 1 + sum([count_rules_used(sp) for sp in p.get('subproofs', [])])
                return 0
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Độ sâu chứng minh", count_proof_depth(proof))
            with col2:
                st.metric("Số luật sử dụng", count_rules_used(proof))

def display_proof_tree(proof, level=0):
    """Hiển thị cây chứng minh dạng tree"""
    indent = "　" * level
    
    if 'fact' in proof:
        st.markdown(f"{indent}✅ **Sự kiện đã biết:** `{proof['fact']}`")
    elif 'goal' in proof:
        st.markdown(f"{indent}❌ **Không chứng minh được:** `{proof['goal']}`")
    elif 'rule' in proof:
        st.markdown(f"{indent}📋 **Luật {proof['rule']}:**")
        st.markdown(f"{indent}　　IF: `{' AND '.join(proof['antecedents'])}`")
        st.markdown(f"{indent}　　THEN: `{proof['consequent']}`")
        if 'subproofs' in proof:
            for sub in proof['subproofs']:
                display_proof_tree(sub, level + 1)