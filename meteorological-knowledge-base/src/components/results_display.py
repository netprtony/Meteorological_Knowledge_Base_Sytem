from typing import Set, List, Tuple, Optional, Dict, Any
import streamlit as st
from main import summarize_forecast
from utils.translations import translate

def display_results(
    derived_facts: Optional[Set[str]] = None,
    applied_rules: Optional[List[Tuple[str, Any]]] = None,
    satisfied: Optional[bool] = None,
    proof: Optional[Dict[str, Any]] = None,
    goal: Optional[str] = None
) -> None:
    """Hiển thị kết quả suy diễn"""

    if derived_facts is not None and applied_rules is not None:
        st.success(translate("analysis_complete"))

        col1, col2 = st.columns(2)
        with col1:
            st.metric(translate("total_facts"), len(derived_facts))
        with col2:
            st.metric(translate("rules_applied"), len(applied_rules))

        with st.expander(translate("derived_facts"), expanded=True):
            if derived_facts:
                cols = st.columns(3)
                for idx, fact in enumerate(sorted(derived_facts)):
                    with cols[idx % 3]:
                        st.markdown(f"✓ `{fact}`")
            else:
                st.info(translate("no_derived_facts"))

    elif satisfied is not None and proof is not None:
        if satisfied:
            st.success(f"✅ {translate('goal_proved')}: **{goal}**")
            st.balloons()
        else:
            st.error(f"❌ {translate('goal_not_proved')}: **{goal}**")
            st.info(translate("goal_adjust_hint"))

        st.markdown("---")
        st.subheader(translate("proof_summary"))

        def count_depth(node: Dict[str, Any]) -> int:
            if not node or 'subproofs' not in node:
                return 1
            return 1 + max((count_depth(child) for child in node['subproofs']), default=0)

        def count_rules(node: Dict[str, Any]) -> int:
            if not node:
                return 0
            total = 1 if 'rule' in node else 0
            if 'subproofs' in node:
                total += sum(count_rules(child) for child in node['subproofs'])
            if 'attempts' in node:
                total += sum(count_rules(child) for child in node['attempts'])
            if 'antecedent_proof' in node:
                total += count_rules(node['antecedent_proof'])
            return total

        col1, col2 = st.columns(2)
        with col1:
            st.metric(translate("proof_depth"), count_depth(proof))
        with col2:
            st.metric(translate("rules_used"), count_rules(proof))

def display_proof_tree(proof: Dict[str, Any], level: int = 0) -> None:
    """Hiển thị cây chứng minh dạng tree"""
    if not proof:
        st.warning("Không có dữ liệu chứng minh")
        return
        
    indent = "　" * level
    
    if 'fact' in proof:
        st.markdown(f"{indent}✅ **Sự kiện đã biết:** `{proof['fact']}`")
        
    elif 'rule' in proof and 'subproofs' in proof:
        st.markdown(f"{indent}📋 **Quy tắc {proof['rule']}:**")
        st.markdown(f"{indent}└─ NẾU: `{' VÀ '.join(proof['antecedents'])}`")
        st.markdown(f"{indent}└─ THÌ: `{proof['consequent']}`")
        if proof.get('note'):
            st.caption(f"{indent}💡 {proof['note']}")
        for subproof in proof['subproofs']:
            display_proof_tree(subproof, level + 1)
            
    elif 'failed_antecedent' in proof:
        st.markdown(f"{indent}❌ **Không thể chứng minh:** `{proof['failed_antecedent']}`")
        if 'antecedent_proof' in proof:
            display_proof_tree(proof['antecedent_proof'], level + 1)
            
    elif 'error' in proof:
        st.markdown(f"{indent}⚠️ **Lỗi:** {proof['error']}")