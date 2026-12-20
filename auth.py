import streamlit as st
import sys
import os
from config import verify_passcode

# Ensure proper imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class AuthManager:
    def __init__(self):
        # Import here to avoid circular imports
        from config import ConfigManager
        self.config = ConfigManager()
    
    def authenticate_user(self, username, passcode):
        """Authenticate user credentials"""
        try:
            users = self.config.get_users()
            if username in users and verify_passcode(passcode, users[username]["passcode"]):
                return {
                    "username": username,
                    "display_name": users[username]["display_name"],
                    "is_admin": users[username].get("is_admin", False)
                }
        except Exception as e:
            st.error(f"Authentication error: {e}")
        return None
    
    def login_form(self):
        """Display login form"""
        st.title("🏆 Premier League Predictions League")
        st.markdown("---")
        
        with st.form("login_form"):
            st.subheader("Login")
            username = st.text_input("Username")
            passcode = st.text_input("Passcode", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                if username and passcode:
                    user = self.authenticate_user(username, passcode)
                    if user:
                        st.session_state.user = user
                        st.session_state.logged_in = True
                        st.rerun()
                    else:
                        st.error("Invalid username or passcode!")
                        
                        # Show available users for debugging (admin only)
                        if username == "admin":
                            with st.expander("🔧 Debug Info (Admin Only)"):
                                try:
                                    users = self.config.get_users()
                                    st.write(f"System has {len(users)} users")
                                    st.write("Available usernames:", list(users.keys()))
                                    if "admin" in users:
                                        st.write("✅ Admin user exists")
                                        st.write("Check your passcode carefully")
                                    else:
                                        st.write("❌ Admin user not found!")
                                except Exception as e:
                                    st.write(f"Error checking users: {e}")
                else:
                    st.warning("Please enter both username and passcode")
    
    def logout(self):
        """Logout current user"""
        if "user" in st.session_state:
            del st.session_state.user
        if "logged_in" in st.session_state:
            del st.session_state.logged_in
        # Do not retain a generated admin-only export after the session ends.
        st.session_state.pop("cumulative_standings_csv", None)
        st.rerun()
    
    def require_login(self):
        """Check if user is logged in, redirect to login if not"""
        if "logged_in" not in st.session_state or not st.session_state.logged_in:
            return False
        return True
    
    def is_admin(self):
        """Check if current user is admin"""
        return (st.session_state.get("user", {}).get("is_admin", False))
    
    def get_current_user(self):
        """Get current logged in user"""
        return st.session_state.get("user", {})
