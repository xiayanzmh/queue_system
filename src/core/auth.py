import streamlit as st
import hashlib
import json
import os

class AuthManager:
    def __init__(self, credentials_file: str = "data/admin_credentials.json"):
        self.credentials_file = credentials_file
        self.ensure_credentials_file()
    
    def ensure_credentials_file(self):
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(self.credentials_file), exist_ok=True)
        
        if not os.path.exists(self.credentials_file):
            default_credentials = {
                "admin": self.hash_password("admin123")
            }
            with open(self.credentials_file, 'w') as f:
                json.dump(default_credentials, f, indent=2)
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_credentials(self) -> dict:
        try:
            with open(self.credentials_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def verify_credentials(self, username: str, password: str) -> bool:
        credentials = self.load_credentials()
        if username in credentials:
            return credentials[username] == self.hash_password(password)
        return False
    
    def is_authenticated(self) -> bool:
        return st.session_state.get('authenticated', False)
    
    def login(self, username: str, password: str) -> bool:
        if self.verify_credentials(username, password):
            st.session_state['authenticated'] = True
            st.session_state['username'] = username
            return True
        return False
    
    def logout(self):
        st.session_state['authenticated'] = False
        st.session_state.pop('username', None)
    
    def get_current_user(self) -> str:
        return st.session_state.get('username', '')

def show_login_form():
    st.title("🔐 Backend Access Login")
    st.write("Please enter your credentials to access the backend management system.")
    
    auth_manager = AuthManager()
    
    with st.form("login_form"):
        st.subheader("Login Credentials")
        
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        
        login_button = st.form_submit_button("🔑 Login", type="primary")
        
        if login_button:
            if not username or not password:
                st.error("❌ Please enter both username and password")
            elif auth_manager.login(username, password):
                st.success("✅ Login successful! Redirecting...")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")
    
    st.divider()
    
    st.info("💡 **Default credentials:**")
    st.code("Username: admin\nPassword: admin123")
    st.caption("⚠️ Change these default credentials in production!")
    
    if st.button("🏠 Back to Customer Interface"):
        st.session_state['show_login'] = False
        st.rerun()