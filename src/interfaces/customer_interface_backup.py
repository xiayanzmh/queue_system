import streamlit as st
from src.core.queue_manager import QueueManager
from datetime import datetime

def show_customer_interface():
    st.title("🎫 Engraving Queue System")
    st.write("Please fill out the form below to join the queue.")
    
    queue_manager = QueueManager()
    
    # Initialize session state
    if 'form_submitted' not in st.session_state:
        st.session_state.form_submitted = False
    if 'clear_form' not in st.session_state:
        st.session_state.clear_form = False
    if 'pending_duplicate' not in st.session_state:
        st.session_state.pending_duplicate = None
    if 'last_submission' not in st.session_state:
        st.session_state.last_submission = None
    if 'show_confirmation_modal' not in st.session_state:
        st.session_state.show_confirmation_modal = False
    if 'confirmation_data' not in st.session_state:
        st.session_state.confirmation_data = None
    
    # Show confirmation modal if needed
    if st.session_state.show_confirmation_modal and st.session_state.confirmation_data:
        show_confirmation_modal(queue_manager)
    
    # Show last submission result if available
    if st.session_state.last_submission:
        submission_info = st.session_state.last_submission
        st.success("✅ Successfully submitted to queue!")
        show_queue_position_with_wait_time(
            submission_info['entry_id'], 
            submission_info['people_ahead'], 
            submission_info['wait_info']
        )
        # Clear after showing
        st.session_state.last_submission = None
    
    # Clear form values if needed
    if st.session_state.clear_form:
        st.session_state.clear_form = False
        st.session_state.pending_duplicate = None
        if 'customer_name' in st.session_state:
            del st.session_state.customer_name
        if 'customer_email' in st.session_state:
            del st.session_state.customer_email
        if 'customer_type' in st.session_state:
            del st.session_state.customer_type
        if 'customer_item' in st.session_state:
            del st.session_state.customer_item
        if 'customer_number' in st.session_state:
            del st.session_state.customer_number
    
    # Handle duplicate confirmation outside of form
    if st.session_state.pending_duplicate:
        duplicate_entry = st.session_state.pending_duplicate['duplicate']
        form_data = st.session_state.pending_duplicate['form_data']
        
        st.warning("⚠️ **Duplicate Entry Detected!**")
        st.write("An identical request already exists:")
        st.write(f"• **Name**: {duplicate_entry['name']}")
        st.write(f"• **Email**: {duplicate_entry.get('email', 'N/A')}")
        st.write(f"• **Type**: {duplicate_entry.get('type', 'N/A')}")
        st.write(f"• **Item**: {duplicate_entry['item_description']}")
        st.write(f"• **Quantity**: {duplicate_entry['number']}")
        
        try:
            timestamp = datetime.fromisoformat(duplicate_entry['timestamp'])
            formatted_time = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            st.write(f"• **Submitted**: {formatted_time}")
        except:
            st.write(f"• **ID**: {duplicate_entry['id']}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("✅ Submit Anyway", key="confirm_duplicate"):
                try:
                    # Calculate wait time and cost before submitting duplicate
                    wait_info = queue_manager.calculate_wait_time_and_cost(
                        form_data['name'],
                        form_data['email'],
                        form_data['type'],
                        form_data['item'], 
                        form_data['number']
                    )
                    
                    entry_id, people_ahead = queue_manager.add_entry(
                        form_data['name'],
                        form_data['email'],
                        form_data['type'],
                        form_data['item'], 
                        form_data['number']
                    )
                    
                    # Store submission info in session state
                    st.session_state.last_submission = {
                        'entry_id': entry_id,
                        'people_ahead': people_ahead,
                        'wait_info': wait_info
                    }
                    # Clear duplicate state and form
                    st.session_state.pending_duplicate = None
                    st.session_state.clear_form = True
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error submitting request: {str(e)}")
        
        with col2:
            if st.button("❌ Cancel", key="cancel_duplicate"):
                st.session_state.pending_duplicate = None
                st.info("Request cancelled. Please modify your details if needed.")
                st.rerun()
        
        st.divider()
    
    # Load dynamic options from config
    config = queue_manager.config
    available_types = [""] + list(config["processing_times_and_costs"].keys())
    
    # Show current pricing info
    with st.expander("💰 View Current Pricing", expanded=False):
        for weapon_type, items in config["processing_times_and_costs"].items():
            st.write(f"**{weapon_type}:**")
            for item, details in items.items():
                st.write(f"  • {item}: {details['time_per_item_minutes']:.1f} min, ${details['cost_per_item']:.2f} per item")
    
    with st.form("customer_form"):
        st.subheader("Enter Your Information")
        
        name = st.text_input(
            "Name *", 
            placeholder="Enter your full name",
            help="Please enter your full name",
            key="customer_name"
        )
        
        email = st.text_input(
            "Email *",
            placeholder="Enter your email address",
            help="Please enter a valid email address",
            key="customer_email"
        )
        
        type_field = st.selectbox(
            "Type *",
            options=available_types,
            index=0,
            help="Select the weapon type",
            key="customer_type"
        )
        
        # Get all possible items from all types for the dropdown
        all_items = set()
        for items_dict in config["processing_times_and_costs"].values():
            all_items.update(items_dict.keys())
        available_items = [""] + sorted(list(all_items))
        
        item_description = st.selectbox(
            "Item Description *",
            options=available_items,
            index=0,
            help="Select the item you need",
            key="customer_item"
        )
        
        # Show pricing for selected combination
        if type_field and item_description:
            if (type_field in config["processing_times_and_costs"] and 
                item_description in config["processing_times_and_costs"][type_field]):
                details = config["processing_times_and_costs"][type_field][item_description]
                st.info(f"💡 **{type_field} - {item_description}**: {details['time_per_item_minutes']:.1f} min/item, ${details['cost_per_item']:.2f} per item")
            else:
                st.warning(f"⚠️ **{type_field} - {item_description}** combination not available in current pricing config")
        
        number = st.selectbox(
            "Number *",
            options=["", 1, 2, 3, 4, 5],
            index=0,
            help="Select the quantity",
            key="customer_number"
        )
        
        submitted = st.form_submit_button("Submit Request", type="primary")
        
        if submitted:
            # Validate email format
            def is_valid_email(email):
                import re
                pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                return re.match(pattern, email) is not None
            
            if not name or not name.strip():
                st.error("❌ Please enter your name")
            elif not email or not email.strip():
                st.error("❌ Please enter your email address")
            elif not is_valid_email(email.strip()):
                st.error("❌ Please enter a valid email address")
            elif not type_field:
                st.error("❌ Please select a type")
            elif not item_description:
                st.error("❌ Please select an item description")
            elif not number:
                st.error("❌ Please select a number")
            elif not (type_field in config["processing_times_and_costs"] and 
                     item_description in config["processing_times_and_costs"][type_field]):
                st.error(f"❌ The combination {type_field} - {item_description} is not available. Please check the pricing table above.")
            else:
                # Check for duplicate
                duplicate_entry = queue_manager.check_duplicate(
                    name.strip(),
                    email.strip(),
                    type_field,
                    item_description, 
                    int(number)
                )
                
                if duplicate_entry:
                    # Store duplicate info in session state for handling outside form
                    st.session_state.pending_duplicate = {
                        'duplicate': duplicate_entry,
                        'form_data': {
                            'name': name.strip(),
                            'email': email.strip(),
                            'type': type_field,
                            'item': item_description,
                            'number': int(number)
                        }
                    }
                    st.rerun()
                else:
                    # No duplicate, show confirmation modal
                    try:
                        # Calculate wait time and cost for preview
                        wait_info = queue_manager.calculate_wait_time_and_cost(
                            name.strip(),
                            email.strip(),
                            type_field,
                            item_description, 
                            int(number)
                        )
                        
                        # Store data for confirmation modal
                        st.session_state.confirmation_data = {
                            'name': name.strip(),
                            'email': email.strip(),
                            'type': type_field,
                            'item': item_description,
                            'number': int(number),
                            'wait_info': wait_info
                        }
                        st.session_state.show_confirmation_modal = True
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error calculating wait time: {str(e)}")
    
    # Queue status section (always show, regardless of form state)
    st.divider()
    st.subheader("📊 Current Queue Status")
    pending_count = queue_manager.get_pending_count()
    
    if pending_count == 0:
        st.success("✨ No one is currently in the queue!")
    elif pending_count == 1:
        st.info("👤 1 person is currently in the queue")
    else:
        st.info(f"👥 {pending_count} people are currently in the queue")

def show_queue_position(entry_id, people_ahead):
    st.info(f"📍 **Queue Position**: {people_ahead} people ahead of you")
    
    if people_ahead == 0:
        st.balloons()
        st.success("🎉 You're next in line!")
    elif people_ahead == 1:
        st.info("⏳ There is 1 person ahead of you")
    else:
        st.info(f"⏳ There are {people_ahead} people ahead of you")
    
    st.write(f"**Request ID**: `{entry_id}`")
    st.caption("Please save this ID for your records")

def show_confirmation_modal(queue_manager):
    """Show confirmation modal with wait time and cost information"""
    data = st.session_state.confirmation_data
    
    # Modal header with visual appeal
    st.markdown("## 🎯 **Confirm Your Request**")
    st.markdown("Please review your request details and estimated information below:")
    st.markdown("---")
    
    # Request summary in columns
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 👤 **Request Details**")
        st.info(f"""
        **Name**: {data['name']}  
        **Email**: {data['email']}  
        **Type**: {data['type']}  
        **Item**: {data['item']}  
        **Quantity**: {data['number']}
        """)
    
    with col2:
        st.markdown("### ⏰ **Estimated Information**")
        wait_info = data['wait_info']
        
        # Prominent display of key info
        st.success(f"""
        **⏱️ Wait Time**: {wait_info['formatted_wait_time']}  
        **💰 Total Cost**: {wait_info['formatted_cost']}  
        **📍 Queue Position**: {wait_info['entries_ahead']} people ahead
        """)
    
    # Detailed breakdown
    st.markdown("### 📊 **Breakdown**")
    col3, col4 = st.columns([1, 1])
    
    with col3:
        st.markdown("**⏳ Time Details:**")
        if wait_info['ahead_processing_minutes'] > 0:
            st.write(f"• Queue ahead: {wait_info['ahead_processing_minutes']:.1f} minutes")
        else:
            st.write("• Queue ahead: No wait - you're next!")
        st.write(f"• Your processing: {wait_info['user_processing_minutes']:.1f} minutes")
    
    with col4:
        st.markdown("**💰 Cost Details:**")
        st.write(f"• Per item: ${wait_info['cost_per_item']:.2f}")
        st.write(f"• Total items: {data['number']}")
        st.write(f"• Total cost: {wait_info['formatted_cost']}")
    
    st.markdown("---")
    
    # Action buttons with clear spacing
    col5, col6, col7 = st.columns([1, 1, 1])
    
    with col5:
        if st.button("✅ **Confirm & Submit**", type="primary", key="confirm_submit", use_container_width=True):
            # Proceed with actual submission
            try:
                entry_id, people_ahead = queue_manager.add_entry(
                    data['name'],
                    data['email'],
                    data['type'],
                    data['item'],
                    data['number']
                )
                
                # Store submission info for display
                st.session_state.last_submission = {
                    'entry_id': entry_id,
                    'people_ahead': people_ahead,
                    'wait_info': wait_info
                }
                
                # Clear modal and form
                st.session_state.show_confirmation_modal = False
                st.session_state.confirmation_data = None
                st.session_state.clear_form = True
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error submitting request: {str(e)}")
    
    with col6:
        if st.button("❌ **Cancel**", key="cancel_submit", use_container_width=True):
            # Close modal without submitting
            st.session_state.show_confirmation_modal = False
            st.session_state.confirmation_data = None
            st.rerun()
    
    with col7:
        if st.button("🔄 **Modify**", key="modify_submit", use_container_width=True):
            # Close modal and return to form (keep form data)
            st.session_state.show_confirmation_modal = False
            st.session_state.confirmation_data = None
            st.rerun()

def show_queue_position_with_wait_time(entry_id, people_ahead, wait_info):
    # Main queue position
    st.info(f"📍 **Queue Position**: {people_ahead} people ahead of you")
    
    # Wait time and cost estimation with visual appeal
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown("### ⏰ **Estimated Wait Time**")
        st.markdown(f"<div style='font-size: 24px; font-weight: bold; color: #1f77b4;'>{wait_info['formatted_wait_time']}</div>", 
                   unsafe_allow_html=True)
        
        # Breakdown of wait time
        if wait_info['ahead_processing_minutes'] > 0:
            st.write(f"• **Queue ahead**: {wait_info['ahead_processing_minutes']:.1f} minutes")
        st.write(f"• **Your processing**: {wait_info['user_processing_minutes']:.1f} minutes")
        
    with col2:
        st.markdown("### 💰 **Estimated Cost**")
        st.markdown(f"<div style='font-size: 24px; font-weight: bold; color: #28a745;'>{wait_info['formatted_cost']}</div>", 
                   unsafe_allow_html=True)
        
        # Cost breakdown
        st.write(f"• **Per item**: {wait_info['cost_per_item']:.2f}")
        st.write(f"• **Total items**: {wait_info['user_total_cost'] / wait_info['cost_per_item']:.0f}")
        
    with col3:
        # Visual indicator
        if wait_info['total_wait_minutes'] == 0:
            st.balloons()
            st.success("🎉 No wait!")
        elif wait_info['total_wait_minutes'] <= 5:
            st.success("🟢 Quick")
        elif wait_info['total_wait_minutes'] <= 15:
            st.warning("🟡 Short wait")
        else:
            st.error("🔴 Longer wait")
    
    # Additional info
    st.info("💡 **Processing times and costs are configurable in config/processing_config.json**")
    
    if people_ahead == 0:
        st.success("🎉 You're next in line!")
    elif people_ahead == 1:
        st.info("⏳ There is 1 person ahead of you")
    else:
        st.info(f"⏳ There are {people_ahead} people ahead of you")
    
    st.write(f"**Request ID**: `{entry_id}`")
    st.caption("Please save this ID for your records")

def show_confirmation_modal(queue_manager):
    """Show confirmation modal with wait time and cost information"""
    data = st.session_state.confirmation_data
    
    # Modal header with visual appeal
    st.markdown("## 🎯 **Confirm Your Request**")
    st.markdown("Please review your request details and estimated information below:")
    st.markdown("---")
    
    # Request summary in columns
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 👤 **Request Details**")
        st.info(f"""
        **Name**: {data['name']}  
        **Email**: {data['email']}  
        **Type**: {data['type']}  
        **Item**: {data['item']}  
        **Quantity**: {data['number']}
        """)
    
    with col2:
        st.markdown("### ⏰ **Estimated Information**")
        wait_info = data['wait_info']
        
        # Prominent display of key info
        st.success(f"""
        **⏱️ Wait Time**: {wait_info['formatted_wait_time']}  
        **💰 Total Cost**: {wait_info['formatted_cost']}  
        **📍 Queue Position**: {wait_info['entries_ahead']} people ahead
        """)
    
    # Detailed breakdown
    st.markdown("### 📊 **Breakdown**")
    col3, col4 = st.columns([1, 1])
    
    with col3:
        st.markdown("**⏳ Time Details:**")
        if wait_info['ahead_processing_minutes'] > 0:
            st.write(f"• Queue ahead: {wait_info['ahead_processing_minutes']:.1f} minutes")
        else:
            st.write("• Queue ahead: No wait - you're next!")
        st.write(f"• Your processing: {wait_info['user_processing_minutes']:.1f} minutes")
    
    with col4:
        st.markdown("**💰 Cost Details:**")
        st.write(f"• Per item: ${wait_info['cost_per_item']:.2f}")
        st.write(f"• Total items: {data['number']}")
        st.write(f"• Total cost: {wait_info['formatted_cost']}")
    
    st.markdown("---")
    
    # Action buttons with clear spacing
    col5, col6, col7 = st.columns([1, 1, 1])
    
    with col5:
        if st.button("✅ **Confirm & Submit**", type="primary", key="confirm_submit", use_container_width=True):
            # Proceed with actual submission
            try:
                entry_id, people_ahead = queue_manager.add_entry(
                    data['name'],
                    data['email'],
                    data['type'],
                    data['item'],
                    data['number']
                )
                
                # Store submission info for display
                st.session_state.last_submission = {
                    'entry_id': entry_id,
                    'people_ahead': people_ahead,
                    'wait_info': wait_info
                }
                
                # Clear modal and form
                st.session_state.show_confirmation_modal = False
                st.session_state.confirmation_data = None
                st.session_state.clear_form = True
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error submitting request: {str(e)}")
    
    with col6:
        if st.button("❌ **Cancel**", key="cancel_submit", use_container_width=True):
            # Close modal without submitting
            st.session_state.show_confirmation_modal = False
            st.session_state.confirmation_data = None
            st.rerun()
    
    with col7:
        if st.button("🔄 **Modify**", key="modify_submit", use_container_width=True):
            # Close modal and return to form (keep form data)
            st.session_state.show_confirmation_modal = False
            st.session_state.confirmation_data = None
            st.rerun()