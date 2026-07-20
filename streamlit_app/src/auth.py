import streamlit as st

SUBSIDIARY_ROLES = {
    "group_exec": None,
    "sub_a_manager": "SUB_A", "sub_b_manager": "SUB_B", "sub_c_manager": "SUB_C",
    "sub_d_manager": "SUB_D", "sub_e_manager": "SUB_E", "sub_f_manager": "SUB_F",
    "sub_g_manager": "SUB_G", "sub_h_manager": "SUB_H", "sub_i_manager": "SUB_I",
    "sub_j_manager": "SUB_J",
}


def get_subsidiary_filter():
    role = st.session_state.get("user_role", "group_exec")
    return SUBSIDIARY_ROLES.get(role)


def require_subsidiary_access(page_subsidiary_code: str):
    """Page-level gate — first line of every subsidiary page."""
    allowed = get_subsidiary_filter()
    if allowed is not None and allowed != page_subsidiary_code:
        st.error(
            f"You don't have access to {page_subsidiary_code}. Contact your administrator.")
        st.stop()
