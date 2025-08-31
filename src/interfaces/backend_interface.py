import streamlit as st
import pandas as pd
from datetime import datetime
from src.core.queue_manager import QueueManager

def show_backend_interface():
    st.title("🔧 Queue System - Backend Management")
    st.write("Manage and process queue entries")
    
    queue_manager = QueueManager()
    
    if st.button("🔄 Refresh Data", type="secondary"):
        st.rerun()
    
    queue_data = queue_manager.get_queue()
    
    if not queue_data:
        st.info("📭 No entries in the queue yet")
        return
    
    df = pd.DataFrame(queue_data)
    
    df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
    
    if 'completed_at' in df.columns:
        df['completed_at'] = pd.to_datetime(df['completed_at'], errors='coerce').dt.strftime('%Y-%m-%d %H:%M:%S')
    
    st.subheader("📊 Queue Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        pending_count = len(df[df['status'] == 'pending'])
        st.metric("⏳ Pending", pending_count)
    
    with col2:
        processing_count = len(df[df['status'] == 'processing'])
        st.metric("🔄 Processing", processing_count)
    
    with col3:
        completed_count = len(df[df['status'] == 'completed'])
        st.metric("✅ Completed", completed_count)
    
    with col4:
        total_count = len(df)
        st.metric("📋 Total", total_count)
    
    st.divider()
    
    # Reorder tabs with Pending as default (first tab)
    tab1, tab2, tab3 = st.tabs(["⏳ Active Queue", "🔄 Processing", "📋 All Entries"])
    
    with tab1:
        st.subheader("Active Queue - Pending Entries")
        # Show only pending entries in the main view
        pending_df = df[df['status'] == 'pending']
        if not pending_df.empty:
            display_and_manage_entries(queue_manager, pending_df, tab_prefix="pending")
        else:
            st.success("🎉 No pending entries - All caught up!")
            st.info("New customer submissions will appear here automatically.")
    
    with tab2:
        st.subheader("Currently Processing")
        # Show only processing entries
        processing_df = df[df['status'] == 'processing']
        if not processing_df.empty:
            display_and_manage_entries(queue_manager, processing_df, tab_prefix="processing")
        else:
            st.info("No entries currently being processed")
    
    with tab3:
        st.subheader("All Queue Entries")
        # Show all entries for overview/history
        display_and_manage_entries(queue_manager, df, tab_prefix="all")
        
        # Add completed entries section at the bottom
        completed_df = df[df['status'] == 'completed']
        if not completed_df.empty:
            st.divider()
            st.subheader("Recently Completed")
            display_and_manage_entries(queue_manager, completed_df, show_actions=False, tab_prefix="completed")

def display_and_manage_entries(queue_manager, df, show_actions=True, tab_prefix=""):
    for idx, row in df.iterrows():
        # Create a styled container for each entry
        with st.container():
            status_emoji = {
                'pending': '⏳',
                'processing': '🔄', 
                'completed': '✅'
            }.get(row['status'], '❓')
            
            status_color = {
                'pending': '#FFA500',
                'processing': '#1E90FF', 
                'completed': '#32CD32'
            }.get(row['status'], '#808080')
            
            # Header with status badge
            col_header, col_actions = st.columns([4, 1])
            
            with col_header:
                # Custom status badge
                st.markdown(f"""
                <div style="
                    display: inline-block; 
                    background-color: {status_color}; 
                    color: white; 
                    padding: 4px 12px; 
                    border-radius: 12px; 
                    font-size: 12px; 
                    font-weight: bold; 
                    margin-right: 10px;
                ">
                    {status_emoji} {row['status'].upper()}
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"### 👤 **{row['name']}**")
                if row.get('email'):
                    st.caption(f"📧 {row['email']}")
            
            # Entry details in organized layout
            col1, col2, col3 = st.columns([2, 2, 2])
            
            with col1:
                st.markdown("**📦 Order Details**")
                if row.get('type'):
                    st.write(f"• **Type**: {row['type']}")
                st.write(f"• **Item**: {row['item_description']}")
                st.write(f"• **Quantity**: {row['number']}")
            
            with col2:
                st.markdown("**⏰ Timeline**")
                # Format timestamps
                try:
                    submitted_time = pd.to_datetime(row['timestamp']).strftime('%m/%d %H:%M')
                    st.write(f"• **Submitted**: {submitted_time}")
                except:
                    st.write(f"• **Submitted**: {row['timestamp']}")
                
                if row['status'] == 'completed' and 'completed_at' in row and pd.notna(row['completed_at']):
                    try:
                        completed_time = pd.to_datetime(row['completed_at']).strftime('%m/%d %H:%M')
                        st.write(f"• **Completed**: {completed_time}")
                    except:
                        st.write(f"• **Completed**: {row['completed_at']}")
            
            with col3:
                st.markdown("**🔍 Entry Info**")
                # Show truncated ID for readability
                short_id = row['id'][:8] + "..."
                st.write(f"• **ID**: `{short_id}`")
                
                # Calculate processing time if completed
                if row['status'] == 'completed' and 'completed_at' in row and pd.notna(row['completed_at']):
                    try:
                        submitted = pd.to_datetime(row['timestamp'])
                        completed = pd.to_datetime(row['completed_at'])
                        duration = completed - submitted
                        hours = int(duration.total_seconds() // 3600)
                        minutes = int((duration.total_seconds() % 3600) // 60)
                        if hours > 0:
                            st.write(f"• **Duration**: {hours}h {minutes}m")
                        else:
                            st.write(f"• **Duration**: {minutes}m")
                    except:
                        pass
            
            # Action buttons
            if show_actions and row['status'] != 'completed':
                st.markdown("**🛠️ Actions**")
                col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
                
                with col_btn1:
                    if row['status'] == 'pending':
                        if st.button("▶️ Start", key=f"{tab_prefix}_start_{row['id']}", 
                                   help="Start processing this entry"):
                            queue_manager.update_status(row['id'], 'processing')
                            st.success("Started processing!")
                            st.rerun()
                
                with col_btn2:
                    if row['status'] == 'processing':
                        if st.button("✅ Complete", key=f"{tab_prefix}_complete_{row['id']}", 
                                   help="Mark this entry as completed"):
                            queue_manager.update_status(row['id'], 'completed')
                            st.success("Marked as completed!")
                            st.rerun()
                
                with col_btn3:
                    if st.button("🗑️ Delete", key=f"{tab_prefix}_delete_{row['id']}", 
                               type="secondary", help="Delete this entry"):
                        if queue_manager.delete_entry(row['id']):
                            st.success("Entry deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete entry")
            
            # Separator with some styling
            st.markdown("---")