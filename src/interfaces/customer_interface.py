import streamlit as st
from src.core.queue_manager import QueueManager
from datetime import datetime

def show_customer_interface():
    st.title("🎫 Engraving Queue System")
    
    queue_manager = QueueManager()
    
    # Show current queue status at the top
    st.subheader("📊 Current Queue Status")
    pending_count = queue_manager.get_pending_count()
    
    if pending_count == 0:
        st.success("✨ No order is currently in the queue!")
    elif pending_count == 1:
        st.info("👤 1 order is currently in the queue")
    else:
        st.info(f"👥 {pending_count} orders are currently in the queue")
    
    st.divider()
    st.write("Please fill out the form below to join the queue.")
    
    # Initialize session state
    if 'clear_form' not in st.session_state:
        st.session_state.clear_form = False
    if 'show_confirmation_modal' not in st.session_state:
        st.session_state.show_confirmation_modal = False
    if 'confirmation_data' not in st.session_state:
        st.session_state.confirmation_data = None
    if 'cart_items' not in st.session_state:
        st.session_state.cart_items = []
    if 'clear_single_item' not in st.session_state:
        st.session_state.clear_single_item = False
    
    # Show confirmation modal if needed
    if st.session_state.show_confirmation_modal and st.session_state.confirmation_data:
        show_confirmation_modal(queue_manager)
    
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
    
    # Clear single item form if needed
    if st.session_state.clear_single_item:
        st.session_state.clear_single_item = False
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
    
    
    # Load dynamic options from config
    config = queue_manager.config
    available_types = [""] + list(config["processing_times_and_costs"].keys())
    
    # Show current pricing info
    with st.expander("💰 View Current Pricing", expanded=False):
        for weapon_type, items in config["processing_times_and_costs"].items():
            st.write(f"**{weapon_type}:**")
            for item, details in items.items():
                st.write(f"  • {item}: {details['time_per_item_minutes']:.1f} min, ${details['cost_per_item']:.2f} per item")
    
    # Show current cart
    if st.session_state.cart_items:
        st.subheader("🛒 Your Current Request")
        
        total_cost = 0
        total_time = 0
        
        for idx, cart_item in enumerate(st.session_state.cart_items):
            col1, col2, col3 = st.columns([3, 2, 1])
            
            with col1:
                st.write(f"**{cart_item['type']} - {cart_item['item']}**")
                st.caption(f"Quantity: {cart_item['number']}")
            
            with col2:
                item_cost = cart_item['cost_per_item'] * cart_item['number']
                item_time = cart_item['time_per_item'] * cart_item['number']
                st.write(f"💰 ${item_cost:.2f}")
                st.caption(f"⏱️ {item_time:.1f} min")
                total_cost += item_cost
                total_time += item_time
            
            with col3:
                if st.button("🗑️", key=f"remove_item_{idx}", help="Remove this item"):
                    st.session_state.cart_items.pop(idx)
                    st.rerun()
        
        st.divider()
        
        # Show totals and submit button
        col_totals, col_submit = st.columns([2, 1])
        
        with col_totals:
            st.markdown(f"**Total Cost: ${total_cost:.2f}**")
            st.markdown(f"**Total Time: {total_time:.1f} minutes**")
        
        with col_submit:
            if st.button("✅ Submit All Items", type="primary", key="submit_all_items"):
                # Check if we have name and email from any previous input
                name = st.session_state.get('customer_name', '').strip()
                email = st.session_state.get('customer_email', '').strip()
                
                if not name:
                    st.error("❌ Please enter your name in the form below")
                elif not email:
                    st.error("❌ Please enter your email in the form below")
                else:
                    # Prepare data for confirmation modal
                    st.session_state.confirmation_data = {
                        'name': name,
                        'email': email,
                        'cart_items': st.session_state.cart_items,
                        'total_cost': total_cost,
                        'total_time': total_time
                    }
                    st.session_state.show_confirmation_modal = True
                    st.rerun()
        
        st.divider()
    
    with st.form("customer_form"):
        st.subheader("Add Items to Your Request")
        if not st.session_state.cart_items:
            st.info("💡 Enter your details below and add items to build your request. You can add multiple items before submitting!")
        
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
        
        add_to_cart = st.form_submit_button("🛒 Add to Request", type="primary")
        
        if add_to_cart:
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
                # Add item to cart
                try:
                    item_config = config["processing_times_and_costs"][type_field][item_description]
                    
                    cart_item = {
                        'type': type_field,
                        'item': item_description,
                        'number': int(number),
                        'cost_per_item': item_config['cost_per_item'],
                        'time_per_item': item_config['time_per_item_minutes']
                    }
                    
                    # Check if same item already exists in cart
                    existing_index = None
                    for i, existing_item in enumerate(st.session_state.cart_items):
                        if (existing_item['type'] == type_field and 
                            existing_item['item'] == item_description):
                            existing_index = i
                            break
                    
                    if existing_index is not None:
                        # Update quantity of existing item
                        st.session_state.cart_items[existing_index]['number'] += int(number)
                        st.success(f"✅ Updated {type_field} - {item_description} quantity in your request!")
                    else:
                        # Add new item to cart
                        st.session_state.cart_items.append(cart_item)
                        st.success(f"✅ Added {type_field} - {item_description} to your request!")
                    
                    # Clear single item form fields
                    st.session_state.clear_single_item = True
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error adding item to request: {str(e)}")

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
    """Show confirmation modal with wait time and cost information for multiple items"""
    data = st.session_state.confirmation_data
    
    # Modal header with visual appeal
    st.markdown("## 🎯 **Confirm Your Request**")
    st.markdown("Please review your request details and estimated information below:")
    st.markdown("---")
    
    # Request summary in columns
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 👤 **Customer Details**")
        st.info(f"""
        **Name**: {data['name']}  
        **Email**: {data['email']}
        """)
        
        st.markdown("### 📦 **Items to Submit**")
        for item in data['cart_items']:
            st.write(f"• **{item['type']} - {item['item']}** (Qty: {item['number']})")
    
    with col2:
        st.markdown("### 💰 **Cost Summary**")
        st.success(f"**Total Cost: ${data['total_cost']:.2f}**")
        
        st.markdown("### ⏰ **Time Summary**")
        st.info(f"**Processing Time: {data['total_time']:.1f} minutes**")
        
        # Calculate queue position
        pending_count = queue_manager.get_pending_count()
        st.write(f"📍 **Queue Position**: {pending_count} people ahead")
    
    # Detailed breakdown
    st.markdown("### 📊 **Item Breakdown**")
    for item in data['cart_items']:
        item_cost = item['cost_per_item'] * item['number']
        item_time = item['time_per_item'] * item['number']
        st.write(f"• **{item['type']} - {item['item']}**: {item['number']} × ${item['cost_per_item']:.2f} = ${item_cost:.2f} ({item_time:.1f} min)")
    
    st.markdown("---")
    
    # Action buttons with clear spacing
    col5, col6, col7 = st.columns([1, 1, 1])
    
    with col5:
        if st.button("✅ **Confirm & Submit**", type="primary", key="confirm_submit", use_container_width=True):
            # Proceed with actual submission of all cart items
            try:
                submitted_entries = []
                
                # Submit each cart item as a separate entry
                for cart_item in data['cart_items']:
                    entry_id, people_ahead = queue_manager.add_entry(
                        data['name'],
                        data['email'],
                        cart_item['type'],
                        cart_item['item'],
                        cart_item['number']
                    )
                    submitted_entries.append({
                        'entry_id': entry_id,
                        'people_ahead': people_ahead,
                        'type': cart_item['type'],
                        'item': cart_item['item'],
                        'number': cart_item['number']
                    })
                
                # Show success message immediately in modal
                st.success("✅ **Successfully submitted all items to queue!**")
                
                # Show summary of submitted entries
                st.markdown("### 📋 **Submitted Entries**")
                for entry in submitted_entries:
                    st.write(f"• **{entry['type']} - {entry['item']}** (Qty: {entry['number']}) - ID: `{entry['entry_id'][:8]}...`")
                
                # Show overall position (use the last entry's position as reference)
                if submitted_entries:
                    last_entry = submitted_entries[-1]
                    st.info(f"📍 **Final Queue Position**: {last_entry['people_ahead']} people ahead")
                
                # Display total cost and time
                col_wait, col_cost = st.columns(2)
                with col_wait:
                    st.metric("⏰ Total Processing Time", f"{data['total_time']:.1f} min")
                with col_cost:
                    st.metric("💰 Total Cost", f"${data['total_cost']:.2f}")
                
                st.caption("Please save the entry IDs for your records")
                
                # Clear cart, modal and form after a brief delay
                import time
                with st.spinner("Clearing form..."):
                    time.sleep(2)  # Give user time to see the success message
                
                # Clear everything
                st.session_state.cart_items = []
                st.session_state.show_confirmation_modal = False
                st.session_state.confirmation_data = None
                st.session_state.clear_form = True
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error submitting request: {str(e)}")
    
    with col6:
        if st.button("❌ **Cancel**", key="cancel_submit", use_container_width=True):
            # Close modal without submitting, clear cart
            st.session_state.cart_items = []
            st.session_state.show_confirmation_modal = False
            st.session_state.confirmation_data = None
            st.session_state.clear_form = True
            st.rerun()
    
    with col7:
        if st.button("🔄 **Modify Cart**", key="modify_submit", use_container_width=True):
            # Close modal and return to cart (keep cart items)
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