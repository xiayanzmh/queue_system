import streamlit as st
from src.interfaces.customer_interface import show_customer_interface
from src.interfaces.backend_interface import show_backend_interface
from src.core.auth import AuthManager, show_login_form

def main():
    st.set_page_config(
        page_title="Queue Management System",
        page_icon="🎫",
        layout="wide"
    )
    
    auth_manager = AuthManager()
    
    if 'show_login' not in st.session_state:
        st.session_state['show_login'] = False
    
    if st.session_state.get('show_login') and not auth_manager.is_authenticated():
        show_login_form()
        return
    
    st.sidebar.title("🎫 Engraving Queue System")
    
    if auth_manager.is_authenticated():
        st.sidebar.success(f"👤 Logged in as: {auth_manager.get_current_user()}")
        
        interface_choice = st.sidebar.radio(
            "Interface Type",
            ["👤 Customer", "🔧 Backend Management"],
            index=1
        )
        
        if st.sidebar.button("🚪 Logout"):
            auth_manager.logout()
            st.session_state['show_login'] = False
            st.rerun()
    else:
        st.sidebar.write("Customer Interface")
        interface_choice = "👤 Customer"
        
        if st.sidebar.button("🔐 Staff Login", type="secondary"):
            st.session_state['show_login'] = True
            st.rerun()
    
    if interface_choice == "👤 Customer":
        show_customer_interface()
    elif interface_choice == "🔧 Backend Management" and auth_manager.is_authenticated():
        show_backend_interface()
    
    st.sidebar.divider()
    st.sidebar.caption("Queue Management System v1.0")

if __name__ == "__main__":
    main()