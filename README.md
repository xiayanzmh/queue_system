# Queue Management System

A modern, web-based queue management system built with Streamlit that provides dual interfaces for customers and staff, featuring real-time wait time estimation and secure backend management.

## 🌟 Features

### Customer Interface
- **Simple Form Submission**: Name, item selection (item1/item2), and quantity (1-5)
- **Real-time Wait Time Estimation**: Shows estimated wait time based on queue position and processing times
- **Duplicate Prevention**: Detects and prevents duplicate submissions with user confirmation
- **Queue Position Tracking**: Displays number of people ahead in queue
- **Visual Wait Indicators**: Color-coded wait time indicators (🟢 Quick, 🟡 Short, 🔴 Longer)
- **Auto-clearing Forms**: Forms reset after successful submission

### Backend Interface (Staff Only)
- **Secure Authentication**: Password-protected access (default: admin/admin123)
- **Workflow-focused Design**: Default "Active Queue" tab shows only pending entries
- **Status Management**: Move entries through pending → processing → completed
- **Enhanced Readability**: 3-column layout with colored status badges
- **Processing Duration Tracking**: Automatic calculation of processing time
- **Multiple Views**: Active Queue, Processing, and All Entries tabs

### Technical Features
- **Wait Time Calculation**: item1 = 1 min/item, item2 = 5 min/item
- **Local Data Persistence**: JSON-based storage with automatic file creation
- **Session Management**: Secure authentication with password hashing
- **Organized Architecture**: Clean separation of core logic and interfaces

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

1. **Clone or download the repository**
   ```bash
   git clone <repository-url>
   cd queue_system
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Run the application**
   ```bash
   uv run streamlit run app.py
   ```

4. **Access the application**
   - Open your browser to `http://localhost:8501`
   - Customer interface is immediately available
   - Click "Staff Login" for backend access

### Default Login
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Important**: Change these default credentials in production!

## 📁 Project Structure

```
queue_system/
├── app.py                          # Main Streamlit application entry point
├── src/                            # Source code directory
│   ├── core/                       # Core business logic
│   │   ├── queue_manager.py        # Queue data management & wait time calculation
│   │   └── auth.py                # Authentication system
│   └── interfaces/                 # User interface modules
│       ├── customer_interface.py   # Customer-facing queue submission
│       └── backend_interface.py    # Staff queue management interface
├── data/                           # Data storage (auto-created)
│   ├── queue_data.json            # Queue entries data
│   └── admin_credentials.json     # Admin authentication credentials
├── pyproject.toml                  # Python dependencies and project config
├── CLAUDE.md                      # Development documentation
└── README.md                      # This file
```

## 🎯 How It Works

### For Customers
1. **Submit Request**: Fill out name, select item type, and choose quantity
2. **Get Wait Time**: See estimated wait time based on current queue
3. **Receive Confirmation**: Get queue position and unique request ID
4. **Track Status**: View current queue status

### For Staff
1. **Login**: Access backend with credentials
2. **View Active Queue**: See all pending entries that need attention
3. **Process Entries**: Start processing → Mark complete
4. **Track Progress**: Monitor processing times and completed entries

## ⏱️ Wait Time Calculation

The system calculates wait times based on predefined processing times:

- **item1**: 1 minute per item
- **item2**: 5 minutes per item

**Formula**: `Total Wait Time = Queue Ahead Time + Your Processing Time`

**Example**: If there are 2 people ahead with item2 (3 items each) and you order item1 (2 items):
- Queue ahead: 2 × (5 min × 3 items) = 30 minutes
- Your processing: 1 min × 2 items = 2 minutes
- **Total wait time: 32 minutes**

## 🔧 Configuration

### Changing Processing Times
Edit the `PROCESSING_TIMES` dictionary in `src/core/queue_manager.py`:

```python
PROCESSING_TIMES = {
    "item1": 1,  # minutes per item
    "item2": 5   # minutes per item
}
```

### Changing Admin Credentials
The system automatically creates `data/admin_credentials.json` with default credentials. To change:

1. Delete the existing credentials file
2. Restart the application
3. Edit the default credentials in `src/core/auth.py` before first run

### Data Storage Location
Data files are stored in the `data/` directory by default. To change the location, modify the paths in:
- `src/core/queue_manager.py` (queue data)
- `src/core/auth.py` (credentials)

## 🛡️ Security Features

- **Backend Authentication**: Password-protected staff interface
- **Password Hashing**: SHA256 encryption for stored credentials
- **Session Management**: Secure login/logout functionality
- **Duplicate Prevention**: Confirms before allowing duplicate submissions
- **Data Isolation**: Customers cannot access backend functionality

## 🔄 Development

### Adding New Item Types
1. Update the dropdown options in `src/interfaces/customer_interface.py`
2. Add processing time to `PROCESSING_TIMES` in `src/core/queue_manager.py`
3. Update documentation as needed

### Customizing the Interface
- **Customer Interface**: Modify `src/interfaces/customer_interface.py`
- **Backend Interface**: Modify `src/interfaces/backend_interface.py`
- **Styling**: Update Streamlit components and CSS in the interface files

### Database Integration
To replace JSON storage with a database:
1. Modify `src/core/queue_manager.py`
2. Update the `load_queue()` and `save_queue()` methods
3. Add database dependencies to `pyproject.toml`

## 📊 Data Model

Each queue entry contains:
```json
{
  "id": "unique-uuid",
  "name": "customer-name",
  "item_description": "item1|item2",
  "number": 1-5,
  "timestamp": "2025-01-01T12:00:00",
  "status": "pending|processing|completed",
  "completed_at": "2025-01-01T12:05:00"
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. Please add your preferred license.

## 🆘 Support

For issues and questions:
1. Check the `CLAUDE.md` file for development guidance
2. Review the code structure in `src/` directories
3. Examine the data files in `data/` for debugging

## 🚀 Deployment

### Local Production
```bash
uv run streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### Docker (Optional)
Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install uv && uv sync
EXPOSE 8501
CMD ["uv", "run", "streamlit", "run", "app.py", "--server.address", "0.0.0.0"]
```

---

**Built with ❤️ using [Streamlit](https://streamlit.io/) and [uv](https://docs.astral.sh/uv/)**